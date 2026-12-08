#!/usr/bin/env python3
"""Fail-closed Claude Code PreToolUse hook for Bash (SPEC-001 K5, Ek C).

The Edit/Write hook (protect-tests.sh) does not see shell commands, so
`sed -i ... tests/contract/...` or `cat .env` slipped through locally. This hook
applies the same shell rules as the Antigravity guard (`inspect_shell_command`
in .agents/hooks/guard_pre_tool.py) so both tools share one policy.

Exit 2 = block (reason on stderr, shown to Claude). Unreadable input = block.
Local convenience only: the binding decision stays in CI (test-diff lock).
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys


def _load_policy():
    root = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    path = os.path.join(root, ".agents", "hooks", "guard_pre_tool.py")
    spec = importlib.util.spec_from_file_location("ise_guard_pre_tool", path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def block(reason: str) -> None:
    sys.stderr.write(reason + "\n")
    sys.exit(2)


def main() -> None:
    try:
        data = json.load(sys.stdin)
        command = (data.get("tool_input") or {}).get("command")
    except Exception as exc:  # noqa: BLE001 - any parse failure must block
        block(f"Hook girdisi okunamadı; komut engellendi (fail-closed): {exc}")
    if not isinstance(command, str) or not command.strip():
        block("Komut okunamadı; işlem engellendi (fail-closed).")
    try:
        policy = _load_policy()
    except Exception as exc:  # noqa: BLE001
        block(f"Ortak politika modülü yüklenemedi; komut engellendi (fail-closed): {exc}")
    reason = policy.inspect_shell_command(command)
    if reason:
        block(reason)
    sys.exit(0)


if __name__ == "__main__":
    main()
