#!/usr/bin/env python3
"""Automated PR Risk Classifier implementing the Agent-Assisted SDLC Risk-Gate Matrix.

Combines:
1. File-path ownership rules (Low / Medium / High)
2. Semantic escalators over added diff lines:
   - Dependency manifests / lockfiles -> at least Medium
   - CI / hooks / policy / governance files -> High
   - New network calls, auth/crypto logic, or PII references -> High
3. Max-axis combination rule: highest triggered risk determines PR level.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from typing import Dict, List, Tuple

try:  # executed as `python3 scripts/classify_risk.py`
    from check_test_lock import is_test_infra_change
except ImportError:  # imported as `scripts.classify_risk`
    from scripts.check_test_lock import is_test_infra_change


RISK_ORDER = {"low": 0, "medium": 1, "high": 2}

GOVERNANCE_PREFIXES = (
    ".github/",
    ".agents/",
    ".claude/",
    ".codex/",
    ".cursor/",
    ".githooks/",
    "scripts/",
    "profiles/",
    ".semgrep/",
    "docs/policy/",
    "docs/ci/",
    "docs/adr/",
)

GOVERNANCE_FILES = {
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    ".mcp.json",
    "mcp_config.json",
}

HIGH_RISK_PREFIXES = (
    "src/auth/",
    "src/payments/",
    "migrations/",
    "tests/contract/",
    "tests/regression/",
    "tests/negative/",
    "secrets/",
)

MANIFEST_FILENAMES = {
    "requirements.txt",
    "requirements-dev.txt",
    "pyproject.toml",
    "poetry.lock",
    "uv.lock",
    "pipfile",
    "pipfile.lock",
    "package.json",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "cargo.toml",
    "cargo.lock",
    "go.mod",
    "go.sum",
}

LOW_RISK_PREFIXES = (
    "docs/",
    "ui/",
    "tests/unit/",
)

LOW_RISK_FILES = {
    "README.md",
    ".gitignore",
    "LICENSE",
}

SEMANTIC_HIGH_PATTERNS: List[Tuple[str, re.Pattern]] = [
    (
        "yeni ağ çağrısı",
        re.compile(
            r"\b(requests\.(get|post|put|delete|request)|urllib\.request|httpx\.|aiohttp\.|fetch\s*\(|axios\.|socket\.connect|curl\s+|wget\s+)",
            re.IGNORECASE,
        ),
    ),
    (
        "yetkilendirme/kriptografi kodu",
        re.compile(
            r"\b(jwt\.decode|jwt\.encode|oauth|authorize|check_permission|rbac|bcrypt|argon2|hmac\.|cryptography\.|secret_key|private_key)",
            re.IGNORECASE,
        ),
    ),
    (
        "kişisel/düzenlenmiş veri referansı",
        re.compile(
            r"\b(tc_kimlik|tckn|national_id|ssn|credit_card|card_number|iban|patient_id|personal_data|pii_)\b",
            re.IGNORECASE,
        ),
    ),
]


def max_risk(current: str, candidate: str) -> str:
    return candidate if RISK_ORDER[candidate] > RISK_ORDER[current] else current


def classify_changes(changed_files: List[str], added_lines_by_file: Dict[str, List[str]]) -> Dict[str, object]:
    level = "low"
    reasons: List[str] = []

    for raw_path in changed_files:
        path = raw_path.replace("\\", "/")
        while path.startswith("./"):
            path = path[2:]
        base = os.path.basename(path).lower()

        if path in GOVERNANCE_FILES or any(path.startswith(p) for p in GOVERNANCE_PREFIXES):
            level = max_risk(level, "high")
            reasons.append(f"[Yüksek · Denetim/Politika] {path}")
            continue

        if is_test_infra_change(path, added_lines_by_file.get(path, []), []):
            level = max_risk(level, "high")
            reasons.append(f"[Yüksek · Test Altyapısı] {path}")
            continue

        if any(path.startswith(p) for p in HIGH_RISK_PREFIXES):
            level = max_risk(level, "high")
            reasons.append(f"[Yüksek · Kritik Yol] {path}")
            continue

        if base in MANIFEST_FILENAMES or base.endswith(".lock"):
            level = max_risk(level, "medium")
            reasons.append(f"[Orta · Bağımlılık/Lockfile] {path}")
        elif path in LOW_RISK_FILES or any(path.startswith(p) for p in LOW_RISK_PREFIXES):
            reasons.append(f"[Düşük · Yol Kuralı] {path}")
        else:
            level = max_risk(level, "medium")
            reasons.append(f"[Orta · Kaynak/İş Mantığı] {path}")

        # Semantic escalators on added lines (skip documentation & test files)
        if not path.startswith("docs/") and not path.startswith("tests/") and not path.endswith(".md"):
            for line in added_lines_by_file.get(path, []):
                for label, pattern in SEMANTIC_HIGH_PATTERNS:
                    if pattern.search(line):
                        level = max_risk(level, "high")
                        reasons.append(f"[Yüksek · Anlamsal Yükseltici ({label})] {path}")
                        break

    # Deduplicate while preserving order
    unique_reasons = list(dict.fromkeys(reasons))
    return {
        "risk_level": level,
        "changed_files_count": len(changed_files),
        "reasons": unique_reasons,
    }


def git_diff_data(base_ref: str, head_ref: str, cwd: str = None) -> Tuple[List[str], Dict[str, List[str]]]:
    files_out = subprocess.check_output(
        ["git", "diff", "--no-renames", "--name-only", f"{base_ref}...{head_ref}"],
        text=True,
        cwd=cwd,
    )
    changed_files = [line.strip() for line in files_out.splitlines() if line.strip()]

    added_lines: Dict[str, List[str]] = {f: [] for f in changed_files}
    diff_out = subprocess.check_output(
        ["git", "diff", "--no-renames", "-U0", f"{base_ref}...{head_ref}"],
        text=True,
        errors="replace",
        cwd=cwd,
    )
    current_file = ""
    for line in diff_out.splitlines():
        if line.startswith("diff --git "):
            current_file = ""
        elif line.startswith("--- a/"):
            current_file = line[6:].strip()
            added_lines.setdefault(current_file, [])
        elif line.startswith("+++ b/"):
            current_file = line[6:].strip()
            added_lines.setdefault(current_file, [])
        elif line.startswith("+") and not line.startswith("+++"):
            if current_file:
                added_lines[current_file].append(line[1:])
    return changed_files, added_lines


def validate_high_risk_pr_body(pr_body: str) -> List[str]:
    """Verify high-risk PR description references a Spec/ADR and checks off GSN defeaters D1-D5."""
    errors: List[str] = []
    if not re.search(r"(docs/specs/\S+|SPEC-\d+|ADR-\d+|#\d+)", pr_body):
        errors.append("Yüksek riskli PR için bağlı Spec/Issue veya ADR referansı eksik (ör. SPEC-001, docs/specs/..., #42).")
    checked_defs = re.findall(r"-\s*\[[xX]\]\s*`?D([1-5])`?", pr_body)
    missing = [f"D{i}" for i in range(1, 6) if str(i) not in checked_defs]
    if missing:
        errors.append(f"Yüksek riskli PR'da çürütülmemiş GSN defeater kutucukları var: {', '.join(missing)}.")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify PR risk level using path rules and semantic escalators.")
    parser.add_argument("--base", default="HEAD~1", help="Base git ref (default: HEAD~1)")
    parser.add_argument("--head", default="HEAD", help="Head git ref (default: HEAD)")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    parser.add_argument(
        "--enforce-high-risk",
        action="store_true",
        help="Fail CI if risk_level is high and PR_BODY lacks Spec/ADR reference or GSN D1-D5 checkboxes.",
    )
    args = parser.parse_args()

    try:
        changed_files, added_lines = git_diff_data(args.base, args.head)
    except subprocess.CalledProcessError as exc:
        print(f"git diff çalıştırılamadı: {exc}", file=sys.stderr)
        sys.exit(2)

    result = classify_changes(changed_files, added_lines)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Risk Düzeyi: {str(result['risk_level']).upper()}")
        print(f"Değişen Dosya Sayısı: {result['changed_files_count']}")
        for r in result["reasons"]:
            print(f"  - {r}")

    if args.enforce_high_risk and result["risk_level"] == "high":
        pr_body = os.environ.get("PR_BODY", "")
        errors = validate_high_risk_pr_body(pr_body)
        if errors:
            print("Yüksek Risk Kapısı BAŞARISIZ:", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
