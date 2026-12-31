#!/usr/bin/env python3
"""Repository setup check: are the binding gates actually binding?

A repository created with "Use this template" receives the CI workflows, but
GitHub does not copy branch protection / rulesets or adjust CODEOWNERS. Until
those are set, every gate is advisory: a red check can simply be merged.
This script reads what a read-only token can see and reports:

  error   BRANCH_UNPROTECTED         main has no protection or ruleset
  error   NO_REQUIRED_STATUS_CHECKS  no required status check (CI red != blocked)
  error   CODEOWNERS_MISSING         .github/CODEOWNERS absent
  warning PR_REVIEW_UNVERIFIED       classic protection: PR-review rule not readable without admin
  warning NO_PR_RULE                 ruleset exists but does not require a pull request
  warning CODEOWNERS_TEMPLATE_DEFAULT CODEOWNERS still points only at the template owner
  warning CODEOWNERS_SINGLE_OWNER    a single code owner (bus factor 1)
  warning GATE_CHECK_NOT_REQUIRED    a live gate workflow (approval gate, static analysis)
                                     reports a check the Ruleset does not require (SPEC-001)
  warning BRANCH_UNREADABLE          the API could not be read

Usage (CI):  python3 scripts/check_setup.py --repo "$GITHUB_REPOSITORY" --branch main --json
Usage (local, with gh auth):  GITHUB_TOKEN=$(gh auth token) python3 scripts/check_setup.py --repo owner/name
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

TEMPLATE_DEFAULT_OWNER = "@cigdemavci"

# Gate jobs that become binding only when the Ruleset requires their check name.
# The setup check expects them only if their workflow is live in this repository,
# so a project in reusable control-plane mode is not told to require checks it never runs.
GATE_CHECK_NAMES = (
    "Risk Düzeyine Göre Onay Kapısı",   # approval-gate.yml (SPEC-001 K6)
    "Statik Analiz (ruff + semgrep)",   # assurance-gates.yml static-analysis (SPEC-001 K7)
)
_JOB_NAME_RE = re.compile(r"^\s+name:\s*(.+?)\s*$")


def gate_checks_from_workflows(workflows_dir: str) -> List[str]:
    """Return the known gate check names that a live workflow in `workflows_dir` defines."""
    found: List[str] = []
    if not os.path.isdir(workflows_dir):
        return found
    for name in sorted(os.listdir(workflows_dir)):
        if not name.endswith((".yml", ".yaml")):
            continue
        with open(os.path.join(workflows_dir, name), encoding="utf-8") as f:
            for line in f:
                m = _JOB_NAME_RE.match(line)
                if m and m.group(1).strip("'\"") in GATE_CHECK_NAMES and m.group(1).strip("'\"") not in found:
                    found.append(m.group(1).strip("'\""))
    return [c for c in GATE_CHECK_NAMES if c in found]


def _finding(level: str, code: str, message: str) -> Dict[str, str]:
    return {"level": level, "code": code, "message": message}


def _codeowners_handles(text: str) -> List[str]:
    handles: List[str] = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        for tok in line.split()[1:]:
            if tok.startswith("@") or re.match(r"^[^@\s]+@[^@\s]+$", tok):
                if tok.lower() not in (h.lower() for h in handles):
                    handles.append(tok)
    return handles


def evaluate(
    branch: Optional[Dict[str, Any]],
    rules: Optional[List[Dict[str, Any]]],
    codeowners: Optional[str],
    repo_owner: str,
    expected_checks: Optional[List[str]] = None,
) -> List[Dict[str, str]]:
    findings: List[Dict[str, str]] = []
    rule_types = {str(r.get("type", "")) for r in (rules or [])}

    if branch is None:
        findings.append(_finding("warning", "BRANCH_UNREADABLE",
                                 "Dal bilgisi okunamadı; koruma durumu doğrulanamadı."))
    else:
        protection = branch.get("protection") or {}
        classic = bool(protection.get("enabled"))
        if not branch.get("protected") and not rule_types:
            findings.append(_finding("error", "BRANCH_UNPROTECTED",
                                     "Ana dal korumasız: CI kırmızı olsa bile birleştirme yapılabilir. "
                                     "`./scripts/bootstrap.sh --apply-ruleset` çalıştırın veya Settings → Rules → Rulesets."))
        else:
            rsc = protection.get("required_status_checks") or {}
            classic_checks = bool(rsc.get("contexts") or rsc.get("checks"))
            if "required_status_checks" not in rule_types and not classic_checks:
                findings.append(_finding("error", "NO_REQUIRED_STATUS_CHECKS",
                                         "Zorunlu durum kontrolü yok: `Deterministik CI, Risk Sınıflandırma ve Test Kilidi` "
                                         "kontrolünü zorunlu kılın."))
            else:
                expected_ctx = "Deterministik CI, Risk Sınıflandırma ve Test Kilidi"
                ruleset_contexts = [
                    c.get("context", "")
                    for r in (rules or [])
                    if r.get("type") == "required_status_checks"
                    for c in (r.get("parameters") or {}).get("required_status_checks", [])
                ]
                classic_contexts = list(rsc.get("contexts") or []) + [
                    c.get("context", "") for c in (rsc.get("checks") or []) if isinstance(c, dict)
                ]
                all_contexts = [c for c in (ruleset_contexts + classic_contexts) if c]
                if all_contexts and expected_ctx not in all_contexts:
                    findings.append(_finding("warning", "MISSING_BINDING_CI_CHECK",
                                             f"Zorunlu durum kontrolleri arasında `{expected_ctx}` görünmüyor."))
                unrequired = [c for c in (expected_checks or []) if c not in all_contexts]
                if unrequired:
                    names = ", ".join(f"`{c}`" for c in unrequired)
                    findings.append(_finding("warning", "GATE_CHECK_NOT_REQUIRED",
                                             f"Depoda çalışan kapı kontrolleri Ruleset'te zorunlu değil: {names}. "
                                             "Kırmızı olsalar da birleştirme engellenmez (SPEC-001 K6/K7); "
                                             "Settings → Rules → Rulesets → Require status checks."))
            if "pull_request" not in rule_types:
                if classic:
                    findings.append(_finding("warning", "PR_REVIEW_UNVERIFIED",
                                             "Klasik dal koruması: PR/CODEOWNERS inceleme kuralı yönetici yetkisi olmadan "
                                             "okunamıyor; ayarı elle doğrulayın."))
                else:
                    findings.append(_finding("warning", "NO_PR_RULE",
                                             "Kural seti PR zorunlu kılmıyor: doğrudan push ile kapılar atlanabilir."))

    if codeowners is None:
        findings.append(_finding("error", "CODEOWNERS_MISSING",
                                 "`.github/CODEOWNERS` yok: denetim dosyaları sahipsiz."))
    else:
        handles = _codeowners_handles(codeowners)
        if not handles:
            findings.append(_finding("error", "CODEOWNERS_EMPTY",
                                     "`.github/CODEOWNERS` boş veya yalnızca yorum içeriyor; en az bir sorumlu ekleyin."))
        else:
            only_default = all(h.lower() == TEMPLATE_DEFAULT_OWNER for h in handles)
            if only_default and repo_owner.lower() != TEMPLATE_DEFAULT_OWNER.lstrip("@"):
                findings.append(_finding("warning", "CODEOWNERS_TEMPLATE_DEFAULT",
                                         "CODEOWNERS yalnızca şablon sahibini gösteriyor; bu kişinin depoda yazma yetkisi "
                                         "yoksa GitHub kuralı yok sayar. `./scripts/bootstrap.sh --owner \"@danisman @asistan\"`."))
            elif len(handles) == 1:
                findings.append(_finding("warning", "CODEOWNERS_SINGLE_OWNER",
                                         "Tek code owner var (bus factor = 1); ikinci bir sorumlu ekleyin."))
    return findings


def has_errors(findings: List[Dict[str, str]]) -> bool:
    return any(f["level"] == "error" for f in findings)


def render_markdown(findings: List[Dict[str, str]], repo: str, branch: str) -> str:
    lines = [f"## Kurulum Kontrolü — `{repo}` / `{branch}`", ""]
    if not findings:
        lines.append("✅ Kapılar bağlayıcı: dal korumalı, zorunlu kontrol var, CODEOWNERS ayarlı.")
        return "\n".join(lines) + "\n"
    icon = {"error": "❌", "warning": "⚠️"}
    for f in findings:
        lines.append(f"- {icon.get(f['level'], '•')} **{f['code']}** — {f['message']}")
    lines += ["", "Ayrıntı: `docs/adoption-guide.md` (Bölüm 1) ve `scripts/bootstrap.sh --help`."]
    return "\n".join(lines) + "\n"


def _get(url: str, token: Optional[str]) -> Optional[Any]:
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "X-GitHub-Api-Version": "2022-11-28"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ValueError):
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Check that branch protection and CODEOWNERS make the gates binding.")
    parser.add_argument("--repo", required=True, help="owner/name")
    parser.add_argument("--branch", default="main")
    parser.add_argument("--codeowners", default=".github/CODEOWNERS")
    parser.add_argument("--workflows", default=".github/workflows",
                        help="Live workflow directory; known gate checks found here are expected to be required")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Exit 1 when any error is found.")
    args = parser.parse_args()

    api = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    branch = _get(f"{api}/repos/{args.repo}/branches/{args.branch}", token)
    rules = _get(f"{api}/repos/{args.repo}/rules/branches/{args.branch}", token)
    if not isinstance(rules, list):
        rules = []
    codeowners = None
    if os.path.isfile(args.codeowners):
        with open(args.codeowners, encoding="utf-8") as f:
            codeowners = f.read()

    findings = evaluate(branch if isinstance(branch, dict) else None, rules, codeowners, args.repo.split("/", 1)[0],
                        expected_checks=gate_checks_from_workflows(args.workflows))
    if args.json:
        print(json.dumps({"repo": args.repo, "branch": args.branch, "findings": findings,
                          "has_errors": has_errors(findings)}, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(findings, args.repo, args.branch))
    return 1 if (args.strict and has_errors(findings)) else 0


if __name__ == "__main__":
    sys.exit(main())
