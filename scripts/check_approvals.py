#!/usr/bin/env python3
"""Risk-based approval gate (SPEC-001 K6; Quick Reference Card risk-gate matrix).

A single branch Ruleset can only demand one fixed approval count. This gate reads
the PR's risk level (from the trusted classifier) and enforces the matrix:

  low    -> min approvals from anyone but the author
  medium -> + at least one approver from the `senior` group
  high   -> 2 distinct approvers, covering the `architecture` AND `security` groups

Counting rules: the PR author never counts; only each reviewer's latest decisive
review (APPROVED / CHANGES_REQUESTED / DISMISSED) counts, and an approval counts
only if it was given on the current head commit (stale approvals do not count).

Labels: `risk:high` (anyone) raises the level. `risk-override:<level>` lowers it
only if the label was applied by a maintainer AND the PR body has a non-empty
`Risk-Override-Reason:` line (guide: lowering needs a justified second approval).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from typing import Any, Dict, List, Optional

LEVELS = ("low", "medium", "high")
DECISIVE = {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}
REASON_RE = re.compile(r"^\s*Risk-Override-Reason:\s*(\S.*)$", re.MULTILINE)


def _effective_level(
    level: str,
    labels: List[str],
    label_actors: Dict[str, str],
    pr_body: str,
    policy: Dict[str, Any],
    messages: List[str],
) -> str:
    effective = level
    if policy.get("upgrade_label", "risk:high") in labels:
        messages.append("`risk:high` etiketi: düzey YÜKSEK'e yükseltildi.")
        return "high"
    prefix = policy.get("downgrade_label_prefix", "risk-override:")
    maintainers = {m.lower() for m in policy.get("maintainers", [])}
    for label in labels:
        if not label.startswith(prefix):
            continue
        target = label[len(prefix):].strip().lower()
        if target not in LEVELS:
            messages.append(f"`{label}`: bilinmeyen düzey, yok sayıldı.")
            continue
        actor = (label_actors.get(label) or "").lower()
        if actor not in maintainers:
            messages.append(f"`{label}`: etiketi koyan ({actor or 'bilinmiyor'}) maintainer değil, yok sayıldı.")
            continue
        if not REASON_RE.search(pr_body or ""):
            messages.append(f"`{label}`: PR açıklamasında `Risk-Override-Reason:` gerekçesi yok, yok sayıldı.")
            continue
        if LEVELS.index(target) < LEVELS.index(effective):
            messages.append(f"`{label}`: {actor} gerekçeli düşürme yaptı ({effective} → {target}).")
            effective = target
    return effective


def _valid_approvers(reviews: List[Dict[str, Any]], pr_author: str, head_sha: str) -> List[str]:
    latest: Dict[str, Dict[str, Any]] = {}
    for review in sorted(reviews, key=lambda r: r.get("submitted_at") or ""):
        user = (review.get("user") or "").lower()
        if not user or review.get("state") not in DECISIVE:
            continue
        latest[user] = review
    approvers = []
    for user, review in latest.items():
        if user == pr_author.lower():
            continue
        if review.get("state") == "APPROVED" and review.get("commit_id") == head_sha:
            approvers.append(user)
    return sorted(approvers)


def evaluate_approvals(
    risk_level: str,
    reviews: List[Dict[str, Any]],
    pr_author: str,
    head_sha: str,
    policy: Dict[str, Any],
    labels: Optional[List[str]] = None,
    label_actors: Optional[Dict[str, str]] = None,
    pr_body: str = "",
) -> Dict[str, Any]:
    messages: List[str] = []
    level = _effective_level(risk_level, labels or [], label_actors or {}, pr_body, policy, messages)
    rule = policy["levels"][level]
    approvers = _valid_approvers(reviews, pr_author, head_sha)
    groups = {g: {m.lower() for m in members} for g, members in policy.get("groups", {}).items()}

    ok = True
    if len(approvers) < int(rule.get("min_approvals", 1)):
        ok = False
        messages.append(
            f"Geçerli onay sayısı {len(approvers)} < gereken {rule.get('min_approvals', 1)} "
            f"({level.upper()} risk; yazarın kendi onayı ve eskimiş onaylar sayılmaz)."
        )
    for group in rule.get("groups", []):
        if not any(a in groups.get(group, set()) for a in approvers):
            ok = False
            members = ", ".join(sorted(groups.get(group, set()))) or "tanımsız"
            messages.append(f"`{group}` grubundan güncel commit üzerinde onay yok (üyeler: {members}).")
    return {"ok": ok, "risk_level": risk_level, "effective_level": level, "approvers": approvers, "messages": messages}


# ---------------------------------------------------------------- GitHub I/O
def _api(url: str, token: str) -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "ise-approval-gate",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _paged(url: str, token: str) -> List[Any]:
    out: List[Any] = []
    page = 1
    while True:
        chunk = _api(f"{url}{'&' if '?' in url else '?'}per_page=100&page={page}", token)
        out.extend(chunk)
        if len(chunk) < 100:
            return out
        page += 1


def fetch_pr_context(repo: str, number: int, token: str, api: str = "https://api.github.com") -> Dict[str, Any]:
    pr = _api(f"{api}/repos/{repo}/pulls/{number}", token)
    reviews = [
        {
            "user": (r.get("user") or {}).get("login", ""),
            "state": r.get("state"),
            "commit_id": r.get("commit_id"),
            "submitted_at": r.get("submitted_at"),
        }
        for r in _paged(f"{api}/repos/{repo}/pulls/{number}/reviews", token)
    ]
    label_actors: Dict[str, str] = {}
    for ev in _paged(f"{api}/repos/{repo}/issues/{number}/events", token):
        if ev.get("event") == "labeled":
            label_actors[(ev.get("label") or {}).get("name", "")] = (ev.get("actor") or {}).get("login", "")
    return {
        "author": (pr.get("user") or {}).get("login", ""),
        "head_sha": (pr.get("head") or {}).get("sha", ""),
        "labels": [lbl.get("name", "") for lbl in pr.get("labels", [])],
        "body": pr.get("body") or "",
        "reviews": reviews,
        "label_actors": label_actors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Risk-based approval gate (SPEC-001 K6).")
    parser.add_argument("--risk-json", required=True, help="Output of classify_risk.py --json (trusted base version)")
    parser.add_argument("--policy", required=True, help=".github/approval-policy.json (trusted base version)")
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    parser.add_argument("--pr", type=int, required=True)
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "")
    if not token or not args.repo:
        print("Onay Kapısı: GITHUB_TOKEN veya depo adı yok; fail-closed.", file=sys.stderr)
        return 2
    with open(args.risk_json, encoding="utf-8") as f:
        risk_level = json.load(f)["risk_level"]
    with open(args.policy, encoding="utf-8") as f:
        policy = json.load(f)

    ctx = fetch_pr_context(args.repo, args.pr, token)
    result = evaluate_approvals(
        risk_level,
        ctx["reviews"],
        ctx["author"],
        ctx["head_sha"],
        policy,
        labels=ctx["labels"],
        label_actors=ctx["label_actors"],
        pr_body=ctx["body"],
    )
    status = "TEMİZ" if result["ok"] else "EKSİK ONAY"
    print(f"Risk Düzeyine Göre Onay Kapısı: {status}")
    print(f"- Sınıflandırıcı düzeyi: {risk_level.upper()} · Uygulanan düzey: {result['effective_level'].upper()}")
    print(f"- Geçerli onaylayanlar: {', '.join(result['approvers']) or 'yok'}")
    for msg in result["messages"]:
        print(f"- {msg}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
