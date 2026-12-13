#!/usr/bin/env python3
"""Deterministic fail-closed gate for SPEC-004 Native Git & GitHub SPR/Bugfix PRs.

Validates:
1. Whether a PR is an SPR/bugfix PR (branch prefix, title prefix, or label).
2. Non-empty diff (`PASS_VACUOUS` prevention, SCM-05).
3. Native GitHub closing keyword (`Fixes #N` / `Closes #N` / `Resolves #N`) in PR body
   OR native Git commit trailer (`SPR-ID: #N` / `Fixes: #N`).
4. Regression test presence for any code change; explicit `No-Regression-Test-Reason:`
   waiver is accepted ONLY for docs/config-only SPR fixes.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from typing import Dict, List, Sequence

SPR_BRANCH_PREFIXES = ("fix/", "bugfix/", "spr/", "hotfix/")
SPR_TITLE_RE = re.compile(r"^\s*(fix(\([^)]+\))?:|\[?SPR[-#\s]?\d*\]?)", re.IGNORECASE)
SPR_LABELS = {"spr", "bug", "spr:regression", "spr:d4-audit"}

CLOSING_KEYWORD_RE = re.compile(
    r"\b(?:fix(?:e[sd])?|close[sd]?|resolve[sd]?)\s*:?\s*(?:[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)?#(\d+)\b",
    re.IGNORECASE,
)
TRAILER_SPR_RE = re.compile(r"(?im)^(?:SPR-ID|Fixes|Closes|Resolves)\s*:\s*#(\d+)\s*$")
WAIVER_RE = re.compile(r"(?im)^No-Regression-Test-Reason\s*:\s*(\S.+)$")

CODE_EXTENSIONS = (".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".java", ".c", ".cpp", ".h", ".sh")
NON_CODE_PREFIXES = ("docs/", ".github/ISSUE_TEMPLATE/", ".github/PULL_REQUEST_TEMPLATE/")


def normalize_path(path: str) -> str:
    cleaned = path.strip().replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned


def is_spr_pr(branch: str, title: str, labels: Sequence[str]) -> bool:
    """Return True when branch, title, or labels mark this PR as an SPR/bugfix."""
    low_branch = branch.strip().lower()
    if any(low_branch.startswith(prefix) for prefix in SPR_BRANCH_PREFIXES):
        return True
    if SPR_TITLE_RE.search(title.strip()):
        return True
    low_labels = {lbl.strip().lower() for lbl in labels if lbl.strip()}
    return bool(low_labels & SPR_LABELS)


def is_test_file(path: str) -> bool:
    p = normalize_path(path)
    return p.startswith("tests/") or p.endswith("_test.py") or "/test_" in p or p.startswith("test_")


def is_code_file(path: str) -> bool:
    p = normalize_path(path)
    if is_test_file(p):
        return False
    if any(p.startswith(prefix) for prefix in NON_CODE_PREFIXES):
        return False
    return p.endswith(CODE_EXTENSIONS)


def extract_linked_issues(pr_body: str, commit_messages: Sequence[str]) -> List[int]:
    """Extract sorted unique SPR issue numbers from PR closing keywords and Git trailers."""
    found = {int(m.group(1)) for m in CLOSING_KEYWORD_RE.finditer(pr_body or "")}
    for msg in commit_messages:
        for match in TRAILER_SPR_RE.finditer(msg or ""):
            found.add(int(match.group(1)))
    return sorted(found)


def has_valid_docs_waiver(pr_body: str) -> bool:
    match = WAIVER_RE.search(pr_body or "")
    if not match:
        return False
    reason = match.group(1).strip().strip("`<>").lower()
    return bool(reason) and reason not in {"n/a", "none", "tbd", "-"}


def evaluate_spr_pr(
    branch: str,
    title: str,
    labels: Sequence[str],
    pr_body: str,
    commit_messages: Sequence[str],
    changed_files: Sequence[str],
) -> Dict[str, object]:
    """Deterministically evaluate SPEC-004 SPR PR compliance."""
    if not is_spr_pr(branch, title, labels):
        return {
            "decision": "SKIPPED_NOT_SPR",
            "linked_issues": [],
            "test_files": [],
            "code_files": [],
            "errors": [],
        }

    normalized = [normalize_path(f) for f in changed_files if f and f.strip()]
    linked = extract_linked_issues(pr_body, commit_messages)
    test_files = [f for f in normalized if is_test_file(f)]
    code_files = [f for f in normalized if is_code_file(f)]
    errors: List[str] = []

    if not normalized:
        errors.append("PASS_VACUOUS engeli: SPR PR'inda degisen dosya listesi bos olamaz.")
    if not linked:
        errors.append(
            "SPR baglantisi eksik: PR govdesinde `Fixes #<SPR-No>` veya commit mesajinda `SPR-ID: #<SPR-No>` trailer'i zorunludur."
        )
    if code_files and not test_files:
        errors.append(
            "Regresyon testi eksik: kod degisikligi iceren SPR PR'larinda en az bir test dosyasi (`tests/...`) eklenmeli/guncellenmelidir."
        )
    elif normalized and not code_files and not test_files and not has_valid_docs_waiver(pr_body):
        errors.append(
            "Kodsuz SPR PR'inda test dosyasi yoksa `No-Regression-Test-Reason: <gerekce>` satiri zorunludur."
        )

    return {
        "decision": "ACCEPTED" if not errors else "REJECTED",
        "linked_issues": linked,
        "test_files": test_files,
        "code_files": code_files,
        "errors": errors,
    }


def collect_git_context(base: str, head: str, cwd: str | None = None) -> tuple[List[str], List[str]]:
    """Read changed files and commit messages from git fail-closed."""
    files_out = subprocess.check_output(
        ["git", "diff", "--no-renames", "--name-only", f"{base}...{head}"],
        text=True,
        stderr=subprocess.PIPE,
        cwd=cwd,
    )
    changed_files = [line.strip() for line in files_out.splitlines() if line.strip()]

    log_out = subprocess.check_output(
        ["git", "log", "--format=%B%x1e", f"{base}..{head}"],
        text=True,
        stderr=subprocess.PIPE,
        cwd=cwd,
    )
    commit_messages = [entry.strip() for entry in log_out.split("\x1e") if entry.strip()]
    return changed_files, commit_messages


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate native Git/GitHub SPR bugfix PR compliance (SPEC-004).")
    parser.add_argument("--base", required=True, help="Base git ref/SHA")
    parser.add_argument("--head", default="HEAD", help="Head git ref/SHA")
    parser.add_argument("--branch", default="", help="PR head branch name")
    parser.add_argument("--title", default="", help="PR title")
    parser.add_argument("--labels", default="", help="Comma-separated PR label names")
    parser.add_argument("--pr-body-env", default="PR_BODY", help="Env var holding PR body text")
    parser.add_argument("--json", action="store_true", help="Emit JSON verdict")
    args = parser.parse_args(argv)

    try:
        changed_files, commit_messages = collect_git_context(args.base, args.head)
    except subprocess.CalledProcessError as exc:
        print(f"HATA (fail-closed): geçersiz git referansı veya diff okunamadı: {exc.stderr.strip()}", file=sys.stderr)
        return 2

    labels = [item.strip() for item in args.labels.split(",") if item.strip()]
    pr_body = os.environ.get(args.pr_body_env, "")
    verdict = evaluate_spr_pr(
        branch=args.branch,
        title=args.title,
        labels=labels,
        pr_body=pr_body,
        commit_messages=commit_messages,
        changed_files=changed_files,
    )

    if args.json:
        print(json.dumps(verdict, ensure_ascii=False, indent=2))
    else:
        print(f"SPR Gate Kararı: {verdict['decision']}")
        if verdict["linked_issues"]:
            print(f"Bağlı SPR Issue(lar): {', '.join(f'#{n}' for n in verdict['linked_issues'])}")
        for err in verdict["errors"]:
            print(f"  - HATA: {err}")

    return 0 if verdict["decision"] in {"ACCEPTED", "SKIPPED_NOT_SPR"} else 1


if __name__ == "__main__":
    sys.exit(main())
