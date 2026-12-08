#!/usr/bin/env python3
"""Run the locked tests from the BASE commit in isolation (SPEC-001 K1, Defeater D1).

The regular suite imports every package under tests/, so a change to e.g.
tests/unit/__init__.py can monkeypatch `unittest` and make locked contract tests
pass vacuously without touching them. This runner closes that path:

1. Copies the head working tree WITHOUT the tests/ directory into a temp dir.
2. Restores tests/__init__.py and the locked directories (contract, regression,
   negative) exactly as they are at the base commit.
3. Runs `python -I -B -m unittest discover` on the locked directories only:
   -I ignores PYTHON* env vars, the user site and the current directory on
   sys.path, so a repo-level sitecustomize.py is not loaded; -B writes no bytecode.

Limit: code under src/ is still the code under test; a patch placed there is
reviewed by humans (it is the change itself), not by this runner.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from typing import List, Tuple

LOCKED_DIRS = ("tests/contract", "tests/regression", "tests/negative")
NO_TESTS_RAN = 5


def _git(args: List[str], cwd: str, **kw) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, **kw)


def _copy_head_without_tests(cwd: str, dest: str) -> None:
    listed = _git(["ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd).stdout
    for raw in listed.split(b"\0"):
        if not raw:
            continue
        rel = raw.decode("utf-8", "surrogateescape")
        if rel == "tests" or rel.startswith("tests/"):
            continue
        src = os.path.join(cwd, rel)
        if os.path.islink(src) or not os.path.isfile(src):
            continue
        dst = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)


def _restore_base_tests(base: str, cwd: str, dest: str) -> List[str]:
    """Write base versions of tests/__init__.py and locked dirs; return locked dirs present at base."""
    present: List[str] = []
    paths = ["tests/__init__.py", *LOCKED_DIRS]
    listed = _git(["ls-tree", "-r", "-z", "--name-only", base, "--", *paths], cwd).stdout
    for raw in listed.split(b"\0"):
        if not raw:
            continue
        rel = raw.decode("utf-8", "surrogateescape")
        blob = _git(["show", f"{base}:{rel}"], cwd)
        if blob.returncode != 0:
            continue
        dst = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(blob.stdout)
        for locked in LOCKED_DIRS:
            if rel.startswith(locked + "/") and locked not in present:
                present.append(locked)
    # unittest discovery needs package markers even if the base repo omitted them
    for locked in present:
        for pkg in ("tests", locked):
            marker = os.path.join(dest, pkg, "__init__.py")
            if not os.path.exists(marker):
                open(marker, "w").close()
    return present


def run_isolated(base: str, cwd: str = ".", timeout: int = 600) -> Tuple[int, str]:
    cwd = os.path.abspath(cwd)
    with tempfile.TemporaryDirectory(prefix="ise-locked-") as tmp:
        _copy_head_without_tests(cwd, tmp)
        present = _restore_base_tests(base, cwd, tmp)
        if not present:
            return 0, "İzole Kilitli Test Koşusu: base commit'te kilitli test dizini yok; atlandı."

        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        outputs: List[str] = []
        rc = 0
        for locked in present:
            proc = subprocess.run(
                [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", locked, "-t", "."],
                cwd=tmp,
                capture_output=True,
                text=True,
                env=env,
                timeout=timeout,
            )
            outputs.append(f"--- {locked} (base sürümü) ---\n{proc.stdout}{proc.stderr}".rstrip())
            # 5 = "no tests ran" (Python 3.12+): an empty locked dir (only .gitkeep) is not a failure.
            if proc.returncode not in (0, NO_TESTS_RAN):
                rc = 1
        verdict = "TEMİZ" if rc == 0 else "BAŞARISIZ"
        header = (
            f"İzole Kilitli Test Koşusu (D1, base={base[:10]}): {verdict} — "
            f"kilitli testler base sürümleriyle, tests/unit olmadan, `python -I -B` ile çalıştırıldı."
        )
        return rc, header + "\n" + "\n".join(outputs)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run base-version locked tests in an isolated copy (SPEC-001 K1).")
    parser.add_argument("--base", required=True, help="Base commit whose locked tests are authoritative")
    parser.add_argument("--cwd", default=".")
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    rc, out = run_isolated(args.base, args.cwd, timeout=args.timeout)
    print(out)
    return rc


if __name__ == "__main__":
    sys.exit(main())
