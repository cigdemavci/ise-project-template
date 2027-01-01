"""SPEC-008: the reusable workflow reads the package allowlist from the PR's base commit.

The behaviour tests run the shell fragment that lives in the workflow itself
(between the `# >>> ise-base-allowlist` and `# <<< ise-base-allowlist` markers),
so the test cannot drift from what CI actually executes.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = (
    REPO_ROOT / ".github" / "workflows" / "reusable-assurance-gates.yml",
    REPO_ROOT / "docs" / "ci" / "reusable-assurance-gates.yml",
)
START = "# >>> ise-base-allowlist"
END = "# <<< ise-base-allowlist"
GATE = REPO_ROOT / "scripts" / "check_dependencies.py"


def extract_fragment(text: str) -> str:
    """Return the marked shell fragment, dedented, or '' if the markers are absent."""
    m = re.search(re.escape(START) + r".*?\n(.*?)^[ \t]*" + re.escape(END), text, re.S | re.M)
    return textwrap.dedent(m.group(1)) if m else ""


def git(cwd: str, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class TestReusableAllowlistFromBase(unittest.TestCase):
    def test_dependency_gate_is_called_with_base_allowlist(self) -> None:
        for wf in WORKFLOWS:
            with self.subTest(workflow=str(wf.relative_to(REPO_ROOT))):
                text = wf.read_text(encoding="utf-8")
                calls = [ln for ln in text.splitlines() if "check_dependencies.py" in ln and "--base" in ln]
                self.assertTrue(calls, "check_dependencies.py çağrısı bulunamadı")
                for ln in calls:
                    self.assertIn('--allowlist "$BASE_ALLOWLIST"', ln)
                self.assertIn('git show "$BASE_SHA:.github/allowed-packages.txt"', extract_fragment(text))

    def _run(self, base_has_allowlist: bool) -> subprocess.CompletedProcess:
        text = WORKFLOWS[0].read_text(encoding="utf-8")
        fragment = extract_fragment(text)
        self.assertTrue(fragment, "işaretli kabuk parçası workflow'da yok")
        with tempfile.TemporaryDirectory() as tmp:
            repo = os.path.join(tmp, "repo")
            os.makedirs(os.path.join(repo, ".github"))
            git(repo, "init", "-q")
            git(repo, "config", "user.email", "t@example.invalid")
            git(repo, "config", "user.name", "t")
            Path(repo, "requirements.txt").write_text("pytest==8.3.0\n", encoding="utf-8")
            if base_has_allowlist:
                Path(repo, ".github", "allowed-packages.txt").write_text("pytest\n", encoding="utf-8")
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "base")
            base = git(repo, "rev-parse", "HEAD")
            # The PR adds a package AND allowlists it itself.
            with open(os.path.join(repo, "requirements.txt"), "a", encoding="utf-8") as f:
                f.write("requests>=2.31\n")
            with open(os.path.join(repo, ".github", "allowed-packages.txt"), "a", encoding="utf-8") as f:
                f.write("requests\n")
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "pr")
            head = git(repo, "rev-parse", "HEAD")
            script = fragment + textwrap.dedent(
                f"""
                "{sys.executable}" -I "{GATE}" --base "$BASE_SHA" --head "$HEAD_SHA" --allowlist "$BASE_ALLOWLIST"
                """
            )
            env = {k: v for k, v in os.environ.items() if k != "GITHUB_STEP_SUMMARY"}
            env.update(BASE_SHA=base, HEAD_SHA=head, RUNNER_TEMP=tmp)
            return subprocess.run(["bash", "-c", script], cwd=repo, env=env, capture_output=True, text=True)

    def test_pr_cannot_allowlist_its_own_package(self) -> None:
        proc = self._run(base_has_allowlist=True)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("requests", proc.stdout)

    def test_missing_base_allowlist_fails_closed(self) -> None:
        proc = self._run(base_has_allowlist=False)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("boş izin listesi", proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
