"""Tests-First regression suite for D4 cross-model audit findings on SPEC-002 SCM baseline."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import check_append_only_log as aol
import new_agent_worktree as nwt
import run_diff_mutation as rdm


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=str(cwd), capture_output=True, text=True, check=True
    )


class TestSCMD4AuditFixes(unittest.TestCase):
    """Verify the 4 D4 cross-audit fixes for SCM-01/02, SCM-03, and SCM-05."""

    def test_d4_fix1_prefixed_log_ids_like_aios_log_recognized_by_default(self):
        """SCM-03: default pattern must accept prefixed log headings such as ## AIOS-LOG-0001."""
        base = "# Agent Log\n\nIntro.\n\n## AIOS-LOG-0001 — First\n- ok\n"
        head = base + "\n## AIOS-LOG-0002 — Second\n- ok\n"
        violations = aol.check_log(base, head)
        self.assertEqual(violations, [])

        # Editing historical AIOS-LOG-0001 must still be caught
        tampered = "# Agent Log\n\nIntro.\n\n## AIOS-LOG-0001 — Edited\n- changed\n\n## AIOS-LOG-0002 — Second\n- ok\n"
        self.assertTrue(any("AIOS-LOG-0001" in v for v in aol.check_log(base, tampered)))

        # Duplicate AIOS-LOG-0001 must be caught
        dup = base + "\n## AIOS-LOG-0001 — Duplicate\n- dup\n"
        self.assertTrue(any("AIOS-LOG-0001" in v for v in aol.check_log(base, dup)))

    def test_d4_fix2_invalid_base_revision_fails_closed(self):
        """SCM-03: nonexistent/shallow --base SHA must fail closed (exit != 0), never silently pass."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _git(repo, "init", "-b", "main")
            _git(repo, "config", "user.name", "Test User")
            _git(repo, "config", "user.email", "test@example.invalid")
            log_file = repo / "docs" / "process" / "agent-log.md"
            log_file.parent.mkdir(parents=True)
            log_file.write_text("# Log\n\n## LOG-0001\nbody\n", encoding="utf-8")
            _git(repo, "add", ".")
            _git(repo, "commit", "-m", "init")

            rc = aol.main(["--cwd", str(repo), "--base", "deadbeef00000000", "docs/process/agent-log.md"])
            self.assertNotEqual(rc, 0)

    def test_d4_fix3_new_agent_worktree_explicitly_disables_inherited_gpgsign(self):
        """SCM-01/02: agent worktree must set commit.gpgsign=false and tag.gpgsign=false."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "demo"
            repo.mkdir()
            _git(repo, "init", "-b", "main")
            _git(repo, "config", "user.name", "Human Owner")
            _git(repo, "config", "user.email", "owner@example.invalid")
            _git(repo, "config", "--local", "commit.gpgsign", "true")
            (repo / "README.md").write_text("hi\n", encoding="utf-8")
            _git(repo, "add", "README.md")
            _git(repo, "commit", "--no-gpg-sign", "-m", "init")

            wt_path = Path(tmp) / "demo-wt-gemini"
            rc = nwt.main(
                [
                    "--cwd",
                    str(repo),
                    "--agent",
                    "gemini",
                    "--email",
                    "gemini@example.invalid",
                    "--branch",
                    "gemini/test-sign",
                    "--path",
                    str(wt_path),
                ]
            )
            self.assertEqual(rc, 0)
            gpgsign = _git(wt_path, "config", "--worktree", "--get", "commit.gpgsign").stdout.strip()
            tagsign = _git(wt_path, "config", "--worktree", "--get", "tag.gpgsign").stdout.strip()
            self.assertEqual(gpgsign, "false")
            self.assertEqual(tagsign, "false")

    def test_d4_fix4_source_dir_dot_prefix_normalization_prevents_vacuous_pass(self):
        """SCM-05: './aios' and '.' source_dir values must match real git diff paths without PASS_VACUOUS."""
        diff_aios = (
            "diff --git a/aios/core.py b/aios/core.py\n"
            "--- a/aios/core.py\n"
            "+++ b/aios/core.py\n"
            "@@ -1 +1 @@\n"
            "-x = 1\n"
            "+x = 2\n"
        )
        matched_dot_slash = rdm.parse_changed_src_lines(diff_aios, source_dir="./aios")
        self.assertIn("aios/core.py", matched_dot_slash)

        diff_root = (
            "diff --git a/app.py b/app.py\n"
            "--- a/app.py\n"
            "+++ b/app.py\n"
            "@@ -1 +1 @@\n"
            "-x = 1\n"
            "+x = 2\n"
        )
        matched_dot = rdm.parse_changed_src_lines(diff_root, source_dir=".")
        self.assertIn("app.py", matched_dot)


if __name__ == "__main__":
    unittest.main()
