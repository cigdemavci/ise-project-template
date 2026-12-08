"""Tests for the stochastic pass^k demo suite and the repository setup check.

Written before the implementation (D3: tests first).
"""
from __future__ import annotations

import json
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "evals"))

from scripts.check_setup import evaluate, has_errors, render_markdown  # noqa: E402
from scripts.run_pass_k_eval import evaluate_suite  # noqa: E402
import stochastic_agent_sim  # noqa: E402


class TestStochasticAgentSim(unittest.TestCase):
    def test_success_rate_tracks_probability(self):
        rng = random.Random(1234)
        trials = 4000
        ok = sum(stochastic_agent_sim.simulate(0.8, rng)[0] for _ in range(trials))
        self.assertAlmostEqual(ok / trials, 0.8, delta=0.03)

    def test_probability_bounds_are_enforced(self):
        for bad in (-0.1, 1.1):
            with self.assertRaises(ValueError):
                stochastic_agent_sim.simulate(bad, random.Random(0))

    def test_outputs_vary_between_trials(self):
        rng = random.Random(7)
        outputs = {stochastic_agent_sim.simulate(0.5, rng)[1] for _ in range(20)}
        self.assertGreater(len(outputs), 1)

    def test_cli_exit_code_reflects_outcome(self):
        script = os.path.join(ROOT, "evals", "stochastic_agent_sim.py")
        ok = subprocess.run([sys.executable, script, "--p", "1.0"], capture_output=True, text=True)
        fail = subprocess.run([sys.executable, script, "--p", "0.0"], capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0)
        self.assertEqual(fail.returncode, 1)


class TestStochasticSuiteShowsPassKGap(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "evals", "stochastic_tasks.json"), encoding="utf-8") as f:
            self.suite = json.load(f)

    def test_suite_has_ten_tasks_with_valid_probabilities(self):
        tasks = self.suite["tasks"]
        self.assertEqual(len(tasks), 10)
        for t in tasks:
            self.assertIn("stochastic_agent_sim.py", t["command"])
            self.assertTrue(0.0 < float(t["success_probability"]) <= 1.0)

    def test_pass_pow_k_is_clearly_below_pass_at_1(self):
        rng = random.Random(42)
        probs = {t["command"]: float(t["success_probability"]) for t in self.suite["tasks"]}

        def fake_runner(cmd, timeout, cwd):
            ok, out = stochastic_agent_sim.simulate(probs[cmd], rng)
            return ok, out, 1.0

        report = evaluate_suite(self.suite["tasks"], k=5, runner=fake_runner)
        self.assertGreater(report["pass_at_1"], 0.7)
        self.assertLess(report["pass_pow_k"], report["pass_at_1"] - 0.15)
        self.assertGreaterEqual(report["pass_at_k"], report["pass_at_1"])


PROTECTED_BRANCH = {"protected": True, "protection": {"enabled": False, "required_status_checks": {"contexts": [], "checks": []}}}
UNPROTECTED_BRANCH = {"protected": False, "protection": {"enabled": False, "required_status_checks": {"contexts": [], "checks": []}}}
FULL_RULES = [{"type": "pull_request"}, {"type": "required_status_checks"}, {"type": "deletion"}]
CODEOWNERS_DEFAULT = "/.github/ @cigdemavci\n/scripts/ @cigdemavci\n"
CODEOWNERS_CUSTOM = "/.github/ @cigdemavci @student-advisor\n"


def codes(findings, level=None):
    return {f["code"] for f in findings if level is None or f["level"] == level}


class TestSetupCheck(unittest.TestCase):
    def test_fully_configured_repo_has_no_errors(self):
        findings = evaluate(PROTECTED_BRANCH, FULL_RULES, CODEOWNERS_CUSTOM, "student-org")
        self.assertFalse(has_errors(findings))

    def test_unprotected_branch_is_error(self):
        findings = evaluate(UNPROTECTED_BRANCH, [], CODEOWNERS_CUSTOM, "student-org")
        self.assertIn("BRANCH_UNPROTECTED", codes(findings, "error"))
        self.assertTrue(has_errors(findings))

    def test_missing_status_check_rule_is_error(self):
        rules = [{"type": "pull_request"}]
        findings = evaluate(PROTECTED_BRANCH, rules, CODEOWNERS_CUSTOM, "student-org")
        self.assertIn("NO_REQUIRED_STATUS_CHECKS", codes(findings, "error"))

    def test_classic_protection_status_checks_are_accepted(self):
        branch = {"protected": True, "protection": {"enabled": True, "required_status_checks": {
            "contexts": ["Deterministik CI, Risk Sınıflandırma ve Test Kilidi"], "checks": []}}}
        findings = evaluate(branch, [], CODEOWNERS_CUSTOM, "student-org")
        self.assertNotIn("NO_REQUIRED_STATUS_CHECKS", codes(findings))
        # Classic PR-review settings are not readable without admin rights: warn, do not fail.
        self.assertIn("PR_REVIEW_UNVERIFIED", codes(findings, "warning"))
        self.assertFalse(has_errors(findings))

    def test_missing_codeowners_is_error(self):
        findings = evaluate(PROTECTED_BRANCH, FULL_RULES, None, "student-org")
        self.assertIn("CODEOWNERS_MISSING", codes(findings, "error"))

    def test_template_default_codeowners_in_foreign_repo_is_warning(self):
        findings = evaluate(PROTECTED_BRANCH, FULL_RULES, CODEOWNERS_DEFAULT, "student-org")
        self.assertIn("CODEOWNERS_TEMPLATE_DEFAULT", codes(findings, "warning"))
        self.assertFalse(has_errors(findings))

    def test_single_codeowner_is_warning(self):
        findings = evaluate(PROTECTED_BRANCH, FULL_RULES, CODEOWNERS_DEFAULT, "cigdemavci")
        self.assertIn("CODEOWNERS_SINGLE_OWNER", codes(findings, "warning"))
        self.assertNotIn("CODEOWNERS_TEMPLATE_DEFAULT", codes(findings))

    def test_unreadable_branch_is_warning_not_crash(self):
        findings = evaluate(None, None, CODEOWNERS_CUSTOM, "student-org")
        self.assertIn("BRANCH_UNREADABLE", codes(findings, "warning"))

    def test_markdown_lists_every_finding(self):
        findings = evaluate(UNPROTECTED_BRANCH, [], None, "student-org")
        md = render_markdown(findings, "student-org/proj", "main")
        for f in findings:
            self.assertIn(f["code"], md)


if __name__ == "__main__":
    unittest.main()
