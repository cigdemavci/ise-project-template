#!/usr/bin/env python3
"""Fail-closed Antigravity PreToolUse guard for locked tests and secret files.

Implements the Google Antigravity hooks.json PreToolUse JSON stdin/stdout contract:
- Blocks file writes to locked test directories (tests/contract, tests/regression, tests/negative).
- Blocks file reads targeting .env, .env.*, or secrets/**.
- Fails closed (returns decision="deny") if stdin JSON or target path cannot be parsed.
"""

import json
import os
import posixpath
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

    emit("allow")


if __name__ == "__main__":
    main()
