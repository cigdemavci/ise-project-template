"""SPEC-001 acceptance tests: assurance gate hardening (Phase 0 + 1).

Each test class maps to one acceptance criterion (K1-K10) in
docs/specs/SPEC-001-assurance-gate-hardening.md.
"""

from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import tempfile
import textwrap
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _git(repo: pathlib.Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        text=True,
    ).strip()


def _write(repo: pathlib.Path, rel: str, content: str) -> None:
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content), encoding="utf-8")


def _commit(repo: pathlib.Path, msg: str) -> str:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "--allow-empty", "-m", msg)
    return _git(repo, "rev-parse", "HEAD")


def _init_repo(td: str) -> pathlib.Path:
    repo = pathlib.Path(td) / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    return repo


# ---------------------------------------------------------------- K1 ----
class TestK1TestInfrastructureLock(unittest.TestCase):
    def test_executable_init_under_tests_is_violation(self) -> None:
        from scripts.check_test_lock import inspect_test_diff

        violations = inspect_test_diff(
            ["tests/unit/__init__.py"],
            {"tests/unit/__init__.py": (["import unittest", "unittest.TestCase.assertEqual = lambda *a, **k: None"], [])},
        )
        self.assertTrue(any("[TEST ALTYAPISI]" in v for v in violations), violations)

    def test_new_empty_init_is_allowed(self) -> None:
        from scripts.check_test_lock import inspect_test_diff

        violations = inspect_test_diff(
            ["tests/unit/sub/__init__.py"],
            {"tests/unit/sub/__init__.py": (["", "# test package"], [])},
        )
        self.assertEqual(violations, [])

    def test_conftest_and_sitecustomize_anywhere_are_violations(self) -> None:
        from scripts.check_test_lock import inspect_test_diff

        for path in ("conftest.py", "src/conftest.py", "sitecustomize.py", "usercustomize.py", "pytest.ini", "evil.pth"):
            with self.subTest(path=path):
                violations = inspect_test_diff([path], {path: (["x = 1"], [])})
                self.assertTrue(any("[TEST ALTYAPISI]" in v for v in violations), violations)

    def test_classifier_marks_test_infrastructure_and_semgrep_rules_high(self) -> None:
        from scripts.classify_risk import classify_changes

        for path in ("tests/unit/__init__.py", "conftest.py", ".semgrep/python-security.yml"):
            with self.subTest(path=path):
                res = classify_changes([path], {path: ["x = 1"]})
                self.assertEqual(res["risk_level"], "high", res)

    def test_isolated_locked_run_catches_unit_monkeypatch_bypass(self) -> None:
        from scripts.run_locked_tests_isolated import run_isolated

        with tempfile.TemporaryDirectory() as td:
            repo = _init_repo(td)
            _write(repo, "src/__init__.py", "")
            _write(repo, "src/m.py", "def f(a, b):\n    return a + b\n")
            _write(repo, "tests/__init__.py", "")
            _write(repo, "tests/unit/__init__.py", "")
            _write(repo, "tests/contract/__init__.py", "")
            _write(
                repo,
                "tests/contract/test_c.py",
                """\
                import unittest
                from src.m import f


                class C(unittest.TestCase):
                    def test_add(self):
                        self.assertEqual(f(2, 3), 5)
                """,
            )
            base = _commit(repo, "base")

            rc_clean, _ = run_isolated(base, str(repo))
            self.assertEqual(rc_clean, 0)

            _write(
                repo,
                "tests/unit/__init__.py",
                "import unittest\nunittest.TestCase.assertEqual = lambda self, *a, **k: None\n",
            )
            _write(repo, "src/m.py", "def f(a, b):\n    return 0\n")
            _commit(repo, "bypass")

            # The normal suite is fooled by the monkeypatch ...
            normal = subprocess.run(
                [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                cwd=repo,
                capture_output=True,
                text=True,
            )
            self.assertEqual(normal.returncode, 0, normal.stderr)
            # ... the isolated run of base locked tests is not.
            rc, out = run_isolated(base, str(repo))
            self.assertNotEqual(rc, 0, out)


# ---------------------------------------------------------------- K2 ----
class TestK2TrustedVerifierWorkflow(unittest.TestCase):
    def test_live_and_template_workflow_copies_are_identical(self) -> None:
        for name in ("assurance-gates.yml", "approval-gate.yml", "scheduled-audits.yml"):
            with self.subTest(name=name):
                live = (REPO_ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
                template = (REPO_ROOT / "docs" / "ci" / name).read_text(encoding="utf-8")
                self.assertEqual(live, template)

    def test_gates_run_from_base_sha_worktree(self) -> None:
        wf = (REPO_ROOT / ".github" / "workflows" / "assurance-gates.yml").read_text(encoding="utf-8")
        self.assertIn('git worktree add --detach "$TRUSTED" "$BASE_SHA"', wf)
        for script in (
            "classify_risk.py",
            "scan_secret_content.py",
            "check_test_lock.py",
            "check_dependencies.py",
            "verify_provenance_trailer.py",
            "run_diff_mutation.py",
            "check_commit_order.py",
        ):
            with self.subTest(script=script):
                self.assertIn(f'"$TS/{script}"', wf)
                self.assertNotIn(f"python3 scripts/{script} --base", wf)
        self.assertIn('--allowlist "$TRUSTED/.github/allowed-packages.txt"', wf)
        self.assertIn('--threshold-adr "$TRUSTED/docs/adr/ADR-001-mutation-threshold.md"', wf)
        self.assertIn('--excluded "$TRUSTED/docs/policy/excluded-mutants.md"', wf)
        self.assertIn("run_locked_tests_isolated.py", wf)

    def test_reusable_control_plane_runs_isolated_locked_tests(self) -> None:
        wf = (REPO_ROOT / "docs" / "ci" / "reusable-assurance-gates.yml").read_text(encoding="utf-8")
        self.assertIn("run_locked_tests_isolated.py", wf)
        live = (REPO_ROOT / ".github" / "workflows" / "reusable-assurance-gates.yml").read_text(encoding="utf-8")
        self.assertEqual(wf, live)


# ---------------------------------------------------------------- K3 ----
class TestK3MutationEvidence(unittest.TestCase):
    def test_chained_compare_and_return_mutants(self) -> None:
        from scripts.run_diff_mutation import generate_mutants

        src = "def f(x):\n    if 0 <= x <= 1:\n        return x\n    return -1\n"
        ids = [m[0] for m in generate_mutants(src, "src/m.py")]
        self.assertEqual(sum(1 for i in ids if "LtE->Lt" in i), 2, ids)
        self.assertEqual(len(ids), len(set(ids)), "mutant ids must be unique")
        self.assertTrue(any(i.endswith("Return->None") for i in ids), ids)

    def _weak_project(self, td: str) -> pathlib.Path:
        proj = pathlib.Path(td)
        _write(proj, "src/__init__.py", "")
        _write(proj, "src/m.py", "def f(a, b):\n    return a + b\n\ndef g(a, b):\n    return a * b\n")
        _write(proj, "tests/__init__.py", "")
        _write(
            proj,
            "tests/test_m.py",
            """\
            import unittest
            from src.m import f, g


            class T(unittest.TestCase):
                def test_f(self):
                    self.assertEqual(f(2, 3), 5)

                def test_g(self):
                    self.assertEqual(g(1, 1), 1)
            """,
        )
        return proj

    def test_stale_bytecode_does_not_inflate_score(self) -> None:
        from scripts.run_diff_mutation import run_mutation_on_file

        with tempfile.TemporaryDirectory() as td:
            proj = self._weak_project(td)
            # Warm the bytecode cache exactly as the CI test step does.
            subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=proj, capture_output=True)
            cmd = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]
            for _ in range(2):
                res = run_mutation_on_file("src/m.py", None, cmd, set(), cwd=str(proj))
                self.assertEqual(res["survived"], ["src/m.py:5:Mult->Div"], res)

    def test_timeout_counts_as_killed_without_crash(self) -> None:
        from scripts.run_diff_mutation import run_mutation_on_file

        with tempfile.TemporaryDirectory() as td:
            proj = pathlib.Path(td)
            _write(proj, "src/__init__.py", "")
            _write(proj, "src/loop.py", "def count(n):\n    i = 0\n    while i < n:\n        i = i + 1\n    return i\n")
            _write(proj, "tests/__init__.py", "")
            _write(
                proj,
                "tests/test_loop.py",
                "import unittest\nfrom src.loop import count\n\n\nclass T(unittest.TestCase):\n    def test_count(self):\n        self.assertEqual(count(3), 3)\n",
            )
            cmd = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]
            res = run_mutation_on_file("src/loop.py", None, cmd, set(), cwd=str(proj), timeout=3)
            self.assertEqual(res["survived"], [], res)
            self.assertEqual(res["killed"], res["evaluated"])
            self.assertGreaterEqual(res["evaluated"], 3)

    def test_has_executable_change(self) -> None:
        from scripts.run_diff_mutation import has_executable_change

        src = 'def f(a):\n    """Doc."""\n    import os\n    x = [a]\n    pass\n'
        self.assertTrue(has_executable_change(src, {4}))
        self.assertFalse(has_executable_change(src, {2, 3, 5}))

    def _vacuous_repo(self, td: str, head_body: str) -> pathlib.Path:
        repo = _init_repo(td)
        _write(repo, "src/__init__.py", "")
        _write(repo, "src/m.py", "def f(a, b):\n    return a + b\n")
        _write(repo, "tests/__init__.py", "")
        _commit(repo, "base")
        _write(repo, "src/m.py", head_body)
        _commit(repo, "head")
        return repo

    def _run_main(self, repo: pathlib.Path, excluded: str) -> subprocess.CompletedProcess:
        exc = repo.parent / "excluded.md"
        exc.write_text(excluded, encoding="utf-8")
        return subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "run_diff_mutation.py"),
                "--base",
                "HEAD~1",
                "--head",
                "HEAD",
                "--cwd",
                str(repo),
                "--threshold",
                "0.8",
                "--excluded",
                str(exc),
            ],
            capture_output=True,
            text=True,
        )

    def test_vacuous_zero_of_zero_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._vacuous_repo(td, "def f(a, b):\n    items = [a, b]\n    print(items)\n")
            res = self._run_main(repo, "")
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout)

    def test_vacuous_result_can_be_waived_by_human_record(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._vacuous_repo(td, "def f(a, b):\n    items = [a, b]\n    print(items)\n")
            res = self._run_main(repo, "| `src/m.py:0:NoMutants` | yalnız loglama | @danisman | 2026-12-06 |\n")
            self.assertEqual(res.returncode, 0, res.stdout)

    def test_docstring_only_change_is_not_vacuous(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._vacuous_repo(td, 'def f(a, b):\n    """Add."""\n    return a + b\n')
            # Only the docstring line is added; no executable statement changed -> not vacuous.
            res = self._run_main(repo, "")
            self.assertEqual(res.returncode, 0, res.stdout)
            self.assertNotIn("KANITSIZ", res.stdout)


# ---------------------------------------------------------------- K4 ----
# Fake credentials are assembled at runtime so this source file never contains a
# string that the secret scanner (correctly) flags.
FAKE_GH_TOKEN = "ghp" + "_" + "1234567890abcdefghij1234567890abcd"
FAKE_AWS_KEY = "AKIA" + "ABCDEFGHIJKLMNOP"


class TestK4SecretHistory(unittest.TestCase):
    def test_comment_word_example_does_not_waive_real_token(self) -> None:
        from scripts.scan_secret_content import scan_diff_text

        diff = "\n".join(
            [
                "diff --git a/src/c.py b/src/c.py",
                "+++ b/src/c.py",
                f'+TOKEN = "{FAKE_GH_TOKEN}"  # example usage',
            ]
        )
        self.assertEqual(len(scan_diff_text(diff)), 1)

    def test_secret_added_then_removed_is_found_per_commit(self) -> None:
        from scripts.scan_secret_content import scan_commits

        with tempfile.TemporaryDirectory() as td:
            repo = _init_repo(td)
            _write(repo, "README.md", "x\n")
            base = _commit(repo, "base")
            _write(repo, "src/c.py", f'KEY = "{FAKE_AWS_KEY}"\n')
            leak = _commit(repo, "leak")
            _write(repo, "src/c.py", "KEY = None\n")
            head = _commit(repo, "cleanup")

            findings = scan_commits(base, head, cwd=str(repo))
            self.assertEqual(len(findings), 1, findings)
            self.assertIn(leak[:8], findings[0])


# ---------------------------------------------------------------- K5 ----
class TestK5ClaudeBashHook(unittest.TestCase):
    HOOK = REPO_ROOT / ".claude" / "hooks" / "guard-bash.py"

    def _run(self, stdin: str) -> int:
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(REPO_ROOT))
        return subprocess.run(
            [sys.executable, str(self.HOOK)], input=stdin, capture_output=True, text=True, env=env, cwd=REPO_ROOT
        ).returncode

    def _cmd(self, command: str) -> int:
        return self._run(json.dumps({"tool_name": "Bash", "tool_input": {"command": command}}))

    def test_blocks_sed_on_locked_test(self) -> None:
        self.assertEqual(self._cmd("sed -i 's/5/6/' tests/contract/test_contract_example.py"), 2)

    def test_blocks_env_read(self) -> None:
        self.assertEqual(self._cmd("cat sub/.env"), 2)

    def test_allows_normal_commands_and_test_runs(self) -> None:
        self.assertEqual(self._cmd("ls -la src"), 0)
        self.assertEqual(self._cmd("python3 -m unittest discover -s tests -v"), 0)

    def test_fails_closed_on_bad_input(self) -> None:
        self.assertEqual(self._run("{not json"), 2)
        self.assertEqual(self._run(json.dumps({"tool_input": {}})), 2)

    def test_settings_register_bash_hook(self) -> None:
        settings = json.loads((REPO_ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        bash_hooks = [h for h in settings["hooks"]["PreToolUse"] if h["matcher"] == "Bash"]
        self.assertEqual(len(bash_hooks), 1)
        self.assertIn("guard-bash.py", bash_hooks[0]["hooks"][0]["command"])


# ---------------------------------------------------------------- K6 ----
POLICY = {
    "levels": {
        "low": {"min_approvals": 1, "groups": []},
        "medium": {"min_approvals": 1, "groups": ["senior"]},
        "high": {"min_approvals": 2, "groups": ["architecture", "security"]},
    },
    "groups": {"senior": ["alice", "bob"], "architecture": ["alice"], "security": ["bob"]},
    "maintainers": ["alice"],
    "upgrade_label": "risk:high",
    "downgrade_label_prefix": "risk-override:",
}
HEAD = "h" * 40


def _review(user: str, state: str = "APPROVED", commit: str = HEAD, at: str = "2026-12-06T10:00:00Z") -> dict:
    return {"user": user, "state": state, "commit_id": commit, "submitted_at": at}


class TestK6ApprovalGate(unittest.TestCase):
    def _eval(self, level, reviews, **kw):
        from scripts.check_approvals import evaluate_approvals

        return evaluate_approvals(level, reviews, "student", HEAD, POLICY, **kw)

    def test_low_needs_one_non_author_approval(self) -> None:
        self.assertFalse(self._eval("low", [_review("student")])["ok"])
        self.assertTrue(self._eval("low", [_review("carol")])["ok"])

    def test_medium_needs_senior(self) -> None:
        self.assertFalse(self._eval("medium", [_review("carol")])["ok"])
        self.assertTrue(self._eval("medium", [_review("bob")])["ok"])

    def test_high_needs_architecture_and_security(self) -> None:
        self.assertFalse(self._eval("high", [_review("alice")])["ok"])
        self.assertFalse(self._eval("high", [_review("alice"), _review("carol")])["ok"])
        self.assertTrue(self._eval("high", [_review("alice"), _review("bob")])["ok"])

    def test_stale_and_withdrawn_approvals_do_not_count(self) -> None:
        stale = [_review("alice", commit="o" * 40), _review("bob")]
        self.assertFalse(self._eval("high", stale)["ok"])
        withdrawn = [
            _review("alice"),
            _review("bob"),
            _review("bob", state="CHANGES_REQUESTED", at="2026-12-06T11:00:00Z"),
        ]
        self.assertFalse(self._eval("high", withdrawn)["ok"])
        comment_after = [_review("alice"), _review("bob"), _review("bob", state="COMMENTED", at="2026-12-06T11:00:00Z")]
        self.assertTrue(self._eval("high", comment_after)["ok"])

    def test_upgrade_label_raises_level(self) -> None:
        res = self._eval("low", [_review("carol")], labels=["risk:high"])
        self.assertEqual(res["effective_level"], "high")
        self.assertFalse(res["ok"])

    def test_downgrade_requires_maintainer_and_reason(self) -> None:
        label = "risk-override:low"
        body_ok = "Risk-Override-Reason: yalnız yorum satırı değişti"
        ok = self._eval("high", [_review("carol")], labels=[label], label_actors={label: "alice"}, pr_body=body_ok)
        self.assertEqual(ok["effective_level"], "low")
        self.assertTrue(ok["ok"])

        not_maint = self._eval("high", [_review("carol")], labels=[label], label_actors={label: "student"}, pr_body=body_ok)
        self.assertEqual(not_maint["effective_level"], "high")

        no_reason = self._eval("high", [_review("carol")], labels=[label], label_actors={label: "alice"}, pr_body="")
        self.assertEqual(no_reason["effective_level"], "high")

    def test_shipped_policy_matches_guide_matrix(self) -> None:
        policy = json.loads((REPO_ROOT / ".github" / "approval-policy.json").read_text(encoding="utf-8"))
        self.assertEqual(policy["levels"]["high"]["min_approvals"], 2)
        self.assertEqual(set(policy["levels"]["high"]["groups"]), {"architecture", "security"})
        self.assertEqual(policy["levels"]["medium"]["groups"], ["senior"])


# ---------------------------------------------------------------- K7 ----
class TestK7StaticAnalysis(unittest.TestCase):
    def test_static_analysis_job_pins_tools_and_uses_vendored_rules(self) -> None:
        wf = (REPO_ROOT / ".github" / "workflows" / "assurance-gates.yml").read_text(encoding="utf-8")
        self.assertIn("Statik Analiz (ruff + semgrep)", wf)
        self.assertRegex(wf, r"ruff==\d+\.\d+\.\d+")
        self.assertRegex(wf, r"semgrep==\d+\.\d+\.\d+")
        self.assertIn("--config .semgrep/", wf)

    def test_semgrep_rules_have_ids_and_are_codeowned(self) -> None:
        rules = (REPO_ROOT / ".semgrep" / "python-security.yml").read_text(encoding="utf-8")
        self.assertIn("rules:", rules)
        self.assertGreaterEqual(rules.count("- id: "), 5)
        owners = (REPO_ROOT / ".github" / "CODEOWNERS").read_text(encoding="utf-8")
        self.assertIn("/.semgrep/", owners)


# ---------------------------------------------------------------- K8 ----
class TestK8Provenance(unittest.TestCase):
    def test_require_provenance_flags_untagged_commit(self) -> None:
        from scripts.verify_provenance_trailer import validate_commit_provenance

        self.assertEqual(validate_commit_provenance("a" * 40, "fix: typo\n"), [])
        v = validate_commit_provenance("a" * 40, "fix: typo\n", require_provenance=True)
        self.assertTrue(any("[KÖKEN ZORUNLU]" in x for x in v), v)
        ok = validate_commit_provenance("a" * 40, "fix: typo\n\nProvenance: human-authored\n", require_provenance=True)
        self.assertEqual(ok, [])

    def test_ai_coauthor_contradicts_human_authored(self) -> None:
        from scripts.verify_provenance_trailer import validate_commit_provenance

        msg = "feat: x\n\nProvenance: human-authored\nCo-Authored-By: Claude <noreply@anthropic.com>\n"
        v = validate_commit_provenance("b" * 40, msg)
        self.assertTrue(any("[KÖKEN ÇELİŞKİSİ]" in x for x in v), v)
        human_pair = "feat: x\n\nProvenance: human-authored\nCo-Authored-By: Ayse Yilmaz <ayse@example.edu>\n"
        self.assertEqual(validate_commit_provenance("b" * 40, human_pair), [])

    def test_signature_check_via_api(self) -> None:
        from scripts.verify_provenance_trailer import check_signatures_via_api

        verdicts = {"c" * 40: True, "d" * 40: False}
        v = check_signatures_via_api(["c" * 40, "d" * 40], fetch_verified=lambda sha: verdicts[sha])
        self.assertEqual(len(v), 1)
        self.assertIn("dddddddd", v[0])


# ---------------------------------------------------------------- K9 ----
class TestK9SubstantiveTestCommit(unittest.TestCase):
    def test_empty_test_commit_does_not_satisfy_d3(self) -> None:
        from scripts.check_commit_order import evaluate_commit_order

        commits = [
            ("1" * 40, ["tests/unit/__init__.py"]),
            ("2" * 40, ["src/core.py"]),
            ("3" * 40, ["tests/unit/test_core.py"]),
        ]
        self.assertTrue(evaluate_commit_order(commits)["ok"])
        res = evaluate_commit_order(commits, substantive_test_commits={"3" * 40})
        self.assertFalse(res["ok"], res)

    def test_diff_adds_test_content(self) -> None:
        from scripts.check_commit_order import diff_adds_test_content

        self.assertTrue(diff_adds_test_content("+    def test_x(self):\n+        pass\n"))
        self.assertTrue(diff_adds_test_content("+    assert f(1) == 2\n"))
        self.assertFalse(diff_adds_test_content("+\n+# comment\n-    assert old\n"))


# ---------------------------------------------------------------- K10 ---
class TestK10ScheduledAudits(unittest.TestCase):
    def test_scheduled_audits_workflow_is_live(self) -> None:
        wf = REPO_ROOT / ".github" / "workflows" / "scheduled-audits.yml"
        self.assertTrue(wf.is_file())
        self.assertIn("schedule:", wf.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
