"""Unit tests for scripts/bootstrap.sh, reusable control-plane workflow, and Org Ruleset JSON."""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
BOOTSTRAP_SCRIPT = REPO_ROOT / "scripts" / "bootstrap.sh"
ORG_RULESET_FILE = REPO_ROOT / "docs" / "ci" / "org-ruleset-main.json"
REUSABLE_WF_FILE = REPO_ROOT / "docs" / "ci" / "reusable-assurance-gates.yml"
CALLER_WF_FILE = REPO_ROOT / "docs" / "ci" / "caller-assurance-gates.yml"


def _init_mini_repo(tmp_dir: pathlib.Path) -> pathlib.Path:
    """Create a minimal copy of template assets in a fresh git repo."""
    repo = tmp_dir / "student-project"
    repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.name", "Test User"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)

    for rel in [
        "scripts/bootstrap.sh",
        ".github/CODEOWNERS",
        ".githooks/prepare-commit-msg",
        "docs/ci/assurance-gates.yml",
        "docs/ci/caller-assurance-gates.yml",
        "docs/ci/cross-family-critic.yml",
        "docs/ci/scheduled-audits.yml",
        "docs/ci/org-ruleset-main.json",
    ]:
        src = REPO_ROOT / rel
        dst = repo / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    return repo


class TestBootstrapAndAdoptionAssets(unittest.TestCase):
    def test_bootstrap_dry_run_makes_no_changes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = _init_mini_repo(pathlib.Path(td))
            res = subprocess.run(
                [
                    "bash",
                    str(repo / "scripts" / "bootstrap.sh"),
                    "--owner",
                    "@advisor @student",
                    "--with-optional-workflows",
                    "--dry-run",
                ],
                cwd=repo,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, msg=res.stderr)
            self.assertIn("[DRY-RUN]", res.stdout)
            self.assertFalse((repo / ".github" / "workflows").exists())
            self.assertNotIn("@advisor", (repo / ".github" / "CODEOWNERS").read_text(encoding="utf-8"))

    def test_bootstrap_standalone_sets_workflows_owners_and_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = _init_mini_repo(pathlib.Path(td))
            res = subprocess.run(
                [
                    "bash",
                    str(repo / "scripts" / "bootstrap.sh"),
                    "--owner",
                    "@dr-avci @lead-student",
                    "--with-optional-workflows",
                    "--skip-tests",
                ],
                cwd=repo,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, msg=res.stderr)
            wf_dir = repo / ".github" / "workflows"
            self.assertTrue((wf_dir / "assurance-gates.yml").is_file())
            self.assertTrue((wf_dir / "cross-family-critic.yml").is_file())
            self.assertTrue((wf_dir / "scheduled-audits.yml").is_file())

            codeowners = (repo / ".github" / "CODEOWNERS").read_text(encoding="utf-8")
            self.assertIn("@dr-avci @lead-student", codeowners)
            self.assertNotIn("@cigdemavci", codeowners)

            hooks_path = subprocess.run(
                ["git", "config", "--get", "core.hooksPath"],
                cwd=repo,
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            self.assertEqual(hooks_path, ".githooks")

    def test_bootstrap_reusable_mode_installs_caller_workflow(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = _init_mini_repo(pathlib.Path(td))
            res = subprocess.run(
                [
                    "bash",
                    str(repo / "scripts" / "bootstrap.sh"),
                    "--mode",
                    "reusable",
                    "--skip-tests",
                ],
                cwd=repo,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, msg=res.stderr)
            installed = (repo / ".github" / "workflows" / "assurance-gates.yml").read_text(encoding="utf-8")
            self.assertIn("reusable-assurance-gates.yml@v1", installed)

    def test_org_ruleset_json_enforces_binding_ci_and_codeowners(self) -> None:
        data = json.loads(ORG_RULESET_FILE.read_text(encoding="utf-8"))
        self.assertEqual(data["enforcement"], "active")
        self.assertIn("refs/heads/main", data["conditions"]["ref_name"]["include"])

        rules_by_type = {r["type"]: r for r in data["rules"]}
        self.assertIn("pull_request", rules_by_type)
        self.assertTrue(rules_by_type["pull_request"]["parameters"]["require_code_owner_review"])
        self.assertTrue(rules_by_type["pull_request"]["parameters"]["dismiss_stale_reviews_on_push"])

        self.assertIn("required_status_checks", rules_by_type)
        contexts = [
            c["context"]
            for c in rules_by_type["required_status_checks"]["parameters"]["required_status_checks"]
        ]
        self.assertIn("Deterministik CI, Risk Sınıflandırma ve Test Kilidi", contexts)

    def test_reusable_workflow_separates_control_plane_from_pr_code(self) -> None:
        reusable = REUSABLE_WF_FILE.read_text(encoding="utf-8")
        caller = CALLER_WF_FILE.read_text(encoding="utf-8")
        self.assertIn("workflow_call:", reusable)
        self.assertIn("path: .ise-control-plane", reusable)
        self.assertIn('CP_SCRIPTS: .ise-control-plane/scripts', reusable)
        self.assertIn("Deterministik CI, Risk Sınıflandırma ve Test Kilidi", reusable)
        self.assertIn("uses: cigdemavci/ise-project-template/.github/workflows/reusable-assurance-gates.yml@v1", caller)


if __name__ == "__main__":
    unittest.main()
