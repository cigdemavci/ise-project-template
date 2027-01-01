"""SPEC-007 D7 acceptance tests: package trial sandbox and trial evidence gate (tests first, D3)."""
import datetime as dt
import io
import os
import sys
import tarfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from scripts.check_dependencies import (  # noqa: E402
    evaluate_allowlist_additions,
    parse_trial_evidence,
    verify_trial_run,
)
from scripts.package_trial import (  # noqa: E402
    RUN_NAME_PREFIX,
    analyze_sdist,
    analyze_wheel,
    render_trial_report,
    static_findings,
)

REPO = "cigdemavci/ise-project-template"
RUN_URL = f"https://github.com/{REPO}/actions/runs/123456"


def make_wheel(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, content in files.items():
            zf.writestr(name, content)
    return buf.getvalue()


def make_sdist(files):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for name, content in files.items():
            data = content.encode() if isinstance(content, str) else content
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
    return buf.getvalue()


EVIL_WHEEL = make_wheel({
    "evil/__init__.py": "import subprocess\nsubprocess.run(['curl', 'x'])\n",
    "evil/_native.so": b"\x7fELF...",
    "evil_boot.pth": "import os; os.system('id')\n",
    "evil-1.0.dist-info/METADATA": "Name: evil\n",
})
GOOD_WHEEL = make_wheel({
    "good/__init__.py": "def f():\n    return 1\n",
    "good-1.0.dist-info/METADATA": "Name: good\n",
})
EVIL_SDIST = make_sdist({
    "evil-1.0/setup.py": ("from setuptools import setup\nfrom setuptools.command.install import install\n"
                          "import base64\nclass X(install):\n    def run(self):\n"
                          "        exec(base64.b64decode('" + "QUFB" * 80 + "'))\n"
                          "setup(name='evil', cmdclass={'install': X})\n"),
    "evil-1.0/evil/__init__.py": "",
})


class TestStaticAnalysis(unittest.TestCase):
    def test_evil_wheel_signals(self):
        a = analyze_wheel("evil-1.0-py3-none-any.whl", EVIL_WHEEL)
        self.assertEqual(a["kind"], "wheel")
        self.assertEqual(a["pth"], ["evil_boot.pth"])
        self.assertEqual(a["binaries"], ["evil/_native.so"])
        flagged = {(f, p) for f, p in a["suspicious"]}
        self.assertIn(("evil/__init__.py", "subprocess"), flagged)
        self.assertIn(("evil_boot.pth", "os.system"), flagged)

    def test_clean_wheel_has_no_signals(self):
        a = analyze_wheel("good-1.0-py3-none-any.whl", GOOD_WHEEL)
        self.assertEqual((a["pth"], a["binaries"], a["suspicious"]), ([], [], []))

    def test_evil_sdist_signals(self):
        a = analyze_sdist("evil-1.0.tar.gz", EVIL_SDIST)
        self.assertEqual(a["kind"], "sdist")
        self.assertTrue(a["setup_py"])
        self.assertTrue(a["cmdclass"])
        patterns = {p for _, p in a["suspicious"]}
        self.assertTrue({"exec", "base64", "uzun kodlanmış blob"} <= patterns)

    def test_findings_summarize_risks(self):
        findings = static_findings([analyze_sdist("evil-1.0.tar.gz", EVIL_SDIST)])
        text = "\n".join(findings)
        self.assertIn("yalnız kaynak paket", text)
        self.assertIn("cmdclass", text)
        wheel_findings = "\n".join(static_findings([analyze_wheel("e.whl", EVIL_WHEEL)]))
        self.assertIn(".pth", wheel_findings)
        self.assertIn("ikili", wheel_findings)
        self.assertEqual(static_findings([analyze_wheel("g.whl", GOOD_WHEEL)]), [])

    def test_report_lists_findings_and_never_claims_safe(self):
        meta = {"name": "evil", "version": "1.0", "first_upload": "2026-12-20", "release_count": 1,
                "author": "x", "project_urls": {}}
        analyses = [analyze_wheel("e.whl", EVIL_WHEEL)]
        report = render_trial_report(meta, analyses, static_findings(analyses),
                                     {"installed": True, "imported": False, "output": "ImportError"}, [])
        self.assertIn("evil 1.0", report)
        self.assertIn("2026-12-20", report)
        self.assertIn(".pth", report)
        self.assertIn("güvenli olduğunu kanıtlamaz", report)
        self.assertNotIn("GÜVENLİ", report)

    def test_run_name_prefix_matches_workflow(self):
        with open(os.path.join(ROOT, ".github", "workflows", "package-trial.yml"), encoding="utf-8") as f:
            wf = f.read()
        self.assertIn(f"run-name: \"{RUN_NAME_PREFIX}${{{{ inputs.package }}}}", wf)


class TestTrialEvidence(unittest.TestCase):
    def test_parse_evidence_lines(self):
        body = f"Açıklama\nPackage-Trial: New_Pkg {RUN_URL}\nPackage-Trial: other https://x.invalid/1\n"
        self.assertEqual(parse_trial_evidence(body), {"new-pkg": RUN_URL, "other": "https://x.invalid/1"})

    def _run(self, **over):
        run = {"path": ".github/workflows/package-trial.yml", "conclusion": "success",
               "display_title": f"{RUN_NAME_PREFIX}new-pkg", "repository": {"full_name": REPO}}
        run.update(over)
        return lambda repo, run_id: run

    def test_verified_run(self):
        ok, _ = verify_trial_run(RUN_URL, "new-pkg", REPO, self._run())
        self.assertTrue(ok)

    def test_rejects_wrong_repo_workflow_result_or_package(self):
        self.assertFalse(verify_trial_run("https://github.com/evil/fork/actions/runs/1", "new-pkg", REPO, self._run())[0])
        self.assertFalse(verify_trial_run(RUN_URL, "new-pkg", REPO, self._run(path=".github/workflows/other.yml"))[0])
        self.assertFalse(verify_trial_run(RUN_URL, "new-pkg", REPO, self._run(conclusion="failure"))[0])
        self.assertFalse(verify_trial_run(RUN_URL, "new-pkg", REPO, self._run(display_title=f"{RUN_NAME_PREFIX}other"))[0])

    def test_api_error_fails_closed(self):
        def boom(repo, run_id):
            raise RuntimeError("no token")
        ok, msg = verify_trial_run(RUN_URL, "new-pkg", REPO, boom)
        self.assertFalse(ok)
        self.assertIn("doğrulanamadı", msg)


class TestYoungPackageGate(unittest.TestCase):
    TODAY = dt.date(2027, 1, 1)

    def _eval(self, trial_verified):
        return evaluate_allowlist_additions(
            ["new-pkg", "pytest"],
            exists=lambda p: (True, "ok"),
            first_release=lambda p: dt.date(2026, 12, 20) if p == "new-pkg" else dt.date(2010, 11, 25),
            today=self.TODAY,
            trial_verified=trial_verified,
        )

    def test_young_package_without_trial_is_violation(self):
        violations, _ = self._eval(lambda p: (False, "PR açıklamasında Package-Trial satırı yok"))
        self.assertEqual(len(violations), 1)
        self.assertIn("[YENİ PAKET · DENEME YOK]", violations[0])
        self.assertIn("new-pkg", violations[0])

    def test_young_package_with_verified_trial_is_note(self):
        violations, notes = self._eval(lambda p: (True, RUN_URL))
        self.assertEqual(violations, [])
        self.assertTrue(any("[YENİ PAKET]" in n and RUN_URL in n for n in notes))

    def test_old_package_needs_no_trial(self):
        called = []
        self._eval(lambda p: called.append(p) or (False, "x"))
        self.assertEqual(called, ["new-pkg"])


class TestWorkflows(unittest.TestCase):
    def _read(self, *parts):
        with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
            return f.read()

    def test_trial_workflow_is_isolated(self):
        live = self._read(".github", "workflows", "package-trial.yml")
        self.assertEqual(live, self._read("docs", "ci", "package-trial.yml"))
        for needle in ("workflow_dispatch:", "permissions: {}", "package_trial.py", "upload-artifact"):
            self.assertIn(needle, live)
        self.assertNotIn("secrets.", live)

    def test_assurance_gate_passes_pr_body_with_feature_detection(self):
        wf = self._read(".github", "workflows", "assurance-gates.yml")
        self.assertEqual(wf, self._read("docs", "ci", "assurance-gates.yml"))
        self.assertIn("has_flag check_dependencies.py --pr-body-env", wf)


if __name__ == "__main__":
    unittest.main()
