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

Single-human mode (SPEC-003, off by default): for a PR written by an account in
`agent_accounts`, at a level listed in `single_human_mode.levels`, one human approval
can replace the two-person rule, but only together with an `Independent-Review:
<head sha> <model family>` line from a maintainer and a waiting period measured from
the PR's creation. This is not a two-person rule; see the spec's limits. Approvals
from `agent_accounts` never count, whatever the mode.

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
from datetime import datetime
from typing import Any, Dict, List, Optional

LEVELS = ("low", "medium", "high")
DECISIVE = {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}
REASON_RE = re.compile(r"^\s*Risk-Override-Reason:\s*(\S.*)$", re.MULTILINE)
INDEPENDENT_RE = re.compile(r"^Independent-Review:[ \t]+([0-9a-f]{40})[ \t]+(\S[^\r\n]*?)[ \t]*$", re.MULTILINE)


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


def _valid_approvers(
    reviews: List[Dict[str, Any]], pr_author: str, head_sha: str, excluded: Optional[set] = None
) -> List[str]:
    latest: Dict[str, Dict[str, Any]] = {}
    for review in sorted(reviews, key=lambda r: r.get("submitted_at") or ""):
        user = (review.get("user") or "").lower()
        if not user or review.get("state") not in DECISIVE:
            continue
        latest[user] = review
    approvers = []
    for user, review in latest.items():
        if user == pr_author.lower() or user in (excluded or set()):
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
    pr_created_at: str = "",
    comments: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    messages: List[str] = []
    level = _effective_level(risk_level, labels or [], label_actors or {}, pr_body, policy, messages)
    agents = {a.lower() for a in policy.get("agent_accounts", [])}
    approvers = _valid_approvers(reviews, pr_author, head_sha, agents)
    groups = {g: {m.lower() for m in members} for g, members in policy.get("groups", {}).items()}

    shm = policy.get("single_human_mode") or {}
    mode = "standard"
    rule = policy["levels"][level]
    if shm.get("enabled") is True and level in shm.get("levels", []) and pr_author.lower() in agents:
        mode = "single_human"
        rule = {"min_approvals": shm.get("min_approvals", 1), "groups": shm.get("groups", rule.get("groups", []))}
        messages.append(
            "TEK İNSAN KİPİ (SPEC-003): ajanın yazdığı PR; iki kişi kuralı yerine bir insan onayı, "
            "bağımsız inceleme kaydı ve bekleme süresi aranıyor. Bu iki kişi kuralı değildir."
        )
        approvers = _apply_waiting_period(reviews, approvers, pr_created_at, shm, messages)
        ok_ir = True
        if shm.get("independent_review", True):
            ok_ir = _has_independent_review(comments or [], head_sha, pr_author, agents, policy, messages)
    else:
        ok_ir = True

    ok = ok_ir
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
    return {
        "ok": ok,
        "risk_level": risk_level,
        "effective_level": level,
        "mode": mode,
        "approvers": approvers,
        "messages": messages,
    }


def _parse_time(value: str) -> Optional[datetime]:
    try:
        return datetime.fromisoformat((value or "").replace("Z", "+00:00"))
    except ValueError:
        return None


def _apply_waiting_period(
    reviews: List[Dict[str, Any]],
    approvers: List[str],
    pr_created_at: str,
    shm: Dict[str, Any],
    messages: List[str],
) -> List[str]:
    hours = float(shm.get("cooling_off_hours", 24))
    created = _parse_time(pr_created_at)
    if created is None:
        messages.append("PR'ın açılma zamanı okunamadı; bekleme süresi denetlenemiyor, onaylar sayılmadı.")
        return []
    latest: Dict[str, Dict[str, Any]] = {}
    for review in sorted(reviews, key=lambda r: r.get("submitted_at") or ""):
        user = (review.get("user") or "").lower()
        if user and review.get("state") in DECISIVE:
            latest[user] = review
    kept = []
    for user in approvers:
        at = _parse_time((latest.get(user) or {}).get("submitted_at") or "")
        if at is not None and (at - created).total_seconds() >= hours * 3600:
            kept.append(user)
        else:
            messages.append(f"{user}: onay, PR açıldıktan sonraki {hours:g} saatlik bekleme süresi içinde verildi; sayılmadı.")
    return kept


def _has_independent_review(
    comments: List[Dict[str, Any]],
    head_sha: str,
    pr_author: str,
    agents: set,
    policy: Dict[str, Any],
    messages: List[str],
) -> bool:
    maintainers = {m.lower() for m in policy.get("maintainers", [])}
    for comment in comments:
        user = (comment.get("user") or "").lower()
        if user not in maintainers or user == pr_author.lower() or user in agents:
            continue
        for sha, family in INDEPENDENT_RE.findall(comment.get("body") or ""):
            if sha == head_sha and family.strip():
                messages.append(f"Bağımsız inceleme kaydı: {user}, model ailesi `{family.strip()}`, güncel commit.")
                return True
    messages.append(
        "Bağımsız inceleme kaydı yok: bir maintainer'ın yorumunda kendi satırında "
        f"`Independent-Review: {head_sha or '<head sha>'} <model ailesi>` bulunmalı."
    )
    return False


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
            "body": r.get("body") or "",
        }
        for r in _paged(f"{api}/repos/{repo}/pulls/{number}/reviews", token)
    ]
    comments = [
        {"user": (c.get("user") or {}).get("login", ""), "body": c.get("body") or ""}
        for c in _paged(f"{api}/repos/{repo}/issues/{number}/comments", token)
    ]
    comments += [{"user": r["user"], "body": r["body"]} for r in reviews if r["body"]]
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
        "created_at": pr.get("created_at") or "",
        "comments": comments,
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
        pr_created_at=ctx["created_at"],
        comments=ctx["comments"],
    )
    status = "TEMİZ" if result["ok"] else "EKSİK ONAY"
    print(f"Risk Düzeyine Göre Onay Kapısı: {status}")
    print(f"- Sınıflandırıcı düzeyi: {risk_level.upper()} · Uygulanan düzey: {result['effective_level'].upper()}")
    print(f"- Kip: {result['mode']}")
    print(f"- Geçerli onaylayanlar: {', '.join(result['approvers']) or 'yok'}")
    for msg in result["messages"]:
        print(f"- {msg}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
