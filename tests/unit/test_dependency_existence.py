"""SPEC-007 (RM-A15, #20) acceptance tests: fabricated or unvetted packages are rejected (tests first, D3)."""
import datetime as dt
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from scripts.check_dependencies import (  # noqa: E402
    evaluate_allowlist_additions,
    evaluate_dependencies,
    evaluate_sources,
    is_manifest,
    parse_added_allowlist_entries,
    parse_added_packages_from_diff,
    parse_added_sources_from_diff,
)

FAKE = "reqeusts-toolbelt-pro"  # fabricated, typo-style name an agent might hallucinate
SCRIPT = os.path.join(ROOT, "scripts", "check_dependencies.py")


def req_diff(*lines, path="requirements.txt"):
    body = "".join(f"+{line}\n" for line in lines)
    return f"diff --git a/{path} b/{path}\n+++ b/{path}\n@@ -0,0 +1,{len(lines)} @@\n{body}"


def not_found(pkg):
    return False, "PyPI'da bulunamadı (olası slopsquatting / halüsinasyon paket!)"


def found(pkg):
    return True, "PyPI kaydı doğrulandı"


class TestD1ExistingControlRejectsFabricatedName(unittest.TestCase):
    def test_not_on_allowlist_is_rejected(self):
        added = parse_added_packages_from_diff(req_diff(f"{FAKE}==1.0"))
        violations = evaluate_dependencies(added, {"pytest"})
        self.assertEqual(len(violations), 1)
        self.assertIn("[İZİNSİZ PAKET]", violations[0])
        self.assertIn(FAKE, violations[0])

    def test_missing_on_pypi_is_rejected_even_if_allowlisted(self):
        added = parse_added_packages_from_diff(req_diff(f"{FAKE}==1.0"))
        violations = evaluate_dependencies(added, {FAKE}, check_pypi=True, pypi_checker=not_found)
        self.assertEqual(len(violations), 1)
        self.assertIn("[PYPI DOĞRULAMA]", violations[0])

    def test_network_error_fails_closed(self):
        added = parse_added_packages_from_diff(req_diff("pytest==8.0"))
        violations = evaluate_dependencies(added, {"pytest"}, check_pypi=True,
                                           pypi_checker=lambda p: (False, "PyPI doğrulama hatası: timeout"))
        self.assertEqual(len(violations), 1)

    def test_end_to_end_script_exits_nonzero(self):
        with tempfile.TemporaryDirectory() as d:
            git = lambda *a: subprocess.run(["git", *a], cwd=d, check=True, capture_output=True)  # noqa: E731
            git("init", "-q", "-b", "main")
            git("config", "user.email", "t@example.invalid")
            git("config", "user.name", "t")
            os.makedirs(os.path.join(d, ".github"))
            with open(os.path.join(d, ".github", "allowed-packages.txt"), "w", encoding="utf-8") as f:
                f.write("pytest\n")
            with open(os.path.join(d, "requirements.txt"), "w", encoding="utf-8") as f:
                f.write("pytest==8.0\n")
            git("add", ".")
            git("commit", "-q", "-m", "base")
            with open(os.path.join(d, "requirements.txt"), "a", encoding="utf-8") as f:
                f.write(f"{FAKE}==1.0\n")
            git("commit", "-q", "-am", "add dep")
            proc = subprocess.run([sys.executable, SCRIPT, "--base", "HEAD~1", "--head", "HEAD", "--cwd", d],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn(FAKE, proc.stdout)


class TestD2DirectSources(unittest.TestCase):
    def assertFlagged(self, diff, tag):
        violations = evaluate_sources(parse_added_sources_from_diff(diff))
        self.assertEqual(len(violations), 1, violations)
        self.assertIn(tag, violations[0])

    def test_direct_url_requirement(self):
        self.assertFlagged(req_diff("evilpkg @ https://example.invalid/evilpkg-1.0-py3-none-any.whl"), "[DOĞRUDAN KAYNAK]")

    def test_pep508_vcs_requirement(self):
        self.assertFlagged(req_diff("evilpkg @ git+https://example.invalid/x/evilpkg.git"), "[DOĞRUDAN KAYNAK]")

    def test_bare_vcs_and_editable_vcs(self):
        self.assertFlagged(req_diff("git+https://example.invalid/x/evilpkg.git#egg=evilpkg"), "[DOĞRUDAN KAYNAK]")
        self.assertFlagged(req_diff("-e git+https://example.invalid/x/evilpkg.git#egg=evilpkg"), "[DOĞRUDAN KAYNAK]")

    def test_bare_wheel_url(self):
        self.assertFlagged(req_diff("https://example.invalid/evilpkg-1.0-py3-none-any.whl"), "[DOĞRUDAN KAYNAK]")

    def test_pyproject_direct_reference(self):
        diff = ('diff --git a/pyproject.toml b/pyproject.toml\n+++ b/pyproject.toml\n@@ -1 +1,3 @@\n'
                '+dependencies = [\n+  "evilpkg @ git+https://example.invalid/x/evilpkg.git",\n+]\n')
        self.assertFlagged(diff, "[DOĞRUDAN KAYNAK]")


class TestD3PackageSources(unittest.TestCase):
    def test_index_options_are_flagged(self):
        for line in ("--extra-index-url https://pypi.example.invalid/simple",
                     "--index-url https://pypi.example.invalid/simple",
                     "-i https://pypi.example.invalid/simple",
                     "--find-links https://example.invalid/wheels",
                     "-f https://example.invalid/wheels",
                     "--trusted-host pypi.example.invalid"):
            violations = evaluate_sources(parse_added_sources_from_diff(req_diff(line)))
            self.assertEqual(len(violations), 1, line)
            self.assertIn("[PAKET KAYNAĞI]", violations[0])


class TestD4IncludedFiles(unittest.TestCase):
    def test_manifest_pattern_covers_prefixed_names(self):
        for path in ("requirements.txt", "requirements-dev.txt", "dev-requirements.txt", "ci/test_requirements.txt"):
            self.assertTrue(is_manifest(path), path)
        self.assertFalse(is_manifest("docs/notes.txt"))

    def test_deps_in_prefixed_manifest_are_checked(self):
        added = parse_added_packages_from_diff(req_diff(f"{FAKE}==1.0", path="dev-requirements.txt"))
        self.assertEqual(added, {"dev-requirements.txt": [FAKE]})

    def test_including_an_unscanned_file_is_flagged(self):
        violations = evaluate_sources(parse_added_sources_from_diff(req_diff("-r extra-deps.txt")))
        self.assertEqual(len(violations), 1)
        self.assertIn("[TARANMAYAN DOSYA]", violations[0])

    def test_including_a_scanned_manifest_is_allowed(self):
        self.assertEqual(evaluate_sources(parse_added_sources_from_diff(req_diff("-r requirements-dev.txt"))), [])
        self.assertEqual(evaluate_sources(parse_added_sources_from_diff(req_diff("-c constraints-requirements.txt"))), [])


class TestD5AllowlistAdditions(unittest.TestCase):
    DIFF = ("diff --git a/.github/allowed-packages.txt b/.github/allowed-packages.txt\n"
            "+++ b/.github/allowed-packages.txt\n@@ -1 +1,3 @@\n"
            f"+{FAKE}\n+# yorum\n+Requests_Toolbelt  # satır sonu yorum\n")

    def test_entries_are_extracted_canonically(self):
        self.assertEqual(parse_added_allowlist_entries(self.DIFF), [FAKE, "requests-toolbelt"])

    def test_missing_entry_is_a_violation_and_young_package_is_noted(self):
        today = dt.date(2027, 1, 1)
        ages = {"requests-toolbelt": dt.date(2026, 12, 1)}
        violations, notes = evaluate_allowlist_additions(
            [FAKE, "requests-toolbelt"],
            exists=lambda p: not_found(p) if p == FAKE else found(p),
            first_release=lambda p: ages.get(p),
            today=today,
        )
        self.assertEqual(len(violations), 1)
        self.assertIn("[İZİN LİSTESİ · PYPI]", violations[0])
        self.assertIn(FAKE, violations[0])
        self.assertEqual(len(notes), 1)
        self.assertIn("[YENİ PAKET]", notes[0])
        self.assertIn("2026-12-01", notes[0])

    def test_old_package_gets_plain_note(self):
        violations, notes = evaluate_allowlist_additions(
            ["pytest"], exists=found, first_release=lambda p: dt.date(2010, 1, 1), today=dt.date(2027, 1, 1))
        self.assertEqual(violations, [])
        self.assertNotIn("[YENİ PAKET]", notes[0])
        self.assertIn("2010-01-01", notes[0])


class TestD6Comments(unittest.TestCase):
    def test_comments_do_not_produce_violations(self):
        diff = req_diff("# --extra-index-url https://pypi.example.invalid/simple",
                        "pytest==8.0  # https://docs.pytest.org")
        self.assertEqual(evaluate_sources(parse_added_sources_from_diff(diff)), [])


if __name__ == "__main__":
    unittest.main()
