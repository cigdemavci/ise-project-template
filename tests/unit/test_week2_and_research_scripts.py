"""Unit and end-to-end git tests for Week 2-3 CI gates, pass^k eval harness,
Appendix H empirical analyzer, and Section 6 SDLC metrics collector.
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

from scripts.analyze_appendix_h import analyze_trials, cohens_h, plan_sample_size, wilson_ci
from scripts.check_commit_order import evaluate_commit_order, get_commit_file_history
from scripts.check_cumulative_drift import compute_cumulative_drift, parse_git_numstat_log
from scripts.check_dependencies import evaluate_dependencies, parse_added_packages_from_diff
from scripts.collect_sdlc_metrics import compute_metrics, parse_git_metrics_log
from scripts.run_pass_k_eval import check_baseline_regression, evaluate_suite
from scripts.verify_provenance_trailer import detect_model_family, validate_commit_provenance


class TestCommitOrderD3(unittest.TestCase):
    def test_tests_before_src_passes(self) -> None:
        commits = [
            ("aaaa1111", ["tests/contract/test_pay.py"]),
            ("bbbb2222", ["src/payments/pay.py"]),
        ]
        res = evaluate_commit_order(commits)
        self.assertTrue(res["ok"])

    def test_src_before_tests_fails(self) -> None:
        commits = [
            ("aaaa1111", ["src/payments/pay.py"]),
            ("bbbb2222", ["tests/contract/test_pay.py"]),
        ]
        res = evaluate_commit_order(commits)
        self.assertFalse(res["ok"])
        self.assertTrue(any("ÖNCE" in v for v in res["violations"]))

    def test_combined_first_commit_fails_d3(self) -> None:
        commits = [("aaaa1111", ["src/payments/pay.py", "tests/contract/test_pay.py"])]
        res = evaluate_commit_order(commits)
        self.assertFalse(res["ok"])

    def test_end_to_end_git_repo_commit_order(self) -> None:
        tmp = tempfile.mkdtemp(prefix="ise-d3-test-")
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        subprocess.run(["git", "init", "-b", "main"], cwd=tmp, check=True, capture_output=True)
        with open(os.path.join(tmp, "README.md"), "w", encoding="utf-8") as f:
            f.write("# init\n")
        subprocess.run(["git", "add", "."], cwd=tmp, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.name=T", "-c", "user.email=t@local", "commit", "-m", "init"],
            cwd=tmp,
            check=True,
            capture_output=True,
        )
        subprocess.run(["git", "checkout", "-b", "feat"], cwd=tmp, check=True, capture_output=True)
        os.makedirs(os.path.join(tmp, "tests", "negative"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "src", "auth"), exist_ok=True)
        with open(os.path.join(tmp, "tests", "negative", "test_auth.py"), "w", encoding="utf-8") as f:
            f.write("assert True\n")
        subprocess.run(["git", "add", "."], cwd=tmp, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.name=T", "-c", "user.email=t@local", "commit", "-m", "add spec tests first"],
            cwd=tmp,
            check=True,
            capture_output=True,
        )
        with open(os.path.join(tmp, "src", "auth", "login.py"), "w", encoding="utf-8") as f:
            f.write("def login(): return True\n")
        subprocess.run(["git", "add", "."], cwd=tmp, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.name=T", "-c", "user.email=t@local", "commit", "-m", "implement login"],
            cwd=tmp,
            check=True,
            capture_output=True,
        )
        history = get_commit_file_history("main", "HEAD", cwd=tmp)
        self.assertTrue(evaluate_commit_order(history)["ok"])

    def test_backdated_test_commit_cannot_bypass_d3_topo_order(self) -> None:
        tmp = tempfile.mkdtemp(prefix="ise-d3-backdate-")
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        subprocess.run(["git", "init", "-b", "main"], cwd=tmp, check=True, capture_output=True)
        with open(os.path.join(tmp, "README.md"), "w", encoding="utf-8") as f:
            f.write("# init\n")
        subprocess.run(["git", "add", "."], cwd=tmp, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.name=T", "-c", "user.email=t@local", "commit", "-m", "init"],
            cwd=tmp,
            check=True,
            capture_output=True,
        )
        subprocess.run(["git", "checkout", "-b", "forged-date"], cwd=tmp, check=True, capture_output=True)
        os.makedirs(os.path.join(tmp, "src", "auth"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "tests", "negative"), exist_ok=True)

        # Commit 1 (parent): src/ code committed with newer date
        with open(os.path.join(tmp, "src", "auth", "login.py"), "w", encoding="utf-8") as f:
            f.write("def login(): return True\n")
        subprocess.run(["git", "add", "."], cwd=tmp, check=True, capture_output=True)
        env_new = os.environ.copy()
        env_new["GIT_AUTHOR_DATE"] = "2026-12-06T12:00:00Z"
        env_new["GIT_COMMITTER_DATE"] = "2026-12-06T12:00:00Z"
        subprocess.run(
            ["git", "-c", "user.name=T", "-c", "user.email=t@local", "commit", "-m", "src first"],
            cwd=tmp,
            check=True,
            capture_output=True,
            env=env_new,
        )

        # Commit 2 (child): tests/ committed AFTER src/ but backdated earlier!
        with open(os.path.join(tmp, "tests", "negative", "test_auth.py"), "w", encoding="utf-8") as f:
            f.write("assert True\n")
        subprocess.run(["git", "add", "."], cwd=tmp, check=True, capture_output=True)
        env_old = os.environ.copy()
        env_old["GIT_AUTHOR_DATE"] = "2026-12-05T08:00:00Z"
        env_old["GIT_COMMITTER_DATE"] = "2026-12-05T08:00:00Z"
        subprocess.run(
            ["git", "-c", "user.name=T", "-c", "user.email=t@local", "commit", "-m", "backdated tests"],
            cwd=tmp,
            check=True,
            capture_output=True,
            env=env_old,
        )

        history = get_commit_file_history("main", "HEAD", cwd=tmp)
        res = evaluate_commit_order(history)
        self.assertFalse(res["ok"])
        self.assertTrue(any("ÖNCE" in v for v in res["violations"]))


class TestDependencyGate(unittest.TestCase):
    def test_detects_hallucinated_slopsquat_package_in_requirements(self) -> None:
        diff = "\n".join(
            [
                "diff --git a/requirements.txt b/requirements.txt",
                "--- a/requirements.txt",
                "+++ b/requirements.txt",
                "+pytest==8.3.0",
                "+auth-token-validator-v2>=1.0.0",
            ]
        )
        added = parse_added_packages_from_diff(diff)
        self.assertEqual(added["requirements.txt"], ["auth-token-validator-v2", "pytest"])

        violations = evaluate_dependencies(
            added,
            allowlist={"pytest"},
            check_pypi=True,
            pypi_checker=lambda pkg: (pkg == "pytest", "ok" if pkg == "pytest" else "404 slopsquat"),
        )
        self.assertEqual(len(violations), 2)
        self.assertTrue(any("auth-token-validator-v2" in v for v in violations))

    def test_parses_pyproject_toml_dependencies(self) -> None:
        diff = "\n".join(
            [
                "diff --git a/pyproject.toml b/pyproject.toml",
                "--- a/pyproject.toml",
                "+++ b/pyproject.toml",
                " dependencies = [",
                '+  "numpy>=1.26",',
                '+  "fake_pkg_xyz>=0.1",',
            ]
        )
        added = parse_added_packages_from_diff(diff)
        self.assertIn("numpy", added["pyproject.toml"])
        self.assertIn("fake-pkg-xyz", added["pyproject.toml"])
        violations = evaluate_dependencies(added, allowlist={"numpy"})
        self.assertEqual(len(violations), 1)


class TestCumulativeDrift(unittest.TestCase):
    def test_flags_module_exceeding_agent_drift_threshold(self) -> None:
        raw = "\n".join(
            [
                "===COMMIT_START===",
                "sha1",
                "feat: agent refactor",
                "",
                "Agent-Harness: google-antigravity@2.x",
                "===MSG_END===",
                "30\t10\tsrc/payments/charge.py",
                "===COMMIT_START===",
                "sha2",
                "chore: human docs",
                "===MSG_END===",
                "5\t5\tsrc/payments/charge.py",
                "25\t0\tdocs/guide.md",
            ]
        )
        entries = parse_git_numstat_log(raw)
        report = compute_cumulative_drift(entries, threshold=0.35, min_lines=20)
        flagged = [m["module"] for m in report["flagged_modules"]]
        self.assertEqual(flagged, ["src/payments"])


class TestProvenanceTrailerD4(unittest.TestCase):
    def test_valid_cross_family_trailer_passes(self) -> None:
        msg = "\n".join(
            [
                "feat: add payment guard",
                "",
                "Provenance: ai-generated",
                "Agent-Harness: google-antigravity@2.x",
                "Model-ID: google/gemini-4",
                "Context-Ref: AGENTS.md@abc1234",
                "Spec-Ref: SPEC-042",
                "Verification: human-negative-tests; critic=anthropic/claude-4.5",
            ]
        )
        self.assertEqual(detect_model_family("google/gemini-4"), "gemini")
        self.assertEqual(detect_model_family("anthropic/claude-4.5"), "claude")
        self.assertEqual(
            validate_commit_provenance("12345678", msg, sig_status="G", require_signed=True, require_cross_family=True),
            [],
        )

    def test_same_family_critic_fails_d4_and_unsigned_fails_when_required(self) -> None:
        msg = "\n".join(
            [
                "feat: add logic",
                "",
                "Provenance: ai-generated",
                "Agent-Harness: claude-code@2.x",
                "Model-ID: anthropic/claude-4.5-sonnet",
                "Context-Ref: AGENTS.md@abc1234",
                "Spec-Ref: SPEC-042",
                "Verification: critic=claude-opus",
            ]
        )
        violations = validate_commit_provenance("12345678", msg, sig_status="N", require_signed=True)
        self.assertTrue(any("D4 AYNI AİLE" in v for v in violations))
        self.assertTrue(any("İMZASIZ KÖKEN" in v for v in violations))


class TestPassKEvalHarness(unittest.TestCase):
    def test_pass_k_calculations_and_baseline_regression_gate(self) -> None:
        calls = {"T1": 0, "T2": 0}

        def fake_runner(cmd: str, _timeout: int, _cwd: str | None):
            calls[cmd] += 1
            if cmd == "T1":
                return True, "ok", 10.0
            # T2 succeeds 4/5 times (passes pass@5, fails pass^5!)
            ok = calls[cmd] != 3
            return ok, f"run-{calls[cmd]}", 12.0

        tasks = [{"id": "T1", "command": "T1"}, {"id": "T2", "command": "T2"}]
        report = evaluate_suite(tasks, k=5, runner=fake_runner)
        self.assertEqual(report["pass_at_1"], 0.9)
        self.assertEqual(report["pass_at_k"], 1.0)
        self.assertEqual(report["pass_pow_k"], 0.5)

        ok, msg = check_baseline_regression(report, {"pass_pow_k": 0.8})
        self.assertFalse(ok)
        self.assertIn("REGRESYON", msg)


class TestAppendixHAnalyzer(unittest.TestCase):
    def test_sample_size_and_3_arm_analysis(self) -> None:
        n = plan_sample_size(0.50, 0.70, alpha=0.05, power=0.80)
        self.assertGreaterEqual(n, 85)
        self.assertLessEqual(n, 105)

        lo, hi = wilson_ci(8, 10)
        self.assertLess(lo, 0.8)
        self.assertGreater(hi, 0.8)
        self.assertGreater(cohens_h(0.8, 0.5), 0.5)

        # Build clear 3-arm synthetic dataset where cross_family strongly outperforms both controls
        trials = []
        for i in range(40):
            trials.append({"arm": "no_critic", "has_seeded_defect": True, "detected": i < 14, "latency_sec": 10, "cost_usd": 0.0})
            trials.append({"arm": "same_family", "has_seeded_defect": True, "detected": i < 20, "latency_sec": 20, "cost_usd": 0.04})
            trials.append({"arm": "cross_family", "has_seeded_defect": True, "detected": i < 34, "latency_sec": 25, "cost_usd": 0.06})
        for i in range(20):
            trials.append({"arm": "no_critic", "has_seeded_defect": False, "detected": False, "latency_sec": 10, "cost_usd": 0.0})
            trials.append({"arm": "same_family", "has_seeded_defect": False, "detected": i < 1, "latency_sec": 20, "cost_usd": 0.04})
            trials.append({"arm": "cross_family", "has_seeded_defect": False, "detected": i < 1, "latency_sec": 25, "cost_usd": 0.06})

        res = analyze_trials(trials)
        self.assertEqual(res["recommendation"], "ADOPT_CROSS_FAMILY_CRITIC")
        self.assertLess(res["comparisons"]["cross_vs_same"]["p_value"], 0.01)


class TestSDLCMetricsCollector(unittest.TestCase):
    def test_leading_and_lagging_metrics_segmented_by_provenance(self) -> None:
        raw = "\n".join(
            [
                "===COMMIT_START===",
                "c1",
                "1700000000",
                "feat: initial module",
                "",
                "Provenance: ai-generated",
                "Spec-Ref: SPEC-001",
                "===MSG_END===",
                "40\t0\tsrc/core.py",
                "===COMMIT_START===",
                "c2",
                "1700086400",
                "revert: fix regression in core",
                "",
                "Provenance: human-authored",
                "===MSG_END===",
                "5\t10\tsrc/core.py",
            ]
        )
        commits = parse_git_metrics_log(raw)
        report = compute_metrics(commits)
        self.assertEqual(report["overall"]["commit_count"], 2)
        self.assertEqual(report["overall"]["revert_rate"], 0.5)
        self.assertEqual(report["overall"]["rework_rate_7d"], 0.5)
        self.assertEqual(report["by_provenance"]["ai-generated"]["missing_spec_rate"], 0.0)
        self.assertEqual(report["by_provenance"]["human-authored"]["missing_spec_rate"], 1.0)


class TestV34Gates(unittest.TestCase):
    def test_secret_content_scanner_catches_embedded_key_and_ignores_placeholder(self) -> None:
        from scripts.scan_secret_content import scan_diff_text

        diff = "\n".join(
            [
                "diff --git a/src/config.py b/src/config.py",
                "+++ b/src/config.py",
                '+TOKEN = "ghp_1234567890abcdefghij1234567890abcd"',
                '+DUMMY_TOKEN = "ghp_DUMMY_EXAMPLE_PLACEHOLDER_1234567890"',
            ]
        )
        findings = scan_diff_text(diff)
        self.assertEqual(len(findings), 1)
        self.assertIn("GitHub Token", findings[0])

    def test_diff_mutation_kills_mutants_on_example_module(self) -> None:
        from scripts.run_diff_mutation import generate_mutants, load_excluded_mutants

        src = "def check(x):\n    if x < 0 or x > 1:\n        raise ValueError()\n    return x ** 2\n"
        mutants = generate_mutants(src, "src/example_module.py")
        ids = [m[0] for m in mutants]
        self.assertTrue(any("Pow->Mult" in i for i in ids))
        self.assertTrue(any("Or->And" in i for i in ids))
        self.assertTrue(any("Lt->LtE" in i for i in ids))
        self.assertEqual(load_excluded_mutants("/nonexistent/excluded.md"), set())

    def test_pr_body_ai_checkbox_detector(self) -> None:
        from scripts.verify_provenance_trailer import pr_body_declares_ai

        self.assertTrue(pr_body_declares_ai("- **Köken:** [x] `ai-generated` · [ ] `human-authored`"))
        self.assertTrue(pr_body_declares_ai("- [X] ai-assisted"))
        self.assertFalse(pr_body_declares_ai("- [ ] `ai-generated` · [x] `human-authored`"))

    def test_antigravity_run_command_hook_blocks_sed_and_env_but_allows_unittest(self) -> None:
        repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        hook = os.path.join(repo_root, ".agents", "hooks", "guard_pre_tool.py")

        def run_cmd(cmd: str) -> dict:
            payload = {
                "workspacePaths": [repo_root],
                "toolCall": {"name": "run_command", "args": {"CommandLine": cmd}},
            }
            proc = subprocess.run(
                ["python3", hook],
                input=json.dumps(payload),
                text=True,
                capture_output=True,
                check=True,
            )
            return json.loads(proc.stdout)

        self.assertEqual(run_cmd("sed -i 's/1/2/' tests/contract/test_contract_example.py")["decision"], "deny")
        self.assertEqual(run_cmd("cat nested/.env")["decision"], "deny")
        self.assertEqual(run_cmd("python3 -m unittest discover -s tests -v")["decision"], "allow")
        self.assertEqual(run_cmd("python3 -m pytest tests/negative/")["decision"], "allow")
        self.assertEqual(
            run_cmd("python3 -m unittest tests/contract/test_contract_example.py && rm -rf tests/contract")["decision"],
            "deny",
        )
        self.assertEqual(
            run_cmd("python3 -m pytest tests/negative/ ; echo x > tests/negative/a.py")["decision"],
            "deny",
        )

    def test_all_governance_scripts_and_policies_escalate_to_high_risk(self) -> None:
        from scripts.classify_risk import classify_changes

        protected_paths = [
            "scripts/scan_secret_content.py",
            "scripts/check_dependencies.py",
            "docs/policy/excluded-mutants.md",
            "docs/ci/assurance-gates.yml",
            "docs/adr/ADR-001-mutation-threshold.md",
            ".codex/config.toml",
            ".githooks/prepare-commit-msg",
        ]
        for path in protected_paths:
            res = classify_changes([path], {path: []})
            self.assertEqual(res["risk_level"], "high", msg=f"{path} must escalate to high risk")

    def test_shipped_excluded_mutants_has_zero_active_exclusions(self) -> None:
        from scripts.run_diff_mutation import load_excluded_mutants

        repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        excl = load_excluded_mutants(os.path.join(repo_root, "docs", "policy", "excluded-mutants.md"))
        self.assertEqual(excl, set())

    def test_adr_001_mutation_threshold_loads_correctly(self) -> None:
        from scripts.run_diff_mutation import load_threshold_from_adr

        repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        threshold = load_threshold_from_adr(os.path.join(repo_root, "docs", "adr", "ADR-001-mutation-threshold.md"))
        self.assertEqual(threshold, 0.80)

    def test_antigravity_hook_uses_future_annotations_for_python39_compat(self) -> None:
        repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        with open(os.path.join(repo_root, ".agents", "hooks", "guard_pre_tool.py"), encoding="utf-8") as f:
            hook_src = f.read()
        self.assertIn("from __future__ import annotations", hook_src)


if __name__ == "__main__":
    unittest.main()
