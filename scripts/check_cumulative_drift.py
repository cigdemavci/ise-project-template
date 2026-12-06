#!/usr/bin/env python3
"""Cumulative architectural drift detector (Quick Reference Card, p.2).

Measures the share of agent-attributed changed lines per module over a rolling window
(default: 14 days, threshold: 35%) and flags modules needing mandatory architectural review.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from typing import Dict, List, Sequence, Tuple

AGENT_COMMIT_PATTERNS = (
    re.compile(r"(?im)^Agent-Harness:\s*\S+"),
    re.compile(r"(?im)^Provenance:\s*(ai-generated|ai-assisted)\b"),
    re.compile(r"(?im)^Co-Authored-By:.*\b(claude|copilot|codex|gemini|antigravity|cursor|ai)\b"),
)


def is_agent_commit(message: str) -> bool:
    return any(pat.search(message) for pat in AGENT_COMMIT_PATTERNS)


def module_key(file_path: str) -> str:
    p = file_path.strip().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    parts = [part for part in p.split("/") if part]
    if len(parts) >= 2 and parts[0] in ("src", "tests", "scripts", "docs"):
        return f"{parts[0]}/{parts[1]}" if len(parts) >= 3 else parts[0]
    return parts[0] if parts else "root"


def parse_git_numstat_log(raw_log: str) -> List[Tuple[str, bool, List[Tuple[str, int]]]]:
    """Parse output of git log --numstat with custom delimiter."""
    entries: List[Tuple[str, bool, List[Tuple[str, int]]]] = []
    blocks = raw_log.split("===COMMIT_START===\n")
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        if "===MSG_END===" not in block:
            continue
        header_and_msg, _, stat_part = block.partition("===MSG_END===")
        lines = header_and_msg.splitlines()
        if not lines:
            continue
        sha = lines[0].strip()
        msg = "\n".join(lines[1:])
        agent_flag = is_agent_commit(msg)
        file_changes: List[Tuple[str, int]] = []
        for sline in stat_part.splitlines():
            sline = sline.strip()
            if not sline:
                continue
            parts = sline.split("\t")
            if len(parts) != 3:
                continue
            added_s, deleted_s, fname = parts
            if added_s == "-" or deleted_s == "-":
                continue
            churn = int(added_s) + int(deleted_s)
            file_changes.append((fname, churn))
        entries.append((sha, agent_flag, file_changes))
    return entries


def compute_cumulative_drift(
    entries: Sequence[Tuple[str, bool, Sequence[Tuple[str, int]]]],
    threshold: float = 0.35,
    min_lines: int = 20,
) -> Dict[str, object]:
    totals: Dict[str, int] = {}
    agent_totals: Dict[str, int] = {}

    for _sha, is_agent, file_changes in entries:
        for fname, churn in file_changes:
            mod = module_key(fname)
            totals[mod] = totals.get(mod, 0) + churn
            if is_agent:
                agent_totals[mod] = agent_totals.get(mod, 0) + churn

    modules = []
    flagged = []
    for mod in sorted(totals):
        tot = totals[mod]
        ag = agent_totals.get(mod, 0)
        ratio = (ag / tot) if tot > 0 else 0.0
        needs_review = tot >= min_lines and ratio > threshold
        info = {
            "module": mod,
            "total_lines": tot,
            "agent_lines": ag,
            "agent_share": round(ratio, 4),
            "needs_architectural_review": needs_review,
        }
        modules.append(info)
        if needs_review:
            flagged.append(info)

    return {
        "threshold": threshold,
        "min_lines": min_lines,
        "modules": modules,
        "flagged_modules": flagged,
    }


def collect_log(days: int, cwd: str | None = None) -> str:
    return subprocess.check_output(
        [
            "git",
            "log",
            f"--since={days} days ago",
            "--no-renames",
            "--numstat",
            "--pretty=format:===COMMIT_START===%n%H%n%B%n===MSG_END===",
        ],
        text=True,
        cwd=cwd,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect cumulative AI architectural drift per module.")
    parser.add_argument("--days", type=int, default=14)
    parser.add_argument("--threshold", type=float, default=0.35)
    parser.add_argument("--min-lines", type=int, default=20)
    parser.add_argument("--fail-on-drift", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--cwd", default=None)
    args = parser.parse_args()

    raw = collect_log(args.days, cwd=args.cwd)
    entries = parse_git_numstat_log(raw)
    report = compute_cumulative_drift(entries, threshold=args.threshold, min_lines=args.min_lines)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Kümülatif Sürüklenme Raporu (Son {args.days} gün · Eşik: %{args.threshold * 100:.0f})")
        if not report["modules"]:
            print("- Bu pencerede kaydedilmiş değişiklik yok.")
        for m in report["modules"]:
            flag = "⚠️ MİMARİ İNCELEME GEREKLİ" if m["needs_architectural_review"] else "OK"
            print(
                f"- `{m['module']}`: {m['agent_lines']}/{m['total_lines']} satır "
                f"(%{m['agent_share'] * 100:.1f} agent) → {flag}"
            )

    if args.fail_on_drift and report["flagged_modules"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
