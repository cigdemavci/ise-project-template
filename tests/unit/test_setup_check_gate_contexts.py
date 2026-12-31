"""SPEC-001 follow-up: the setup check must notice when a live gate workflow
(approval gate, static analysis) reports a check that the Ruleset does not require."""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from scripts.check_setup import evaluate, gate_checks_from_workflows  # noqa: E402

CI = "Deterministik CI, Risk Sınıflandırma ve Test Kilidi"
APPROVAL = "Risk Düzeyine Göre Onay Kapısı"
SAST = "Statik Analiz (ruff + semgrep)"
BRANCH = {"protected": True, "protection": {"enabled": False, "required_status_checks": {"contexts": [], "checks": []}}}
CODEOWNERS = "/.github/ @a @b\n"


def _rules(*contexts):
    return [
        {"type": "pull_request"},
        {"type": "required_status_checks",
         "parameters": {"required_status_checks": [{"context": c} for c in contexts]}},
    ]


def _codes(findings):
    return {f["code"] for f in findings}


class TestGateChecksFromWorkflows(unittest.TestCase):
    def test_reads_known_gate_job_names_from_live_workflows(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "approval-gate.yml"), "w", encoding="utf-8") as f:
                f.write(f"jobs:\n  approval-gate:\n    name: {APPROVAL}\n")
            with open(os.path.join(d, "other.yml"), "w", encoding="utf-8") as f:
                f.write("jobs:\n  x:\n    name: Unrelated Job\n")
            self.assertEqual(gate_checks_from_workflows(d), [APPROVAL])

    def test_missing_directory_yields_nothing(self):
        self.assertEqual(gate_checks_from_workflows("/nonexistent/workflows"), [])

    def test_this_repository_exposes_both_new_gates(self):
        found = gate_checks_from_workflows(os.path.join(ROOT, ".github", "workflows"))
        self.assertIn(APPROVAL, found)
        self.assertIn(SAST, found)


class TestUnrequiredGateCheck(unittest.TestCase):
    def test_live_gate_not_required_is_warned(self):
        findings = evaluate(BRANCH, _rules(CI), CODEOWNERS, "org", expected_checks=[APPROVAL, SAST])
        warned = [f for f in findings if f["code"] == "GATE_CHECK_NOT_REQUIRED"]
        self.assertEqual(len(warned), 1)
        self.assertEqual(warned[0]["level"], "warning")
        self.assertIn(APPROVAL, warned[0]["message"])
        self.assertIn(SAST, warned[0]["message"])

    def test_all_gates_required_is_clean(self):
        findings = evaluate(BRANCH, _rules(CI, APPROVAL, SAST), CODEOWNERS, "org", expected_checks=[APPROVAL, SAST])
        self.assertNotIn("GATE_CHECK_NOT_REQUIRED", _codes(findings))

    def test_default_keeps_previous_behaviour(self):
        findings = evaluate(BRANCH, _rules(CI), CODEOWNERS, "org")
        self.assertNotIn("GATE_CHECK_NOT_REQUIRED", _codes(findings))


if __name__ == "__main__":
    unittest.main()
