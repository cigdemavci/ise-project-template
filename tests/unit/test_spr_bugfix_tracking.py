"""Tests-first unit tests for SPEC-004 Native Git & GitHub SPR/Bugfix Tracking."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


class TestSprTemplatesAndTaxonomy(unittest.TestCase):
    """Verify native GitHub templates, label taxonomy, and Git commit template."""

    def test_spr_issue_form_exists_with_required_fields(self) -> None:
        form_path = REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "spr-bugfix.yml"
        self.assertTrue(form_path.is_file(), f"Missing SPR issue form: {form_path}")
        text = form_path.read_text(encoding="utf-8")
        for token in (
            "name:",
            "labels:",
            "spr",
            "spr:triage",
            "sev:s1-blocker",
            "id: severity",
            "id: component",
            "id: reproduction",
            "id: expected_actual",
            "id: root_cause",
            "id: verification",
            "required: true",
        ):
            self.assertIn(token, text, f"SPR issue form missing required token: {token}")

    def test_issue_template_config_preserves_blank_issues(self) -> None:
        config_path = REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "config.yml"
        self.assertTrue(config_path.is_file(), f"Missing issue chooser config: {config_path}")
        text = config_path.read_text(encoding="utf-8")
        self.assertIn("blank_issues_enabled: true", text)

    def test_spr_pr_template_exists_with_native_autoclose(self) -> None:
        pr_tpl = REPO_ROOT / ".github" / "PULL_REQUEST_TEMPLATE" / "spr-bugfix.md"
        self.assertTrue(pr_tpl.is_file(), f"Missing SPR PR template: {pr_tpl}")
        text = pr_tpl.read_text(encoding="utf-8")
        self.assertIn("Fixes #", text)
        self.assertIn("SPR-ID:", text)
        self.assertIn("Root-Cause", text)
        self.assertIn("D3", text)

    def test_spr_labels_taxonomy_schema_and_colors(self) -> None:
        labels_path = REPO_ROOT / ".github" / "spr-labels.json"
        self.assertTrue(labels_path.is_file(), f"Missing SPR label taxonomy: {labels_path}")
        data = json.loads(labels_path.read_text(encoding="utf-8"))
        self.assertIsInstance(data, list)
        self.assertGreaterEqual(len(data), 11)

        names = set()
        hex_re = re.compile(r"^[0-9a-fA-F]{6}$")
        for entry in data:
            self.assertIn("name", entry)
            self.assertIn("color", entry)
            self.assertIn("description", entry)
            self.assertNotIn(entry["name"], names, f"Duplicate label: {entry['name']}")
            names.add(entry["name"])
            self.assertRegex(entry["color"], hex_re)
            self.assertTrue(entry["description"].strip())

        required = {
            "spr",
            "sev:s1-blocker",
            "sev:s2-high",
            "sev:s3-medium",
            "sev:s4-low",
            "spr:triage",
            "spr:confirmed",
            "spr:in-progress",
            "spr:awaiting-verification",
            "spr:verified",
            "spr:regression",
            "spr:d4-audit",
        }
        self.assertTrue(required.issubset(names), f"Missing labels: {required - names}")

    def test_git_commit_template_declares_native_trailers(self) -> None:
        tpl_path = REPO_ROOT / "profiles" / "git" / "spr-commit-template.txt"
        self.assertTrue(tpl_path.is_file(), f"Missing Git commit template: {tpl_path}")
        text = tpl_path.read_text(encoding="utf-8")
        for trailer in ("SPR-ID:", "Fixes:", "Root-Cause:", "Regression-Test:"):
            self.assertIn(trailer, text)


class TestCheckSprBugfix(unittest.TestCase):
    """Verify deterministic fail-closed SPR PR gate logic."""

    def test_non_spr_pr_is_skipped_cleanly(self) -> None:
        import check_spr_bugfix

        result = check_spr_bugfix.evaluate_spr_pr(
            branch="feat/dashboard-chart",
            title="feat(ui): add summary chart",
            labels=["enhancement"],
            pr_body="Adds a new chart component.",
            commit_messages=["feat(ui): add chart"],
            changed_files=["src/ui/chart.py"],
        )
        self.assertEqual(result["decision"], "SKIPPED_NOT_SPR")
        self.assertEqual(result["errors"], [])

    def test_spr_branch_without_issue_link_fails_closed(self) -> None:
        import check_spr_bugfix

        result = check_spr_bugfix.evaluate_spr_pr(
            branch="fix/null-pointer-scheduler",
            title="fix(scheduler): guard empty queue",
            labels=[],
            pr_body="Guards against empty queue.",
            commit_messages=["fix(scheduler): guard empty queue"],
            changed_files=["src/scheduler.py", "tests/unit/test_scheduler.py"],
        )
        self.assertEqual(result["decision"], "REJECTED")
        self.assertTrue(any("Fixes #" in err or "SPR-ID" in err for err in result["errors"]))

    def test_spr_pr_with_pr_body_closing_keyword_and_test_passes(self) -> None:
        import check_spr_bugfix

        result = check_spr_bugfix.evaluate_spr_pr(
            branch="fix/42-empty-queue",
            title="fix(scheduler): prevent crash on empty queue",
            labels=["spr"],
            pr_body="Root cause fixed.\n\nFixes #42\n",
            commit_messages=["fix(scheduler): guard empty queue"],
            changed_files=["src/scheduler.py", "tests/unit/test_scheduler.py"],
        )
        self.assertEqual(result["decision"], "ACCEPTED")
        self.assertEqual(result["linked_issues"], [42])
        self.assertEqual(result["errors"], [])

    def test_spr_pr_with_git_trailer_only_and_test_passes(self) -> None:
        import check_spr_bugfix

        result = check_spr_bugfix.evaluate_spr_pr(
            branch="bugfix/memory-leak",
            title="SPR-77: close sqlite connection",
            labels=[],
            pr_body="See commit trailer.",
            commit_messages=[
                "fix(vault): close sqlite connection\n\nSPR-ID: #77\nRoot-Cause: missing contextlib.closing\n"
            ],
            changed_files=["src/vault.py", "tests/unit/test_vault.py"],
        )
        self.assertEqual(result["decision"], "ACCEPTED")
        self.assertEqual(result["linked_issues"], [77])

    def test_spr_code_change_without_regression_test_rejected_even_with_waiver(self) -> None:
        import check_spr_bugfix

        result = check_spr_bugfix.evaluate_spr_pr(
            branch="fix/19-parser-bug",
            title="fix(parser): handle blank line",
            labels=["spr"],
            pr_body="Fixes #19\nNo-Regression-Test-Reason: trivial one-liner",
            commit_messages=["fix(parser): handle blank line\n\nSPR-ID: #19"],
            changed_files=["src/parser.py"],
        )
        self.assertEqual(result["decision"], "REJECTED")
        self.assertTrue(any("test" in err.lower() for err in result["errors"]))

    def test_spr_docs_only_fix_accepts_explicit_waiver_reason(self) -> None:
        import check_spr_bugfix

        result = check_spr_bugfix.evaluate_spr_pr(
            branch="spr/88-spec-typo",
            title="fix(docs): correct threshold formula",
            labels=["spr"],
            pr_body="Closes #88\nNo-Regression-Test-Reason: documentation-only formula typo",
            commit_messages=["fix(docs): correct formula\n\nFixes: #88"],
            changed_files=["docs/specs/SPEC-004-native-spr-bugfix-tracking.md"],
        )
        self.assertEqual(result["decision"], "ACCEPTED")
        self.assertEqual(result["linked_issues"], [88])

    def test_spr_empty_diff_fails_closed_against_pass_vacuous(self) -> None:
        import check_spr_bugfix

        result = check_spr_bugfix.evaluate_spr_pr(
            branch="fix/99-empty",
            title="fix: empty diff",
            labels=["spr"],
            pr_body="Fixes #99",
            commit_messages=["fix: noop\n\nSPR-ID: #99"],
            changed_files=[],
        )
        self.assertEqual(result["decision"], "REJECTED")
        self.assertTrue(any("PASS_VACUOUS" in err or "boş" in err.lower() for err in result["errors"]))

    def test_cli_invalid_base_ref_fails_closed(self) -> None:
        script = SCRIPTS_DIR / "check_spr_bugfix.py"
        self.assertTrue(script.is_file())
        proc = subprocess.run(
            [
                sys.executable,
                str(script),
                "--base",
                "nonexistent-ref-xyz-999999",
                "--head",
                "HEAD",
                "--branch",
                "fix/1-test",
                "--title",
                "fix: test",
            ],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0)


class TestSetupSprLabels(unittest.TestCase):
    """Verify native GitHub label setup helper."""

    def test_build_gh_commands_and_validate_repo_slug(self) -> None:
        import setup_spr_labels

        labels_path = REPO_ROOT / ".github" / "spr-labels.json"
        labels = setup_spr_labels.load_labels(labels_path)
        cmds = setup_spr_labels.build_gh_label_commands("cigdemavci/ai-native-os", labels)
        self.assertEqual(len(cmds), len(labels))
        self.assertEqual(cmds[0][:3], ["gh", "label", "create"])
        self.assertIn("--force", cmds[0])
        self.assertIn("cigdemavci/ai-native-os", cmds[0])

        with self.assertRaises(ValueError):
            setup_spr_labels.validate_repo_slug("invalid-repo-slug")


if __name__ == "__main__":
    unittest.main()
