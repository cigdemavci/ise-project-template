#!/usr/bin/env python3
"""SDLC Baseline & Semester Metrics Collector (Section 6, p.11).

Collects BOTH leading and lagging indicators from git history, segmented by provenance tag
(`ai-generated`, `ai-assisted`, `human-authored`, `untagged`) to prevent Goodhart traps:
  - Lagging: revert/rollback ratio, 7-day file rework (churn) ratio
  - Leading: commit diff size (mean/median/p90), missing Spec-Ref ratio, test-file touch ratio
Supports saving and comparing against a pre-agent baseline JSON (`--save-baseline` / `--compare-baseline`).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import statistics
import subprocess
import sys
from typing import Any, Dict, List, Sequence

PROVENANCE_RE = re.compile(r"(?im)^Provenance:\s*(ai-generated|ai-assisted|human-authored)\b")
SPEC_REF_RE = re.compile(r"(?im)^Spec-Ref:\s*(?!UNSPECIFIED\b)(\S+)")
REVERT_RE = re.compile(r"(?i)\b(revert|rollback|hotfix)\b")


def classify_provenance(msg: str) -> str:
    m = PROVENANCE_RE.search(msg)
    if m:
        return m.group(1).lower()
    if re.search(r"(?im)^Agent-Harness:\s*\S+", msg):
        return "ai-generated"
    if re.search(r"(?im)^Co-Authored-By:.*\b(claude|copilot|codex|gemini|antigravity|cursor)\b", msg):
        return "ai-assisted"
    return "untagged"


def parse_git_metrics_log(raw_log: str) -> List[Dict[str, Any]]:
    commits: List[Dict[str, Any]] = []
    for block in raw_log.split("===COMMIT_START===\n"):
        block = block.strip()
        if not block or "===MSG_END===" not in block:
            continue
        meta_and_msg, _, stat_part = block.partition("===MSG_END===")
        lines = meta_and_msg.splitlines()
        if len(lines) < 2:
            continue
        sha = lines[0].strip()
        ts = int(lines[1].strip())
        msg = "\n".join(lines[2:])

        files: List[str] = []
        lines_changed = 0
        touches_test = False
        touches_locked = False
        for sline in stat_part.splitlines():
            parts = sline.strip().split("\t")
            if len(parts) != 3 or parts[0] == "-" or parts[1] == "-":
                continue
            churn = int(parts[0]) + int(parts[1])
            fname = parts[2].replace("\\", "/")
            files.append(fname)
            lines_changed += churn
            if fname.startswith("tests/"):
                touches_test = True
            if fname.startswith(("tests/contract/", "tests/regression/", "tests/negative/")):
                touches_locked = True

        commits.append(
            {
                "sha": sha,
                "timestamp": ts,
                "provenance": classify_provenance(msg),
                "has_spec_ref": bool(SPEC_REF_RE.search(msg)),
                "is_revert": bool(REVERT_RE.search(msg.splitlines()[0] if msg.splitlines() else "")),
                "lines_changed": lines_changed,
                "files": files,
                "touches_test": touches_test,
                "touches_locked": touches_locked,
            }
        )
    return commits


def compute_metrics(commits: Sequence[Dict[str, Any]], rework_window_days: int = 7) -> Dict[str, Any]:
    ordered = sorted(commits, key=lambda c: c["timestamp"])
    window_sec = rework_window_days * 86400

    # Rework = commit modifying a file that was already modified within the last `rework_window_days`
    last_seen: Dict[str, int] = {}
    rework_flags: Dict[str, bool] = {}
    for c in ordered:
        is_rework = False
        for f in c["files"]:
            prev_ts = last_seen.get(f)
            if prev_ts is not None and (c["timestamp"] - prev_ts) <= window_sec:
                is_rework = True
            last_seen[f] = c["timestamp"]
        rework_flags[c["sha"]] = is_rework

    def summarize(subset: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        n = len(subset)
        if n == 0:
            return {
                "commit_count": 0,
                "revert_rate": 0.0,
                "rework_rate_7d": 0.0,
                "missing_spec_rate": 0.0,
                "test_touch_rate": 0.0,
                "locked_test_touches": 0,
                "median_diff_lines": 0.0,
                "p90_diff_lines": 0.0,
            }
        sizes = sorted(c["lines_changed"] for c in subset)
        p90_idx = min(n - 1, int(0.9 * n))
        return {
            "commit_count": n,
            "revert_rate": round(sum(1 for c in subset if c["is_revert"]) / n, 4),
            "rework_rate_7d": round(sum(1 for c in subset if rework_flags.get(c["sha"])) / n, 4),
            "missing_spec_rate": round(sum(1 for c in subset if not c["has_spec_ref"]) / n, 4),
            "test_touch_rate": round(sum(1 for c in subset if c["touches_test"]) / n, 4),
            "locked_test_touches": sum(1 for c in subset if c["touches_locked"]),
            "median_diff_lines": round(float(statistics.median(sizes)), 1),
            "p90_diff_lines": round(float(sizes[p90_idx]), 1),
        }

    buckets = ("ai-generated", "ai-assisted", "human-authored", "untagged")
    by_prov = {b: summarize([c for c in ordered if c["provenance"] == b]) for b in buckets}

    return {
        "overall": summarize(ordered),
        "by_provenance": by_prov,
    }


def render_markdown(report: Dict[str, Any], baseline: Dict[str, Any] | None = None) -> str:
    ov = report["overall"]
    lines = [
        "## SDLC Köken & Ölçüm Raporu (Bölüm 6 — Öncü + Geride Kalan Metrikler)",
        "",
        "| Segment | Commit | Revert Oranı | 7g Rework Oranı | Spec'siz Oran | Ortanca Diff | P90 Diff | Kilitli Test Teması |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        f"| **Toplam** | {ov['commit_count']} | %{ov['revert_rate']*100:.1f} | %{ov['rework_rate_7d']*100:.1f} | "
        f"%{ov['missing_spec_rate']*100:.1f} | {ov['median_diff_lines']:.0f} | {ov['p90_diff_lines']:.0f} | {ov['locked_test_touches']} |",
    ]
    for prov, st in report["by_provenance"].items():
        if st["commit_count"] == 0:
            continue
        lines.append(
            f"| `{prov}` | {st['commit_count']} | %{st['revert_rate']*100:.1f} | %{st['rework_rate_7d']*100:.1f} | "
            f"%{st['missing_spec_rate']*100:.1f} | {st['median_diff_lines']:.0f} | {st['p90_diff_lines']:.0f} | {st['locked_test_touches']} |"
        )
    if baseline:
        bov = baseline["overall"]
        lines.extend(
            [
                "",
                "### Başlangıç Değerine (Baseline) Göre Değişim",
                f"- **Revert Oranı:** %{bov['revert_rate']*100:.1f} → %{ov['revert_rate']*100:.1f} "
                f"(Δ = {(ov['revert_rate'] - bov['revert_rate'])*100:+.1f} puan)",
                f"- **7 Günlük Rework Oranı:** %{bov['rework_rate_7d']*100:.1f} → %{ov['rework_rate_7d']*100:.1f} "
                f"(Δ = {(ov['rework_rate_7d'] - bov['rework_rate_7d'])*100:+.1f} puan)",
                f"- **Spec'siz Commit Oranı:** %{bov['missing_spec_rate']*100:.1f} → %{ov['missing_spec_rate']*100:.1f} "
                f"(Δ = {(ov['missing_spec_rate'] - bov['missing_spec_rate'])*100:+.1f} puan)",
                f"- **Ortanca Diff Boyutu:** {bov['median_diff_lines']:.0f} → {ov['median_diff_lines']:.0f} satır",
            ]
        )
    return "\n".join(lines)


def write_csv(report: Dict[str, Any], path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fieldnames = [
        "segment",
        "commit_count",
        "revert_rate",
        "rework_rate_7d",
        "missing_spec_rate",
        "test_touch_rate",
        "locked_test_touches",
        "median_diff_lines",
        "p90_diff_lines",
    ]
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow({"segment": "overall", **report["overall"]})
        for prov, st in report["by_provenance"].items():
            writer.writerow({"segment": prov, **st})


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect Section 6 SDLC leading & lagging metrics by provenance.")
    parser.add_argument("--since", default="90 days ago")
    parser.add_argument("--cwd", default=None)
    parser.add_argument("--save-baseline", default=None)
    parser.add_argument("--compare-baseline", default=None)
    parser.add_argument("--csv", default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    raw = subprocess.check_output(
        [
            "git",
            "log",
            f"--since={args.since}",
            "--no-renames",
            "--numstat",
            "--pretty=format:===COMMIT_START===%n%H%n%ct%n%B%n===MSG_END===",
        ],
        text=True,
        cwd=args.cwd,
    )
    commits = parse_git_metrics_log(raw)
    report = compute_metrics(commits)

    baseline = None
    if args.compare_baseline and os.path.exists(args.compare_baseline):
        with open(args.compare_baseline, "r", encoding="utf-8") as f:
            baseline = json.load(f)

    if args.save_baseline:
        os.makedirs(os.path.dirname(args.save_baseline) or ".", exist_ok=True)
        with open(args.save_baseline, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)

    if args.csv:
        write_csv(report, args.csv)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(report, baseline=baseline))
    return 0


if __name__ == "__main__":
    sys.exit(main())
