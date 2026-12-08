#!/usr/bin/env python3
"""Verify tests-first commit ordering (Defeater D3 deterministic evidence, Section 7 p.13).

In High-Risk PRs, tests must be written and committed from the spec *before*
implementation code so tests and code do not derive from the same flawed code interpretation.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from typing import Dict, List, Sequence, Set, Tuple


def normalize_path(path: str) -> str:
    p = path.strip().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    return p


def is_test_file(path: str) -> bool:
    p = normalize_path(path)
    return p.startswith("tests/") or p.endswith("_test.py") or "/test_" in p


def is_src_file(path: str) -> bool:
    p = normalize_path(path)
    return p.startswith("src/") or (
        p.endswith((".py", ".ts", ".tsx", ".js", ".go", ".rs", ".java"))
        and not is_test_file(p)
        and not p.startswith(("scripts/", "docs/", ".agents/", ".claude/", ".github/"))
    )


TEST_CONTENT_RE = re.compile(r"^\+(?!\+\+).*(\bdef test_\w*|\bassert\b|self\.assert\w+|\bexpect\s*\()")


def diff_adds_test_content(diff_text: str) -> bool:
    """True if the diff ADDS a test function or an assertion (SPEC-001 K9)."""
    return any(TEST_CONTENT_RE.search(line) for line in diff_text.splitlines())


def substantive_test_commits(commits: Sequence[Tuple[str, Sequence[str]]], cwd: str | None = None) -> Set[str]:
    out: Set[str] = set()
    for sha, files in commits:
        test_files = [f for f in files if is_test_file(f)]
        if not test_files:
            continue
        diff = subprocess.run(
            ["git", "show", "-U0", "--no-renames", "--format=", sha, "--", *test_files],
            capture_output=True,
            text=True,
            errors="replace",
            cwd=cwd,
        ).stdout
        if diff_adds_test_content(diff):
            out.add(sha)
    return out


def get_commit_file_history(base: str, head: str, cwd: str | None = None) -> List[Tuple[str, List[str]]]:
    """Return topological (ancestor-first) list of (commit_sha, [changed_files]).

    Uses `--topo-order --reverse` so forged commit timestamps cannot reorder
    parent/child commits to bypass Defeater D3.
    """
    out = subprocess.check_output(
        [
            "git",
            "log",
            "--topo-order",
            "--reverse",
            "--no-renames",
            "--name-only",
            "--pretty=format:COMMIT:%H",
            f"{base}..{head}",
        ],
        text=True,
        cwd=cwd,
    )
    commits: List[Tuple[str, List[str]]] = []
    current_sha = ""
    current_files: List[str] = []
    for raw in out.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("COMMIT:"):
            if current_sha:
                commits.append((current_sha, current_files))
            current_sha = line.split(":", 1)[1].strip()
            current_files = []
        else:
            current_files.append(normalize_path(line))
    if current_sha:
        commits.append((current_sha, current_files))
    return commits


def evaluate_commit_order(
    commits: Sequence[Tuple[str, Sequence[str]]],
    substantive_test_commits: Set[str] | None = None,
) -> Dict[str, object]:
    """Check whether tests were committed strictly before src implementation commits.

    With `substantive_test_commits`, only a commit that actually adds a test function or
    assertion counts as the tests-first commit (an empty/whitespace test commit does not).
    """
    first_test_idx: int | None = None
    first_src_idx: int | None = None
    first_test_sha: str | None = None
    first_src_sha: str | None = None

    for idx, (sha, files) in enumerate(commits):
        has_test = any(is_test_file(f) for f in files) and (
            substantive_test_commits is None or sha in substantive_test_commits
        )
        has_src = any(is_src_file(f) for f in files)
        if has_test and first_test_idx is None:
            first_test_idx = idx
            first_test_sha = sha
        if has_src and first_src_idx is None:
            first_src_idx = idx
            first_src_sha = sha

    violations: List[str] = []
    if first_src_idx is not None:
        if first_test_idx is None:
            violations.append(
                f"[D3 İHLALİ] Kaynak kod değişikliği ({first_src_sha[:8]}) var ancak PR içinde test commit'i yok."
            )
        elif first_test_idx > first_src_idx:
            violations.append(
                f"[D3 İHLALİ] Kaynak kod ({first_src_sha[:8]}) testlerden ({first_test_sha[:8]}) ÖNCE commit edilmiş; "
                "yüksek riskli görevlerde testler koddan önce ayrı commit ile eklenmelidir."
            )
        elif first_test_idx == first_src_idx:
            violations.append(
                f"[D3 UYARI/İHLAL] Test ve kaynak kod aynı ilk commit'te ({first_src_sha[:8]}) birleşik; "
                "spec-temelli bağımsız test kanıtı için testler koddan önce ayrı commit edilmelidir."
            )

    return {
        "ok": len(violations) == 0,
        "commit_count": len(commits),
        "first_test_commit": first_test_sha,
        "first_src_commit": first_src_sha,
        "violations": violations,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify tests-before-code commit ordering (Defeater D3).")
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--cwd", default=None)
    args = parser.parse_args()

    commits = get_commit_file_history(args.base, args.head, cwd=args.cwd)
    result = evaluate_commit_order(commits, substantive_test_commits(commits, cwd=args.cwd))

    if result["ok"]:
        print("D3 Commit Sırası Kontrolü: TEMİZ (testler koddan önce commit edilmiş veya src değişikliği yok).")
        if result["first_test_commit"]:
            print(f"- İlk test commit'i: {str(result['first_test_commit'])[:10]}")
        if result["first_src_commit"]:
            print(f"- İlk src commit'i:  {str(result['first_src_commit'])[:10]}")
        return 0

    print("D3 Commit Sırası Kontrolü: İHLAL TESPİT EDİLDİ!")
    for v in result["violations"]:
        print(f"- {v}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
