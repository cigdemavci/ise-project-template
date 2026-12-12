#!/usr/bin/env python3
"""Append-only log integrity gate (SPEC-002 S2, SCM-03).

A log such as `docs/process/agent-log.md` is a sequence of entries, each
starting with a heading that carries a unique ID (default `## LOG-0001`).
Between the base and the head revision:

- the text before the first entry must not change;
- every base entry must still be present, unchanged, in the same position;
- new entries may only be added after the last base entry;
- no ID may occur twice;
- the file must not be deleted.

A file that does not exist in base is only checked for duplicate IDs.
Trailing whitespace at the end of an entry is ignored, so appending a new
entry after a file that lacked a final newline is not reported as an edit.

Independent-review fixes: the default pattern also accepts project-prefixed IDs
(`AIOS-LOG-0001`), and an unresolvable --base/--head revision is KANITSIZ (exit 2)
instead of being read as "file absent in base".
Zero dependencies; reads revisions through `git show`.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Optional, Tuple

DEFAULT_PATTERN = r"^## ((?:[A-Z][A-Z0-9]*-)*LOG-\d+)\b"


def split_entries(text: str, pattern: str = DEFAULT_PATTERN) -> Tuple[str, List[Tuple[str, str]]]:
    """Return (intro, [(entry_id, entry_text), ...])."""
    rx = re.compile(pattern, re.MULTILINE)
    matches = list(rx.finditer(text))
    if not matches:
        return text, []
    intro = text[: matches[0].start()]
    entries: List[Tuple[str, str]] = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        entries.append((m.group(1), text[m.start():end]))
    return intro, entries


def check_log(base: Optional[str], head: Optional[str], pattern: str = DEFAULT_PATTERN) -> List[str]:
    """Return human-readable violations; empty list means the change is append-only."""
    violations: List[str] = []
    if head is None:
        if base is not None:
            violations.append("Kayıt dosyası silinmiş.")
        return violations

    head_intro, head_entries = split_entries(head, pattern)
    seen: set = set()
    for eid, _ in head_entries:
        if eid in seen:
            violations.append(f"{eid}: aynı kimlik birden fazla kez kullanılmış.")
        seen.add(eid)

    if base is None:
        return violations

    base_intro, base_entries = split_entries(base, pattern)
    if base_intro.rstrip() != head_intro.rstrip():
        violations.append("İlk kayıttan önceki giriş bölümü değiştirilmiş.")

    for i, (bid, btext) in enumerate(base_entries):
        if i >= len(head_entries):
            violations.append(f"{bid}: kayıt silinmiş.")
            continue
        hid, htext = head_entries[i]
        if hid != bid:
            where = "silinmiş" if bid not in seen else "yeri değişmiş"
            violations.append(
                f"{bid}: {i + 1}. sırada beklenirken yerinde {hid} var "
                f"({bid} {where}; ya da araya kayıt eklenmiş)."
            )
            break  # later positions are all shifted; one clear message is enough
        if htext.rstrip() != btext.rstrip():
            violations.append(f"{bid}: geçmiş kaydın metni değiştirilmiş.")
    return violations


def _rev_ok(cwd: str, rev: str) -> bool:
    res = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"], cwd=cwd, capture_output=True, text=True
    )
    return res.returncode == 0


def _read_rev(cwd: str, rev: str, path: str) -> Optional[str]:
    """File text at a verified revision; None only if the path does not exist there."""
    exists = subprocess.run(["git", "cat-file", "-e", f"{rev}:{path}"], cwd=cwd, capture_output=True)
    if exists.returncode != 0:
        return None
    res = subprocess.run(
        ["git", "show", f"{rev}:{path}"], cwd=cwd, capture_output=True, text=True, encoding="utf-8"
    )
    if res.returncode != 0:
        raise RuntimeError(f"`{rev}:{path}` okunamadı: {res.stderr.strip()}")
    return res.stdout


def _read_worktree(cwd: str, path: str) -> Optional[str]:
    p = Path(cwd) / path
    return p.read_text(encoding="utf-8") if p.is_file() else None


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Append-only log integrity gate (SCM-03).")
    parser.add_argument("--base", required=True, help="Base revision (e.g. PR base SHA).")
    parser.add_argument("--head", default=None, help="Head revision; omitted = working tree.")
    parser.add_argument("--cwd", default=".")
    parser.add_argument("--pattern", default=DEFAULT_PATTERN, help="Entry heading regex with one ID group.")
    parser.add_argument("files", nargs="+", help="Log files, repository-relative.")
    args = parser.parse_args(argv)

    failed = False
    print("Yalnız Sona Eklenen Kayıt Denetimi (SCM-03)")
    for label, rev in (("--base", args.base), ("--head", args.head)):
        if rev is not None and not _rev_ok(args.cwd, rev):
            print(
                f"KANITSIZ: {label} `{rev}` geçerli bir commit değil (sığ klon veya yanlış revizyon?). "
                "Geçmiş kayıtlar denetlenemedi; sonuç geçti sayılmaz."
            )
            return 2
    for path in args.files:
        try:
            base = _read_rev(args.cwd, args.base, path)
            head = _read_rev(args.cwd, args.head, path) if args.head else _read_worktree(args.cwd, path)
        except RuntimeError as exc:
            print(f"KANITSIZ: {exc}")
            return 2
        problems = check_log(base, head, args.pattern)
        if problems:
            failed = True
            print(f"- İHLAL `{path}`:")
            for p in problems:
                print(f"  - {p}")
        elif base is None and head is None:
            print(f"- Bilgi `{path}`: dosya base'de de head'de de yok.")
        else:
            print(f"- TEMİZ `{path}`")
    if failed:
        print("Geçmiş kayıtlar değiştirilemez; düzeltme yeni bir kayıtla yapılır.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
