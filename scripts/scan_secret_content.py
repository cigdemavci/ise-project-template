#!/usr/bin/env python3
"""Pure-Python secret content scanner for git diffs (Section 1 & Ek A).

Complements filename checks (`.env`, `secrets/`) by scanning added lines in code diffs
for embedded credentials, private keys, and provider tokens. Zero external dependencies.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from typing import Dict, List, Sequence, Tuple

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


def is_placeholder(line: str) -> bool:
    upper = line.upper()
    return any(tok in upper for tok in PLACEHOLDER_MARKERS)


def scan_diff_text(diff_text: str) -> List[str]:
    findings: List[str] = []
    current_file = ""
    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            current_file = ""
            continue
        if line.startswith("+++ b/"):
            current_file = line[6:].strip()
            continue
        if not line.startswith("+") or line.startswith("+++"):
            continue
        content = line[1:]
        if is_placeholder(content):
            continue
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(content):
                findings.append(f"[SECRET İÇERİĞİ · {label}] {current_file or '<unknown>'}: hassas anahtar/token deseni tespit edildi.")
                break
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan added git diff lines for embedded secrets.")
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--cwd", default=None)
    args = parser.parse_args()

    diff_text = subprocess.check_output(
        ["git", "diff", "--no-renames", "-U0", f"{args.base}...{args.head}"],
        text=True,
        errors="replace",
        cwd=args.cwd,
    )
    findings = scan_diff_text(diff_text)
    if not findings:
        print("Secret İçerik Taraması: TEMİZ (eklenen satırlarda gömülü anahtar/token yok).")
        return 0

    print("Secret İçerik Taraması: İHLAL TESPİT EDİLDİ!")
    for item in findings:
        print(f"- {item}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
