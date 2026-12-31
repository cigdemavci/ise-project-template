#!/usr/bin/env python3
"""Binding CI Test-Diff Lock (Section 2 & Appendix C-G).

Detects two classes of test manipulation:
1. Any modification/deletion inside locked test directories:
   tests/contract/, tests/regression/, tests/negative/
   There is no unlock switch in this script (no environment variable, no label).
   A legitimate locked-test change is merged by the advisor through a ruleset
   bypass in `pull_request` mode after CODEOWNERS review (ADR-004).
2. Test-infrastructure changes that can neutralise locked tests without touching them
   (SPEC-001 K1): executable content in tests/**/__init__.py, any conftest.py,
   sitecustomize.py / usercustomize.py, *.pth files and pytest/tox/setup.cfg config.
3. Test weakening in ANY test file under tests:
   - Net removal of assertion statements (assert, self.assert*, expect()
   - Newly added test skips (@pytest.mark.skip, @unittest.skip, skipTest, .skip(, xit()
"""

import argparse
import re
import subprocess
import sys
from typing import Dict, List, Tuple


LOCKED_TEST_PREFIXES = (
    "tests/contract/",
    "tests/regression/",
    "tests/negative/",
)

ASSERT_PATTERN = re.compile(
    r"\b(assert\b|self\.assert\w+|assertEqual|assertTrue|assertFalse|assertRaises|expect\s*\()",
)

TEST_INFRA_BASENAMES = {
    "conftest.py",
    "sitecustomize.py",
    "usercustomize.py",
    "pytest.ini",
    "tox.ini",
    "setup.cfg",
}


def is_test_infra_path(path: str) -> bool:
    """True for files that can change how tests are collected or executed."""
    p = path.replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    base = p.rsplit("/", 1)[-1]
    if base in TEST_INFRA_BASENAMES or base.endswith(".pth"):
        return True
    return p.startswith("tests/") and base == "__init__.py"


def _has_executable_lines(lines: List[str]) -> bool:
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            return True
    return False


def is_test_infra_change(path: str, added_lines: List[str], removed_lines: List[str]) -> bool:
    """Test-infrastructure change, except a package marker that stays blank/comment-only."""
    if not is_test_infra_path(path):
        return False
    if path.rsplit("/", 1)[-1] == "__init__.py":
        return _has_executable_lines(added_lines) or _has_executable_lines(removed_lines)
    return True


SKIP_PATTERN = re.compile(
    r"(@pytest\.mark\.skip|@unittest\.skip|pytest\.skip\s*\(|self\.skipTest\s*\(|\.(skip|todo)\s*\(|\bxit\s*\(|\bxdescribe\s*\()",
)


def inspect_test_diff(
    changed_files: List[str],
    diff_lines_by_file: Dict[str, Tuple[List[str], List[str]]],
    allow_locked_override: bool = False,
) -> List[str]:
    violations: List[str] = []

    for raw_path in changed_files:
        path = raw_path.replace("\\", "/")
        while path.startswith("./"):
            path = path[2:]

        added_lines, removed_lines = diff_lines_by_file.get(path, ([], []))

        if is_test_infra_change(path, added_lines, removed_lines):
            violations.append(
                f"[TEST ALTYAPISI] {path} değiştirildi. Test toplama/çalıştırma altyapısı kilitli testleri "
                "dokunmadan etkisiz kılabilir; lab sorumlusu incelemesi ve bypass gerekir (SPEC-001 K1)."
            )

        if any(path.startswith(prefix) for prefix in LOCKED_TEST_PREFIXES):
            if not allow_locked_override:
                violations.append(
                    f"[KİLİTLİ TEST] {path} değiştirildi. Kilitli test dizinleri ayrı insan onayı olmadan değiştirilemez."
                )
            continue

        if not path.startswith("tests/"):
            continue

        added_asserts = sum(1 for line in added_lines if ASSERT_PATTERN.search(line))
        removed_asserts = sum(1 for line in removed_lines if ASSERT_PATTERN.search(line))
        if removed_asserts > added_asserts:
            violations.append(
                f"[TEST ZAYIFLATMA] {path}: {removed_asserts} assert satırı silindi, yalnızca {added_asserts} eklendi."
            )

        added_skips = sum(1 for line in added_lines if SKIP_PATTERN.search(line))
        removed_skips = sum(1 for line in removed_lines if SKIP_PATTERN.search(line))
        if added_skips > removed_skips:
            violations.append(
                f"[ARTAN SKIP] {path}: {added_skips - removed_skips} yeni test skip ifadesi eklendi."
            )

    return violations


def collect_git_diff(base_ref: str, head_ref: str, cwd: str = None) -> Tuple[List[str], Dict[str, Tuple[List[str], List[str]]]]:
    files_out = subprocess.check_output(
        ["git", "diff", "--no-renames", "--name-only", f"{base_ref}...{head_ref}"],
        text=True,
        cwd=cwd,
    )
    changed_files = [line.strip() for line in files_out.splitlines() if line.strip()]
    diff_by_file: Dict[str, Tuple[List[str], List[str]]] = {f: ([], []) for f in changed_files}

    diff_out = subprocess.check_output(
        ["git", "diff", "--no-renames", "-U0", f"{base_ref}...{head_ref}"],
        text=True,
        errors="replace",
        cwd=cwd,
    )
    current_file = ""
    for line in diff_out.splitlines():
        if line.startswith("diff --git "):
            current_file = ""
        elif line.startswith("--- a/"):
            current_file = line[6:].strip()
            diff_by_file.setdefault(current_file, ([], []))
        elif line.startswith("+++ b/"):
            current_file = line[6:].strip()
            diff_by_file.setdefault(current_file, ([], []))
        elif line.startswith("+") and not line.startswith("+++"):
            if current_file:
                diff_by_file[current_file][0].append(line[1:])
        elif line.startswith("-") and not line.startswith("---"):
            if current_file:
                diff_by_file[current_file][1].append(line[1:])

    return changed_files, diff_by_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify locked tests and detect weakened assertions or added skips.")
    parser.add_argument("--base", default="HEAD~1", help="Base git ref")
    parser.add_argument("--head", default="HEAD", help="Head git ref")
    args = parser.parse_args()

    try:
        changed_files, diff_by_file = collect_git_diff(args.base, args.head)
    except subprocess.CalledProcessError as exc:
        print(f"git diff çalıştırılamadı: {exc}", file=sys.stderr)
        sys.exit(2)

    violations = inspect_test_diff(changed_files, diff_by_file, allow_locked_override=False)
    if violations:
        print("CI Test-Diff Kilidi BAŞARISIZ:", file=sys.stderr)
        for v in violations:
            print(f"  - {v}", file=sys.stderr)
        sys.exit(1)

    print("CI Test-Diff Kilidi TEMİZ: Kilitli test ihlali veya test zayıflatma tespit edilmedi.")


if __name__ == "__main__":
    main()
