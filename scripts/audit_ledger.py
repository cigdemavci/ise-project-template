#!/usr/bin/env python3
"""Audit ledger for scheduled audits (SPEC-005).

Every scheduled audit run appends one comment to a single, fixed-title
"Denetim Kaydı" issue, whatever the result, so a clean week leaves evidence
beyond the 90-day Actions log. The module also holds the small decisions the
audit workflows used to make in shell:

  record          append a ledger entry (L1)
  drift-followup  ask a human, once, to close the drift issue after a clean week (L2)
  upsert-issue    open an issue by exact title, or comment on the open one
  close-issue     close the open issue with that title, with a comment
  setup-action    print fail / upsert / close / none for check_setup.py --json (L3)

GitHub I/O goes through the `gh` CLI (present on GitHub-hosted runners, uses GH_TOKEN).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import subprocess
import sys
from typing import Any, Dict, List, Optional

LEDGER_TITLE = "🗂️ Denetim Kaydı (Audit Ledger)"
DRIFT_TITLE = "⚠️ Kümülatif AI Sürüklenmesi — Zorunlu Mimari İnceleme"
DRIFT_CLEAN_MARKER = "<!-- ise-drift-clean-followup -->"
STATUS_ICONS = {"ok": "✅", "warn": "⚠️", "fail": "❌", "skip": "➖"}
_MARKER_RE = re.compile(r"<!-- ise-audit-ledger audit=(\S+) status=(\S+) date=(\S+) -->")


# ---------------------------------------------------------------- pure logic
def truncate_summary(text: str, max_lines: int = 20) -> str:
    lines = text.strip().splitlines()
    if len(lines) <= max_lines:
        return text.strip()
    rest = len(lines) - max_lines
    return "\n".join(lines[:max_lines] + [f"_… {rest} satır daha (tamamı run özetinde)._"])


def ledger_entry(audit: str, status: str, summary: str, run_url: str, date: str) -> str:
    if status not in STATUS_ICONS:
        raise ValueError(f"Bilinmeyen durum: {status!r} (beklenen: {', '.join(STATUS_ICONS)})")
    return (
        f"<!-- ise-audit-ledger audit={audit} status={status} date={date} -->\n"
        f"### {STATUS_ICONS[status]} `{audit}` · {date} · {status}\n\n"
        f"{summary.strip() or '_Özet yok._'}\n\n"
        f"[Run kaydı]({run_url})"
    )


def parse_entries(comment_bodies: List[str]) -> List[Dict[str, str]]:
    entries = []
    for body in comment_bodies:
        m = _MARKER_RE.search(body or "")
        if m:
            entries.append({"audit": m.group(1), "status": m.group(2), "date": m.group(3)})
    return entries


def drift_followup_body(run_url: str) -> str:
    return (
        f"{DRIFT_CLEAN_MARKER}\n"
        "ℹ️ Son ölçümde hiçbir modül %35 eşiğini aşmadı. Bu, istenen mimari incelemenin "
        "yapıldığı anlamına gelmez.\n\n"
        "Lütfen bir insan inceleyici, incelemenin sonucunu (kararlar, ADR bağlantısı veya "
        "“gerek yok” gerekçesi) buraya yazıp issue'yu kapatsın.\n\n"
        f"[Run kaydı]({run_url})"
    )


def drift_followup_needed(flagged: int, comment_bodies: List[str]) -> bool:
    """Post once per clean streak: not if the latest comment is already our follow-up."""
    if flagged != 0:
        return False
    return not comment_bodies or DRIFT_CLEAN_MARKER not in comment_bodies[-1]


def setup_issue_action(findings: List[Dict[str, Any]], existing: bool) -> str:
    levels = {f.get("level") for f in findings}
    if "error" in levels:
        return "fail"
    if levels:
        return "upsert"
    return "close" if existing else "none"


# ---------------------------------------------------------------- GitHub I/O
def _gh(args: List[str], stdin: Optional[str] = None) -> str:
    return subprocess.run(["gh", *args], input=stdin, capture_output=True, text=True, check=True).stdout


def _gh_json(path: str) -> List[Any]:
    out = _gh(["api", "--paginate", "--slurp", path])
    pages = json.loads(out or "[]")
    return [item for page in pages for item in page]


def find_open_issue(repo: str, title: str) -> Optional[int]:
    for issue in _gh_json(f"repos/{repo}/issues?state=open&per_page=100"):
        if "pull_request" not in issue and issue.get("title") == title:
            return int(issue["number"])
    return None


def issue_comments(repo: str, number: int) -> List[str]:
    return [c.get("body") or "" for c in _gh_json(f"repos/{repo}/issues/{number}/comments?per_page=100")]


def comment(repo: str, number: int, body: str) -> None:
    _gh(["api", "-X", "POST", f"repos/{repo}/issues/{number}/comments", "-F", "body=@-"], stdin=body)


def create_issue(repo: str, title: str, body: str) -> int:
    out = _gh(["api", "-X", "POST", f"repos/{repo}/issues", "-f", f"title={title}", "-F", "body=@-"], stdin=body)
    return int(json.loads(out)["number"])


def upsert_issue(repo: str, title: str, body: str) -> int:
    number = find_open_issue(repo, title)
    if number is None:
        return create_issue(repo, title, body)
    comment(repo, number, body)
    return number


def close_issue(repo: str, title: str, body: str) -> Optional[int]:
    number = find_open_issue(repo, title)
    if number is not None:
        comment(repo, number, body)
        _gh(["api", "-X", "PATCH", f"repos/{repo}/issues/{number}", "-f", "state=closed"])
    return number


LEDGER_INTRO = (
    "Bu issue zamanlanmış denetimlerin kalıcı kaydıdır (SPEC-005). Her denetim koşusu, "
    "sonucu ne olursa olsun buraya bir yorum ekler. Lütfen kapatmayın; kapatılırsa bir "
    "sonraki koşu yenisini açar."
)


def record(repo: str, audit: str, status: str, summary: str, run_url: str, date: str) -> int:
    entry = ledger_entry(audit, status, summary, run_url, date)
    number = find_open_issue(repo, LEDGER_TITLE)
    if number is None:
        number = create_issue(repo, LEDGER_TITLE, LEDGER_INTRO)
    comment(repo, number, entry)
    return number


# ---------------------------------------------------------------- CLI
def _read(path: Optional[str]) -> str:
    if not path:
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit ledger for scheduled audits (SPEC-005).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("record")
    p.add_argument("--repo", required=True)
    p.add_argument("--audit", required=True)
    p.add_argument("--status", required=True, choices=sorted(STATUS_ICONS))
    p.add_argument("--summary-file")
    p.add_argument("--max-lines", type=int, default=20)
    p.add_argument("--run-url", required=True)
    p.add_argument("--date", default=_dt.datetime.now(_dt.timezone.utc).date().isoformat())

    p = sub.add_parser("drift-followup")
    p.add_argument("--repo", required=True)
    p.add_argument("--flagged", type=int, required=True)
    p.add_argument("--run-url", required=True)

    for name in ("upsert-issue", "close-issue"):
        p = sub.add_parser(name)
        p.add_argument("--repo", required=True)
        p.add_argument("--title", required=True)
        p.add_argument("--body-file", required=True)

    p = sub.add_parser("setup-action")
    p.add_argument("--repo", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--setup-json", required=True)

    args = parser.parse_args()

    if args.cmd == "record":
        summary = truncate_summary(_read(args.summary_file), args.max_lines)
        number = record(args.repo, args.audit, args.status, summary, args.run_url, args.date)
        print(f"Denetim kaydı: #{number} ({args.audit}: {args.status})")
    elif args.cmd == "drift-followup":
        number = find_open_issue(args.repo, DRIFT_TITLE)
        if number is None:
            print("Açık sürüklenme issue'su yok; takip gerekmiyor.")
        elif drift_followup_needed(args.flagged, issue_comments(args.repo, number)):
            comment(args.repo, number, drift_followup_body(args.run_url))
            print(f"#{number}: insan incelemesi için takip yorumu eklendi.")
        else:
            print(f"#{number}: takip gerekmiyor (eşik aşıldı veya takip zaten yazıldı).")
    elif args.cmd == "upsert-issue":
        print(f"#{upsert_issue(args.repo, args.title, _read(args.body_file))}")
    elif args.cmd == "close-issue":
        number = close_issue(args.repo, args.title, _read(args.body_file))
        print(f"#{number} kapatıldı." if number else "Kapatılacak açık issue yok.")
    elif args.cmd == "setup-action":
        with open(args.setup_json, encoding="utf-8") as f:
            findings = json.load(f).get("findings", [])
        print(setup_issue_action(findings, find_open_issue(args.repo, args.title) is not None))
    return 0


if __name__ == "__main__":
    sys.exit(main())
