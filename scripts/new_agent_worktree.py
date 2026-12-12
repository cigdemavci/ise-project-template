#!/usr/bin/env python3
"""Create an isolated git worktree for one AI agent (SPEC-002 S3, SCM-01 / SCM-07).

The agent gets its own branch and working directory. Its commit identity
(user.name / user.email) is written with `git config --worktree`, so it applies
to that worktree only:

- the main checkout keeps the owner's identity;
- the user's global config (~/.gitconfig) is never written;
- signing is switched off in the worktree (`commit.gpgsign=false`,
  `tag.gpgsign=false`) so the owner's global signing config is not inherited and
  agent commits are never signed with the owner's key; no signing key is set.
  A signature proves which key made a commit, not that a human approved it (SCM-02).
  Limit: an agent process that can reach the owner's ssh-agent/gpg-agent can still
  run `git commit -S`; run agents without access to the owner's key agent.

Refuses protected branches (main, master), an existing branch and an existing
path. The e-mail must be given explicitly; it is never guessed.

Example:
    python3 scripts/new_agent_worktree.py --agent claude \\
        --email agent-noreply@example.invalid --branch claude/issue-12
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from typing import List, Optional

PROTECTED = {"main", "master"}
AGENT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


def _git(cwd: str, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=check)


def fail(msg: str) -> int:
    print(f"HATA: {msg}", file=sys.stderr)
    return 2


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Ajan için kimliği yalıtılmış git worktree oluşturur (SCM-01/07).")
    ap.add_argument("--agent", required=True, help="Ajan adı (harf, rakam, . _ -).")
    ap.add_argument("--email", required=True, help="Ajanın commit e-postası (açıkça verilmeli).")
    ap.add_argument("--branch", required=True, help="Yeni dal adı; var olmamalı, main/master olamaz.")
    ap.add_argument("--base", default="HEAD", help="Dalın başlayacağı revizyon (varsayılan HEAD).")
    ap.add_argument("--path", default=None, help="Worktree klasörü (varsayılan ../<depo>-wt-<ajan>).")
    ap.add_argument("--cwd", default=".", help="Ana depo klasörü.")
    args = ap.parse_args(argv)

    top = _git(args.cwd, "rev-parse", "--show-toplevel", check=False)
    if top.returncode != 0:
        return fail("--cwd bir git deposu değil.")
    root = top.stdout.strip()

    if not AGENT_RE.match(args.agent):
        return fail(f"geçersiz ajan adı: {args.agent!r}")
    if "@" not in args.email or any(c.isspace() for c in args.email):
        return fail(f"geçersiz e-posta: {args.email!r}")

    branch = args.branch.strip()
    if branch in PROTECTED:
        return fail(f"korunan dala worktree açılmaz: {branch}")
    if _git(root, "check-ref-format", "--branch", branch, check=False).returncode != 0:
        return fail(f"geçersiz dal adı: {branch}")
    if _git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}", check=False).returncode == 0:
        return fail(f"dal zaten var: {branch} (her görev için yeni dal açın)")

    path = args.path or os.path.join(os.path.dirname(root), f"{os.path.basename(root)}-wt-{args.agent}")
    path = os.path.abspath(path)
    if os.path.exists(path):
        return fail(f"klasör zaten var: {path}")

    # Per-worktree config: repository-local switch, never --global.
    _git(root, "config", "--local", "extensions.worktreeConfig", "true")

    add = _git(root, "worktree", "add", "-b", branch, path, args.base, check=False)
    if add.returncode != 0:
        return fail(f"git worktree add başarısız: {add.stderr.strip()}")

    try:
        _git(path, "config", "--worktree", "user.name", f"{args.agent} (agent)")
        _git(path, "config", "--worktree", "user.email", args.email)
        _git(path, "config", "--worktree", "commit.gpgsign", "false")
        _git(path, "config", "--worktree", "tag.gpgsign", "false")
    except subprocess.CalledProcessError as exc:
        _git(root, "worktree", "remove", "--force", path, check=False)
        _git(root, "branch", "-D", branch, check=False)
        return fail(f"worktree kimliği yazılamadı, worktree geri alındı: {exc.stderr.strip()}")

    print("Ajan worktree'si hazır (SCM-01/07):")
    print(f"- Klasör: {path}")
    print(f"- Dal: {branch} (başlangıç: {args.base})")
    print(f"- Kimlik (yalnız bu worktree): {args.agent} (agent) <{args.email}>")
    print("- Genel ~/.gitconfig değiştirilmedi; bu worktree'de imzalama kapalı (sahibin anahtarı kullanılmaz).")
    print(f"- İş bitince: git worktree remove {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
