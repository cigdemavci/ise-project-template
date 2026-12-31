#!/usr/bin/env python3
"""Monthly low-risk false-negative sample for the risk classifier (SPEC-005 L4; guide v3.4).

Picks up to k merged PRs that were classified LOW, for a human to re-classify.
The level comes from the PR's `risk-classification-pr-N` artifact when it still
exists (what CI decided at the time). Public repositories keep artifacts for at
most 90 days, so for older PRs the level is recomputed from git history with the
current classifier and marked as such. PRs whose level cannot be determined are
listed separately instead of being silently dropped.
"""
from __future__ import annotations

import argparse
import datetime
import io
import json
import os
import random
import subprocess
import sys
import zipfile
from typing import Any, Callable, Dict, List, Optional

CLASSIFIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "classify_risk.py")
SOURCE_LABELS = {"artifact": "CI artifact'ı", "recomputed": "yeniden hesaplandı"}


def build_sample(
    merged_prs: List[Dict[str, Any]],
    artifact_levels: Dict[str, str],
    recompute: Callable[[Dict[str, Any]], Optional[str]],
    k: int = 5,
    rng: Optional[random.Random] = None,
) -> Dict[str, Any]:
    candidates: List[Dict[str, Any]] = []
    unknown: List[int] = []
    for pr in merged_prs:
        level = artifact_levels.get(str(pr["number"]))
        source = "artifact"
        if level is None:
            level, source = recompute(pr), "recomputed"
        if level is None:
            unknown.append(pr["number"])
        elif level == "low":
            candidates.append({**pr, "source": source})
    rng = rng or random.Random()
    sample = rng.sample(candidates, min(k, len(candidates)))
    sample.sort(key=lambda p: p["number"])
    return {"candidates": candidates, "sample": sample, "unknown": unknown, "total": len(merged_prs)}


def _commit_exists(sha: str, cwd: str) -> bool:
    return bool(sha) and subprocess.run(
        ["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=cwd, capture_output=True
    ).returncode == 0


def recompute_level(pr: Dict[str, Any], cwd: str = ".", classifier: str = CLASSIFIER) -> Optional[str]:
    """Classify the PR's change from git: base..head if head is reachable, else the merge commit's diff."""
    head, base, merge = pr.get("head_sha", ""), pr.get("base_sha", ""), pr.get("merge_commit_sha", "")
    if _commit_exists(head, cwd) and _commit_exists(base, cwd):
        refs = (base, head)
    elif _commit_exists(merge, cwd) and _commit_exists(f"{merge}^1", cwd):
        refs = (f"{merge}^1", merge)
    else:
        return None
    proc = subprocess.run(
        [sys.executable, classifier, "--base", refs[0], "--head", refs[1], "--json"],
        cwd=cwd, capture_output=True, text=True,
    )
    try:
        return json.loads(proc.stdout)["risk_level"]
    except (ValueError, KeyError):
        return None


def render_issue(result: Dict[str, Any], month: str) -> str:
    lines = [f"## Aylık Risk Sınıflandırıcısı Denetimi — {month} (Düşük Risk Yanlış-Negatif Örneklemi)", ""]
    if not result["sample"]:
        lines.append(
            f"İncelenen {result['total']} birleşmiş PR arasında düşük riskli PR yok; bu ay örneklenecek PR bulunmadı."
        )
    else:
        lines.append(
            f"{result['total']} birleşmiş PR'dan {len(result['candidates'])} tanesi düşük riskli; "
            f"rastgele seçilen {len(result['sample'])} PR:"
        )
        lines.append("")
        for pr in result["sample"]:
            lines.append(f"- [ ] PR #{pr['number']}: {pr['title']} ({pr['url']}) — kaynak: {SOURCE_LABELS[pr['source']]}")
        lines.extend([
            "",
            "Her PR'ı insan gözüyle yeniden sınıflandırın ve sonucu `docs/metrics/classifier-audit.csv` dosyasına işleyin.",
            "_“yeniden hesaplandı”: CI artifact'ı süresi dolduğu için düzey, bugünkü sınıflandırıcıyla git geçmişinden hesaplandı._",
        ])
    if result["unknown"]:
        lines.extend(["", "Düzeyi belirlenemeyen PR'lar: " + ", ".join(f"#{n}" for n in result["unknown"])])
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- GitHub I/O (gh CLI)
def _gh_pages(path: str) -> List[Any]:
    out = subprocess.run(["gh", "api", "--paginate", "--slurp", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out or "[]")


def fetch_merged_prs(repo: str, limit: int) -> List[Dict[str, Any]]:
    prs = []
    for page in _gh_pages(f"repos/{repo}/pulls?state=closed&base=main&per_page=100"):
        for p in page:
            if p.get("merged_at"):
                prs.append({
                    "number": p["number"], "title": p["title"], "url": p["html_url"],
                    "merged_at": p["merged_at"], "merge_commit_sha": p.get("merge_commit_sha") or "",
                    "head_sha": p["head"]["sha"], "base_sha": p["base"]["sha"],
                })
    prs.sort(key=lambda p: p["merged_at"], reverse=True)
    return prs[:limit]


def fetch_artifact_levels(repo: str) -> Dict[str, str]:
    levels: Dict[str, str] = {}
    prefix = "risk-classification-pr-"
    for page in _gh_pages(f"repos/{repo}/actions/artifacts?per_page=100"):
        for art in page.get("artifacts", []):
            num = art.get("name", "").removeprefix(prefix)
            if not art.get("name", "").startswith(prefix) or art.get("expired") or num in levels:
                continue
            blob = subprocess.run(["gh", "api", f"repos/{repo}/actions/artifacts/{art['id']}/zip"], capture_output=True)
            if blob.returncode != 0:
                continue
            try:
                with zipfile.ZipFile(io.BytesIO(blob.stdout)) as zf:
                    levels[num] = json.loads(zf.read("risk-classification.json").decode("utf-8"))["risk_level"]
            except (zipfile.BadZipFile, KeyError, ValueError):
                continue  # unreadable artifact: fall back to recomputation for this PR
    return levels


def main() -> int:
    parser = argparse.ArgumentParser(description="Monthly low-risk FN sample (SPEC-005 L4).")
    parser.add_argument("--repo", required=True)
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--limit", type=int, default=100, help="Most recent merged PRs to consider")
    parser.add_argument("--month", default="")
    parser.add_argument("--out", required=True, help="Markdown output (issue body)")
    parser.add_argument("--json-out", required=True)
    args = parser.parse_args()

    prs = fetch_merged_prs(args.repo, args.limit)
    result = build_sample(prs, fetch_artifact_levels(args.repo), recompute_level, k=args.k)
    month = args.month or datetime.date.today().strftime("%Y-%m")
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(render_issue(result, month))
    with open(args.json_out, "w", encoding="utf-8") as f:
        json.dump({"sampled": len(result["sample"]), "candidates": len(result["candidates"]),
                   "unknown": result["unknown"], "total": result["total"]}, f)
    print(render_issue(result, month))
    return 0


if __name__ == "__main__":
    sys.exit(main())
