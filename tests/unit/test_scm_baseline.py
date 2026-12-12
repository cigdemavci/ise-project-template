"""SPEC-002 acceptance tests: SCM baseline (S1-S5).

Written before the implementation; each class maps to one criterion in
docs/specs/SPEC-002-scm-baseline.md.
"""

from __future__ import annotations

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

GIT_ID = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]


def _git(repo: pathlib.Path, *args: str, env: dict | None = None) -> str:
    return subprocess.check_output(["git", *GIT_ID, *args], cwd=repo, text=True, env=env).strip()


def _write(repo: pathlib.Path, rel: str, text: str) -> None:
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _commit(repo: pathlib.Path, msg: str) -> None:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "--allow-empty", "-m", msg)


def _init(td: str) -> pathlib.Path:
    repo = pathlib.Path(td) / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    return repo


# ---------------------------------------------------------------- S1 ----
class TestS1SourceDirNotVacuous(unittest.TestCase):
    """SCM-05: an absent or empty source directory must not pass."""

    def _run(self, repo: pathlib.Path, *extra: str, env_dir: str | None = None) -> subprocess.CompletedProcess:
        exc = repo.parent / "excluded.md"
        exc.write_text("", encoding="utf-8")
        env = dict(os.environ)
        env.pop("MUTATION_SOURCE_DIR", None)
        if env_dir is not None:
            env["MUTATION_SOURCE_DIR"] = env_dir
        return subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "run_diff_mutation.py"),
                "--base", "HEAD~1", "--head", "HEAD",
                "--cwd", str(repo), "--threshold", "0.8", "--excluded", str(exc),
                *extra,
            ],
            capture_output=True, text=True, env=env,
        )

    def _lib_repo(self, td: str) -> pathlib.Path:
        """Code lives in lib/, not src/ (the ai-native-os situation)."""
        repo = _init(td)
        _write(repo, "lib/__init__.py", "")
        _write(repo, "lib/m.py", "def f(a, b):\n    return a\n")
        _write(repo, "tests/__init__.py", "")
        _write(
            repo,
            "tests/test_m.py",
            "import unittest\nfrom lib.m import f\n\n\nclass T(unittest.TestCase):\n"
            "    def test_f(self):\n        self.assertEqual(f(2, 3), 5)\n",
        )
        _commit(repo, "base")
        _write(repo, "lib/m.py", "def f(a, b):\n    return a + b\n")
        _commit(repo, "head")
        return repo

    def test_missing_default_source_dir_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._lib_repo(td)
            res = self._run(repo)
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout)
            self.assertNotIn("TEMİZ", res.stdout)

    def test_changed_python_outside_source_dir_is_listed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._lib_repo(td)
            # Populated src/ that the PR does not touch: rebuild history so src/ is in base.
            _git(repo, "reset", "-q", "--hard", "HEAD~1")
            _write(repo, "src/__init__.py", "")
            _write(repo, "src/other.py", "X = 1\n")
            _git(repo, "add", "-A")
            _git(repo, "commit", "-q", "--amend", "--no-edit")
            _write(repo, "lib/m.py", "def f(a, b):\n    return a + b\n")
            _commit(repo, "head")
            res = self._run(repo)
            # Changed in the W1 fix: this test first expected exit 0 (outside code only
            # listed). That was the vacuous pass itself; it must now fail and name the file.
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout)
            self.assertIn("lib/m.py", res.stdout)

    def test_source_dir_without_python_files_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._lib_repo(td)
            _write(repo, "src/README.md", "no code\n")
            _git(repo, "add", "-A")
            _git(repo, "commit", "-q", "--amend", "--no-edit")
            res = self._run(repo)
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout)

    def test_source_dir_flag_selects_real_code(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._lib_repo(td)
            res = self._run(repo, "--source-dir", "lib")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("mutant öldürüldü", res.stdout)
            self.assertNotIn("KANITSIZ", res.stdout)

    def test_source_dir_env_variable_is_honoured(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._lib_repo(td)
            res = self._run(repo, env_dir="lib")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("mutant öldürüldü", res.stdout)

    def test_source_dir_outside_repo_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._lib_repo(td)
            for bad in ("../lib", str(repo / "lib")):
                res = self._run(repo, "--source-dir", bad)
                self.assertNotEqual(res.returncode, 0, bad + res.stdout)
                self.assertIn("KANITSIZ", res.stdout)

    def test_populated_source_dir_without_changes_stays_clean(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = _init(td)
            _write(repo, "src/__init__.py", "")
            _write(repo, "src/m.py", "def f():\n    return 1\n")
            _write(repo, "README.md", "a\n")
            _commit(repo, "base")
            _write(repo, "README.md", "b\n")
            _commit(repo, "head")
            res = self._run(repo)
            self.assertEqual(res.returncode, 0, res.stdout)
            self.assertIn("TEMİZ", res.stdout)


# ---------------------------------------------------------------- S2 ----
BASE_LOG = textwrap.dedent(
    """\
    # Agent log

    Append-only.

    ## LOG-0001 — first

    - one

    ## LOG-0002 — second

    - two
    """
)


class TestS2AppendOnlyLogFunction(unittest.TestCase):
    """SCM-03: entries may only be appended; history is immutable."""

    def _check(self, base: str | None, head: str | None) -> list:
        from scripts.check_append_only_log import check_log

        return check_log(base, head)

    def test_appending_new_entry_passes(self) -> None:
        head = BASE_LOG + "\n## LOG-0003 — third\n\n- three\n"
        self.assertEqual(self._check(BASE_LOG, head), [])

    def test_unchanged_file_passes(self) -> None:
        self.assertEqual(self._check(BASE_LOG, BASE_LOG), [])

    def test_duplicate_id_fails(self) -> None:
        head = BASE_LOG + "\n## LOG-0002 — again\n\n- dup\n"
        self.assertTrue(self._check(BASE_LOG, head))

    def test_modified_old_entry_fails(self) -> None:
        head = BASE_LOG.replace("- one", "- one (edited)")
        self.assertTrue(self._check(BASE_LOG, head))

    def test_deleted_old_entry_fails(self) -> None:
        head = BASE_LOG.replace("## LOG-0001 — first\n\n- one\n\n", "")
        self.assertNotEqual(head, BASE_LOG)
        self.assertTrue(self._check(BASE_LOG, head))

    def test_reordered_entries_fail(self) -> None:
        intro, rest = BASE_LOG.split("## LOG-0001", 1)
        e1, e2 = ("## LOG-0001" + rest).split("## LOG-0002", 1)
        head = intro + "## LOG-0002" + e2.rstrip("\n") + "\n\n" + e1.rstrip("\n") + "\n"
        self.assertTrue(self._check(BASE_LOG, head))

    def test_insertion_between_old_entries_fails(self) -> None:
        head = BASE_LOG.replace("## LOG-0002", "## LOG-0005 — sneaked\n\n- x\n\n## LOG-0002")
        self.assertTrue(self._check(BASE_LOG, head))

    def test_changed_intro_fails(self) -> None:
        head = BASE_LOG.replace("Append-only.", "Editable.")
        self.assertTrue(self._check(BASE_LOG, head))

    def test_deleted_file_fails(self) -> None:
        self.assertTrue(self._check(BASE_LOG, None))

    def test_new_file_checks_uniqueness_only(self) -> None:
        self.assertEqual(self._check(None, BASE_LOG), [])
        self.assertTrue(self._check(None, BASE_LOG + "\n## LOG-0001 — dup\n"))

    def test_missing_trailing_newline_in_base_still_allows_append(self) -> None:
        base = BASE_LOG.rstrip("\n")
        head = base + "\n\n## LOG-0003 — third\n"
        self.assertEqual(self._check(base, head), [])


class TestS2AppendOnlyLogCli(unittest.TestCase):
    def _repo(self, td: str, head_text: str | None) -> pathlib.Path:
        repo = _init(td)
        _write(repo, "docs/log.md", BASE_LOG)
        _commit(repo, "base")
        if head_text is None:
            (repo / "docs" / "log.md").unlink()
        else:
            _write(repo, "docs/log.md", head_text)
        _commit(repo, "head")
        return repo

    def _run(self, repo: pathlib.Path) -> subprocess.CompletedProcess:
        script = REPO_ROOT / "scripts" / "check_append_only_log.py"
        self.assertTrue(script.is_file(), "scripts/check_append_only_log.py yok")
        return subprocess.run(
            [
                sys.executable,
                str(script),
                "--base", "HEAD~1", "--head", "HEAD", "--cwd", str(repo), "docs/log.md",
            ],
            capture_output=True, text=True,
        )

    def test_cli_append_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            res = self._run(self._repo(td, BASE_LOG + "\n## LOG-0003 — x\n"))
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_cli_edit_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            res = self._run(self._repo(td, BASE_LOG.replace("- two", "- 2")))
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("LOG-0002", res.stdout)

    def test_cli_deleted_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            res = self._run(self._repo(td, None))
            self.assertNotEqual(res.returncode, 0, res.stdout)

    def test_protected_log_list_exists(self) -> None:
        self.assertTrue((REPO_ROOT / "docs" / "policy" / "append-only-logs.txt").is_file())


# ---------------------------------------------------------------- S3 ----
class TestS3AgentWorktree(unittest.TestCase):
    """SCM-01 / SCM-07: per-worktree agent identity, global config untouched."""

    def _env(self, td: str) -> dict:
        env = dict(os.environ)
        home = pathlib.Path(td) / "home"
        home.mkdir(exist_ok=True)
        gcfg = home / ".gitconfig"
        gcfg.write_text("[user]\n\tname = Owner\n\temail = owner@example.invalid\n", encoding="utf-8")
        env["HOME"] = str(home)
        env["GIT_CONFIG_GLOBAL"] = str(gcfg)
        env["GIT_CONFIG_NOSYSTEM"] = "1"
        return env

    def _run(self, repo: pathlib.Path, env: dict, *args: str) -> subprocess.CompletedProcess:
        script = REPO_ROOT / "scripts" / "new_agent_worktree.py"
        # A missing script would make every refusal test pass vacuously.
        self.assertTrue(script.is_file(), "scripts/new_agent_worktree.py yok")
        return subprocess.run(
            [sys.executable, str(script), "--cwd", str(repo), *args],
            capture_output=True, text=True, env=env,
        )

    def _repo(self, td: str) -> pathlib.Path:
        repo = _init(td)
        _write(repo, "README.md", "x\n")
        _commit(repo, "base")
        return repo

    def test_identity_is_worktree_local(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            env = self._env(td)
            repo = self._repo(td)
            gcfg_before = pathlib.Path(env["GIT_CONFIG_GLOBAL"]).read_text(encoding="utf-8")
            wt = pathlib.Path(td) / "wt-claude"
            res = self._run(
                repo, env, "--agent", "claude", "--email", "agent@example.invalid",
                "--branch", "claude/task-1", "--path", str(wt),
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue(wt.is_dir())
            get = lambda where, *a: subprocess.run(  # noqa: E731
                ["git", "config", *a], cwd=where, capture_output=True, text=True, env=env
            )
            self.assertEqual(get(wt, "user.email").stdout.strip(), "agent@example.invalid")
            self.assertIn("claude", get(wt, "user.name").stdout)
            # Main checkout still resolves to the owner's identity.
            self.assertEqual(get(repo, "user.email").stdout.strip(), "owner@example.invalid")
            self.assertNotEqual(get(repo, "--local", "--get", "user.email").returncode, 0)
            # Global config is byte-for-byte unchanged.
            self.assertEqual(pathlib.Path(env["GIT_CONFIG_GLOBAL"]).read_text(encoding="utf-8"), gcfg_before)
            # SCM-02: signing is switched off explicitly, not merely left unset (D4 finding 2).
            self.assertEqual(get(wt, "--get", "commit.gpgsign").stdout.strip(), "false")
            self.assertEqual(get(wt, "--get", "user.signingkey").stdout.strip(), "")
            branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=wt, text=True, env=env)
            self.assertEqual(branch.strip(), "claude/task-1")

    def test_refuses_protected_branch(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            env = self._env(td)
            repo = self._repo(td)
            for br in ("main", "master"):
                wt = pathlib.Path(td) / f"wt-{br}"
                res = self._run(repo, env, "--agent", "a", "--email", "a@example.invalid", "--branch", br, "--path", str(wt))
                self.assertNotEqual(res.returncode, 0, br)
                self.assertFalse(wt.exists())

    def test_refuses_existing_branch_or_path(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            env = self._env(td)
            repo = self._repo(td)
            _git(repo, "branch", "taken")
            res = self._run(repo, env, "--agent", "a", "--email", "a@example.invalid", "--branch", "taken",
                            "--path", str(pathlib.Path(td) / "wt1"))
            self.assertNotEqual(res.returncode, 0)
            occupied = pathlib.Path(td) / "occupied"
            occupied.mkdir()
            res = self._run(repo, env, "--agent", "a", "--email", "a@example.invalid", "--branch", "free",
                            "--path", str(occupied))
            self.assertNotEqual(res.returncode, 0)

    def test_email_is_required(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            env = self._env(td)
            repo = self._repo(td)
            res = self._run(repo, env, "--agent", "a", "--branch", "b1", "--path", str(pathlib.Path(td) / "wt"))
            self.assertNotEqual(res.returncode, 0)


    def test_owner_global_signing_is_not_inherited(self) -> None:
        """D4 finding 2: owner's commit.gpgsign=true must not sign agent commits."""
        with tempfile.TemporaryDirectory() as td:
            env = self._env(td)
            gcfg = pathlib.Path(env["GIT_CONFIG_GLOBAL"])
            gcfg.write_text(
                gcfg.read_text(encoding="utf-8")
                + "\tsigningkey = /nonexistent/owner-key\n[commit]\n\tgpgsign = true\n[tag]\n\tgpgsign = true\n",
                encoding="utf-8",
            )
            repo = _init(td)
            _write(repo, "README.md", "x\n")
            _git(repo, "add", "-A")
            subprocess.check_call(["git", *GIT_ID, "commit", "-q", "-m", "base"], cwd=repo, env=env)  # setup only: unsigned
            wt = pathlib.Path(td) / "wt-sign"
            res = self._run(repo, env, "--agent", "a", "--email", "a@example.invalid", "--branch", "a/t", "--path", str(wt))
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            get = lambda where, key: subprocess.run(  # noqa: E731
                ["git", "config", "--get", key], cwd=where, capture_output=True, text=True, env=env
            ).stdout.strip()
            self.assertEqual(get(wt, "commit.gpgsign"), "false")
            self.assertEqual(get(wt, "tag.gpgsign"), "false")
            self.assertEqual(get(repo, "commit.gpgsign"), "true")  # owner's checkout unchanged
            c = subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", "agent"], cwd=wt,
                               capture_output=True, text=True, env=env)
            self.assertEqual(c.returncode, 0, c.stderr)  # would fail trying the owner's (missing) key


# ---------------------------------------------------------------- S4 ----
class TestS4GitConfigBaseline(unittest.TestCase):
    """SCM-06 / SCM-08: opt-in baseline config, no identity or secrets."""

    PATH = REPO_ROOT / "profiles" / "git" / "gitconfig-baseline"

    def _entries(self) -> dict:
        out = subprocess.check_output(["git", "config", "-f", str(self.PATH), "--list"], text=True)
        pairs = [line.split("=", 1) for line in out.splitlines() if "=" in line]
        return {k.lower(): v for k, v in pairs}

    def test_required_settings(self) -> None:
        e = self._entries()
        for key, val in {
            "transfer.fsckobjects": "true",
            "fetch.fsckobjects": "true",
            "receive.fsckobjects": "true",
            "pull.ff": "only",
            "fetch.prune": "true",
            "push.default": "simple",
            "init.defaultbranch": "main",
        }.items():
            self.assertEqual(e.get(key), val, key)
        self.assertTrue(any(k.startswith("alias.") for k in e))

    def test_no_identity_credentials_or_signing(self) -> None:
        e = self._entries()
        for k in e:
            self.assertFalse(k.startswith(("user.", "credential.", "url.")), k)
        self.assertNotIn("commit.gpgsign", e)
        self.assertNotIn("gpg.format", e)


# ------------------------------------------- S1 follow-up (D4 + W1/W2) ----
class TestS1ScopeHardening(unittest.TestCase):
    """D4 finding 3 (./ prefix), W1 (code outside scope), W2 (scope from base file)."""

    _run = TestS1SourceDirNotVacuous._run
    _lib_repo = TestS1SourceDirNotVacuous._lib_repo

    def test_dot_slash_source_dir_still_mutates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._lib_repo(td)
            res = self._run(repo, "--source-dir", "./lib")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("mutant öldürüldü", res.stdout)
            self.assertNotIn("TEMİZ", res.stdout)

    def test_dot_source_dir_means_whole_repo_without_tests(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._lib_repo(td)
            res = self._run(repo, "--source-dir", ".")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("mutant öldürüldü", res.stdout)
            self.assertNotIn("tests/test_m.py", res.stdout)

    def _dummy_src_repo(self, td: str) -> pathlib.Path:
        """W1: src/ holds only an empty __init__.py; the real change is in lib/."""
        repo = _init(td)
        _write(repo, "src/__init__.py", "")
        _write(repo, "lib/__init__.py", "")
        _write(repo, "lib/m.py", "def f(a, b):\n    return a\n")
        _write(repo, "tests/__init__.py", "")
        # A real test: without it the scope tests below passed only because an
        # empty suite "killed" every mutant (W3, found while fixing W1/W2).
        _write(
            repo,
            "tests/test_m.py",
            "import unittest\nfrom lib.m import f\n\n\nclass T(unittest.TestCase):\n"
            "    def test_f(self):\n        self.assertEqual(f(2, 3), 5)\n",
        )
        _commit(repo, "base")
        _write(repo, "lib/m.py", "def f(a, b):\n    return a + b\n")
        _commit(repo, "head")
        return repo

    def test_changed_code_outside_scope_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._dummy_src_repo(td)
            res = self._run(repo)
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout)
            self.assertIn("lib/m.py", res.stdout)

    def test_test_files_outside_scope_do_not_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = _init(td)
            _write(repo, "src/__init__.py", "")
            _write(repo, "src/m.py", "def f():\n    return 1\n")
            _write(repo, "tests/__init__.py", "")
            _commit(repo, "base")
            _write(repo, "tests/test_x.py", "import unittest\n")
            _write(repo, "pkg/test_y.py", "X = 1\n")
            _write(repo, "pkg/z_test.py", "X = 1\n")
            _write(repo, "pkg/conftest.py", "X = 1\n")
            _commit(repo, "head")
            res = self._run(repo)
            self.assertEqual(res.returncode, 0, res.stdout)

    def _scope(self, repo: pathlib.Path, text: str) -> str:
        p = repo.parent / "scope.txt"
        p.write_text(text, encoding="utf-8")
        return str(p)

    def test_exempt_pattern_allows_reviewed_outside_code(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._dummy_src_repo(td)
            scope = self._scope(repo, "source: src\nexempt: lib/*  # yalnız gösterim kodu\n")
            res = self._run(repo, "--scope-file", scope)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("lib/m.py", res.stdout)  # still visible to the reviewer

    def test_scope_file_sources_are_used(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._dummy_src_repo(td)
            scope = self._scope(repo, "# yorum\nsource: src\nsource: lib\n")
            res = self._run(repo, "--scope-file", scope)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("mutant öldürüldü", res.stdout)

    def test_scope_file_overrides_environment(self) -> None:
        """W2: a PR-controlled env var cannot redirect a scope fixed in the base file."""
        with tempfile.TemporaryDirectory() as td:
            repo = self._dummy_src_repo(td)
            scope = self._scope(repo, "source: lib\n")
            _write(repo, "decoy/__init__.py", "")
            res = self._run(repo, "--scope-file", scope, env_dir="decoy")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("mutant öldürüldü", res.stdout)

    def test_scope_file_without_source_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._dummy_src_repo(td)
            scope = self._scope(repo, "exempt: lib/*\n")
            res = self._run(repo, "--scope-file", scope)
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout)

    def test_missing_scope_file_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._dummy_src_repo(td)
            res = self._run(repo, "--scope-file", str(repo.parent / "absent.txt"))
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout)

    def test_template_scope_file_exists_and_names_src(self) -> None:
        text = (REPO_ROOT / "docs" / "policy" / "mutation-scope.txt").read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^source:\s*src\s*$")


class TestS1TestBaseline(unittest.TestCase):
    """W3: mutants are only 'killed' by tests that ran and passed on unmutated code."""

    _run = TestS1SourceDirNotVacuous._run

    def _repo(self, td: str, test_body: str | None) -> pathlib.Path:
        repo = _init(td)
        _write(repo, "lib/__init__.py", "")
        _write(repo, "lib/m.py", "def f(a, b):\n    return a\n")
        _write(repo, "tests/__init__.py", "")
        if test_body is not None:
            _write(repo, "tests/test_m.py", test_body)
        _commit(repo, "base")
        _write(repo, "lib/m.py", "def f(a, b):\n    return a + b\n")
        _commit(repo, "head")
        return repo

    def test_no_tests_is_not_a_perfect_score(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            res = self._run(self._repo(td, None), "--source-dir", "lib")
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout)
            self.assertNotIn("mutant öldürüldü", res.stdout)

    def test_suite_failing_on_unmutated_code_is_not_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            body = (
                "import unittest\nfrom lib.m import f\n\n\nclass T(unittest.TestCase):\n"
                "    def test_f(self):\n        self.assertEqual(f(2, 3), 99)\n"
            )
            res = self._run(self._repo(td, body), "--source-dir", "lib")
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout)
            self.assertNotIn("mutant öldürüldü", res.stdout)

    def test_passing_suite_still_scores(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            body = (
                "import unittest\nfrom lib.m import f\n\n\nclass T(unittest.TestCase):\n"
                "    def test_f(self):\n        self.assertEqual(f(2, 3), 5)\n"
            )
            res = self._run(self._repo(td, body), "--source-dir", "lib")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("mutant öldürüldü", res.stdout)


class TestS2Hardening(unittest.TestCase):
    """D4 findings 1 (prefixed IDs) and 4 (invalid revision)."""

    def test_prefixed_ids_are_entries(self) -> None:
        from scripts.check_append_only_log import check_log, split_entries

        base = BASE_LOG.replace("LOG-", "AIOS-LOG-")
        _, entries = split_entries(base)
        self.assertEqual([e for e, _ in entries], ["AIOS-LOG-0001", "AIOS-LOG-0002"])
        self.assertEqual(check_log(base, base + "\n## AIOS-LOG-0003 — x\n"), [])
        self.assertTrue(check_log(base, base.replace("- one", "- 1")))
        self.assertTrue(check_log(base, base + "\n## AIOS-LOG-0001 — dup\n"))

    def _repo(self, td: str) -> pathlib.Path:
        repo = _init(td)
        _write(repo, "docs/log.md", BASE_LOG)
        _commit(repo, "base")
        _write(repo, "docs/log.md", BASE_LOG.replace("- two", "- 2"))
        _commit(repo, "head")
        return repo

    def _run(self, repo: pathlib.Path, base: str, head: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "check_append_only_log.py"),
             "--base", base, "--head", head, "--cwd", str(repo), "docs/log.md"],
            capture_output=True, text=True,
        )

    def test_invalid_base_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._repo(td)
            res = self._run(repo, "deadbeef", "HEAD")
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout + res.stderr)
            self.assertNotIn("TEMİZ", res.stdout)

    def test_invalid_head_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = self._repo(td)
            res = self._run(repo, "HEAD~1", "no-such-ref")
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("KANITSIZ", res.stdout + res.stderr)


# ---------------------------------------------------------------- CI ----
class TestCiWiring(unittest.TestCase):
    def test_workflows_run_append_only_check_and_pass_source_dir(self) -> None:
        for name in ("assurance-gates.yml", "reusable-assurance-gates.yml"):
            text = (REPO_ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
            self.assertIn("check_append_only_log.py", text, name)
            self.assertIn("MUTATION_SOURCE_DIR", text, name)
            mirror = (REPO_ROOT / "docs" / "ci" / name).read_text(encoding="utf-8")
            self.assertEqual(text, mirror, f"docs/ci/{name} must mirror the workflow")

    def test_append_only_list_read_from_base(self) -> None:
        text = (REPO_ROOT / ".github" / "workflows" / "assurance-gates.yml").read_text(encoding="utf-8")
        self.assertIn("$TRUSTED/docs/policy/append-only-logs.txt", text)

    def test_mutation_scope_read_from_base(self) -> None:
        text = (REPO_ROOT / ".github" / "workflows" / "assurance-gates.yml").read_text(encoding="utf-8")
        self.assertIn('--scope-file "$TRUSTED/docs/policy/mutation-scope.txt"', text)
        reusable = (REPO_ROOT / ".github" / "workflows" / "reusable-assurance-gates.yml").read_text(encoding="utf-8")
        self.assertIn('git show "$BASE_SHA:docs/policy/mutation-scope.txt"', reusable)


if __name__ == "__main__":
    unittest.main()
