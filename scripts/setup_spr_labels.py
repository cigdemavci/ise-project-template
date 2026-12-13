#!/usr/bin/env python3
"""Idempotently provision native GitHub SPR labels from .github/spr-labels.json (SPEC-004)."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Sequence

REPO_SLUG_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
HEX_COLOR_RE = re.compile(r"^[0-9a-fA-F]{6}$")
DEFAULT_LABELS_FILE = Path(__file__).resolve().parents[1] / ".github" / "spr-labels.json"


def validate_repo_slug(repo: str) -> str:
    cleaned = repo.strip()
    if not REPO_SLUG_RE.match(cleaned):
        raise ValueError(f"Geçersiz GitHub depo adı (owner/repo bekleniyor): {repo!r}")
    return cleaned


def load_labels(labels_path: Path) -> List[Dict[str, str]]:
    if not labels_path.is_file():
        raise FileNotFoundError(f"Etiket tanım dosyası bulunamadı: {labels_path}")
    raw = json.loads(labels_path.read_text(encoding="utf-8"))
    if not isinstance(raw, list) or not raw:
        raise ValueError("Etiket tanım dosyası boş olmayan bir JSON listesi olmalıdır.")
    validated: List[Dict[str, str]] = []
    seen = set()
    for item in raw:
        name = str(item["name"]).strip()
        color = str(item["color"]).strip()
        description = str(item["description"]).strip()
        if not name or name in seen:
            raise ValueError(f"Geçersiz veya mükerrer etiket adı: {name!r}")
        if not HEX_COLOR_RE.match(color):
            raise ValueError(f"Geçersiz 6 haneli hex renk kodu ({name}): {color!r}")
        seen.add(name)
        validated.append({"name": name, "color": color, "description": description})
    return validated


def build_gh_label_commands(repo: str, labels: Sequence[Dict[str, str]]) -> List[List[str]]:
    slug = validate_repo_slug(repo)
    return [
        [
            "gh",
            "label",
            "create",
            item["name"],
            "--color",
            item["color"],
            "--description",
            item["description"],
            "--force",
            "-R",
            slug,
        ]
        for item in labels
    ]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create or update native GitHub SPR labels via gh CLI.")
    parser.add_argument("--repo", action="append", required=True, help="Target repo in owner/name format (repeatable)")
    parser.add_argument("--labels-file", type=Path, default=DEFAULT_LABELS_FILE, help="Path to spr-labels.json")
    parser.add_argument("--dry-run", action="store_true", help="Print gh commands without executing them")
    args = parser.parse_args(argv)

    try:
        labels = load_labels(args.labels_file)
        all_commands: List[List[str]] = []
        for repo in args.repo:
            all_commands.extend(build_gh_label_commands(repo, labels))
    except (FileNotFoundError, KeyError, ValueError, json.JSONDecodeError) as exc:
        print(f"HATA: {exc}", file=sys.stderr)
        return 2

    for cmd in all_commands:
        if args.dry_run:
            print(" ".join(cmd))
            continue
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"HATA ({' '.join(cmd)}): {proc.stderr.strip()}", file=sys.stderr)
            return proc.returncode
        print(proc.stdout.strip() or f"OK: {cmd[3]} -> {cmd[-1]}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
