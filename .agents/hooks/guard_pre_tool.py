#!/usr/bin/env python3
"""Fail-closed Antigravity PreToolUse guard for locked tests and secret files.

Implements the Google Antigravity hooks.json PreToolUse JSON stdin/stdout contract:
- Blocks file writes to locked test directories (tests/contract, tests/regression, tests/negative).
- Blocks file reads targeting .env, .env.*, or secrets/**.
- Fails closed (returns decision="deny") if stdin JSON or target path cannot be parsed.
"""

from __future__ import annotations

import json
import os
import posixpath
import re
import sys


LOCKED_TEST_MARKERS = (
    "/tests/contract/",
    "/tests/regression/",
    "/tests/negative/",
)

WRITE_TOOLS = {
    "write_to_file",
    "replace_file_content",
    "multi_replace_file_content",
}

SHELL_LOCKED_PATH_RE = re.compile(r"(^|[\s'\"/])tests/(contract|regression|negative)(/|\b)")
SHELL_MUTATE_RE = re.compile(r"\b(sed|rm|mv|cp|tee|truncate|perl|awk|python3?|bash|sh)\b|>{1,2}")
SHELL_SECRET_RE = re.compile(r"(^|[\s'\"/=])(\.env(\.[A-Za-z0-9_.-]+)?|secrets/[^\s'\"]*)(\s|$|['\"])")
SHELL_CHAIN_RE = re.compile(r"(&&|\|\||[;|\n`]|(\$\())")


def emit(decision: str, reason: str = "") -> None:
    payload = {"decision": decision}
    if reason:
        payload["reason"] = reason
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.exit(0)


def normalize_path(raw_path: str, workspace_root: str) -> str:
    cleaned = raw_path.replace("\\", "/")
    if not cleaned.startswith("/"):
        base = (workspace_root or os.getcwd()).replace("\\", "/")
        cleaned = posixpath.join(base, cleaned)
    return posixpath.normpath(cleaned)


def is_secret_path(norm_path: str) -> bool:
    parts = [p for p in norm_path.split("/") if p]
    if not parts:
        return False
    basename = parts[-1]
    if basename == ".env" or basename.startswith(".env."):
        return True
    if "secrets" in parts:
        return True
    return False


def is_locked_test_path(norm_path: str) -> bool:
    check = norm_path + "/"
    return any(marker in check for marker in LOCKED_TEST_MARKERS)


def inspect_shell_command(cmd: str) -> str | None:
    """Fast local convenience guard for run_command (CI test-diff lock & OS sandbox remain binding)."""
    if SHELL_SECRET_RE.search(cmd):
        return "Komut .env veya secrets/ yoluna erişiyor; yerel hook ile engellendi (B1)."
    if SHELL_LOCKED_PATH_RE.search(cmd) and SHELL_MUTATE_RE.search(cmd):
        # Never allow-list commands containing shell chaining, pipes, subshells, or redirection
        if not SHELL_CHAIN_RE.search(cmd) and ">" not in cmd:
            stripped = cmd.strip()
            if re.match(r"^(python3?\s+-m\s+(unittest|pytest)\b|pytest\b)", stripped):
                return None
        return "Komut kilitli test dizinine yazma/değiştirme girişimi içeriyor; yerel hook ile engellendi (B2)."
    return None


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception as exc:
        emit("deny", f"Hook girdisi okunamadı (fail-closed): {exc}")

    tool_call = data.get("toolCall") or {}
    tool_name = tool_call.get("name", "")
    args = tool_call.get("args") or {}
    workspaces = data.get("workspacePaths") or []
    workspace_root = workspaces[0] if workspaces else os.getcwd()

    if tool_name in WRITE_TOOLS:
        target = args.get("TargetFile") or args.get("targetFile") or ""
        if not target:
            emit("deny", "TargetFile okunamadı; kilitli test kontrolü fail-closed olarak engellendi.")
        norm = normalize_path(target, workspace_root)
        if is_locked_test_path(norm):
            emit(
                "deny",
                f"Kilitli test dizini: {norm}. Değişiklik için ayrı insan onayı gerekir (AGENTS.md / B2).",
            )
        emit("allow")

    if tool_name == "view_file":
        target = args.get("AbsolutePath") or args.get("absolutePath") or ""
        if not target:
            emit("deny", "AbsolutePath okunamadı; secret kontrolü fail-closed olarak engellendi.")
        norm = normalize_path(target, workspace_root)
        if is_secret_path(norm):
            emit(
                "deny",
                f"Gizli dosya okuma yasağı: {norm}. Agent ortamında .env ve secrets/** okunamaz (B1).",
            )
        emit("allow")

    if tool_name == "run_command":
        cmd = args.get("CommandLine") or args.get("commandLine") or ""
        if not isinstance(cmd, str) or not cmd.strip():
            emit("deny", "CommandLine okunamadı; fail-closed olarak engellendi.")
        reason = inspect_shell_command(cmd)
        if reason:
            emit("deny", reason)
        emit("allow")

    emit("allow")


if __name__ == "__main__":
    main()
