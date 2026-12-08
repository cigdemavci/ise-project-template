#!/usr/bin/env python3
"""Pure-Python secret content scanner for git diffs (Section 1 & Ek A).

Complements filename checks (`.env`, `secrets/`) by scanning added lines in code diffs
for embedded credentials, private keys, and provider tokens. Zero external dependencies.

SPEC-001 K4: by default every commit in base..head is scanned on its own, so a key
added in one commit and removed in a later one is still reported (it stays in history).
A placeholder waiver applies only when the matched value itself carries a placeholder
marker; a comment such as `# example` elsewhere on the line no longer hides a real key.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from typing import List, Sequence, Tuple

SECRET_PATTERNS: Sequence[Tuple[str, re.Pattern[str]]] = (
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub Token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("OpenAI/Anthropic Key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9\-_]{20,}\b")),
    ("Slack Token", re.compile(r"\bxox[baprs]-[0-9A-Za-z\-]{10,}\b")),
    (
        "Hardcoded Secret Assignment",
        re.compile(
            r"""(?i)\b(?:api_key|secret_key|access_token|private_key|db_password|passwd)\b\s*[:=]\s*["'][A-Za-z0-9/+=_\-]{16,}["']"""
        ),
    ),
)

PLACEHOLDER_MARKERS = ("DUMMY", "EXAMPLE", "PLACEHOLDER", "REDACTED", "CHANGEME", "YOUR_", "FAKE_")


def is_placeholder(value: str) -> bool:
    upper = value.upper()
    return any(tok in upper for tok in PLACEHOLDER_MARKERS)


def _line_finding(content: str) -> str | None:
    for label, pattern in SECRET_PATTERNS:
        for match in pattern.finditer(content):
            if not is_placeholder(match.group(0)):
                return label
    return None


def scan_diff_text(diff_text: str, commit: str = "") -> List[str]:
    findings: List[str] = []
    current_file = ""
    where = f" (commit {commit[:8]})" if commit else ""
    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            current_file = ""
            continue
        if line.startswith("+++ b/"):
            current_file = line[6:].strip()
            continue
        if not line.startswith("+") or line.startswith("+++"):
            continue
        label = _line_finding(line[1:])
        if label:
            findings.append(
                f"[SECRET İÇERİĞİ · {label}] {current_file or '<unknown>'}{where}: hassas anahtar/token deseni tespit edildi."
            )
    return findings


def scan_commits(base: str, head: str, cwd: str | None = None) -> List[str]:
    """Scan each non-merge commit in base..head separately (history-aware)."""
    shas = subprocess.check_output(
        ["git", "rev-list", "--reverse", "--no-merges", f"{base}..{head}"], text=True, cwd=cwd
    ).split()
    findings: List[str] = []
    for sha in shas:
        diff_text = subprocess.check_output(
            ["git", "show", "--no-renames", "-U0", "--format=", sha], text=True, errors="replace", cwd=cwd
        )
        findings.extend(scan_diff_text(diff_text, commit=sha))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan added git diff lines for embedded secrets.")
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--cwd", default=None)
    parser.add_argument(
        "--final-diff-only",
        action="store_true",
        help="Legacy mode: scan only the combined base...head diff (misses keys removed in a later commit).",
    )
    args = parser.parse_args()

    if args.final_diff_only:
        diff_text = subprocess.check_output(
            ["git", "diff", "--no-renames", "-U0", f"{args.base}...{args.head}"],
            text=True,
            errors="replace",
            cwd=args.cwd,
        )
        findings = scan_diff_text(diff_text)
    else:
        findings = scan_commits(args.base, args.head, cwd=args.cwd)
    if not findings:
        print("Secret İçerik Taraması: TEMİZ (eklenen satırlarda gömülü anahtar/token yok).")
        return 0

    print("Secret İçerik Taraması: İHLAL TESPİT EDİLDİ!")
    for item in findings:
        print(f"- {item}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
