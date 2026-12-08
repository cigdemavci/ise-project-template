#!/usr/bin/env python3
"""Deterministic CI gate for Defeater D5: MCP Server Allowlist & Schema Hash Lock.

Protects against MCP tool poisoning and post-approval "rug pull" mutations
(Guide Section 1 p.5, Section 7 Defeater D5 p.13) by verifying that every
declared MCP server in repository config files (`.mcp.json`, `mcp_config.json`,
`.cursor/mcp.json`, `.vscode/mcp.json`) is listed in `docs/policy/approved-mcp-servers.json`
and matches its pinned canonical SHA-256 hash.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
from typing import Any, Dict, List

DEFAULT_MCP_CONFIG_CANDIDATES = (
    ".mcp.json",
    "mcp_config.json",
    ".cursor/mcp.json",
    ".vscode/mcp.json",
)
DEFAULT_POLICY_PATH = "docs/policy/approved-mcp-servers.json"


def canonical_sha256(obj: Any) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def extract_servers(doc: Any) -> Dict[str, Any]:
    if not isinstance(doc, dict):
        return {}
    for key in ("mcpServers", "servers"):
        val = doc.get(key)
        if isinstance(val, dict):
            return val
    return {}


def verify_mcp_configs(
    repo_root: pathlib.Path,
    policy_path: pathlib.Path,
    candidates: tuple[str, ...] = DEFAULT_MCP_CONFIG_CANDIDATES,
) -> Dict[str, Any]:
    violations: List[str] = []
    checked_files: List[str] = []
    checked_servers: List[str] = []

    if not policy_path.is_file():
        return {
            "ok": False,
            "checked_files": [],
            "checked_servers": [],
            "violations": [
                f"[D5 POLİTİKA EKSİK] Onaylı MCP kayıt dosyası bulunamadı: {policy_path}"
            ],
        }

    try:
        policy_doc = json.loads(policy_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {
            "ok": False,
            "checked_files": [],
            "checked_servers": [],
            "violations": [f"[D5 POLİTİKA HATASI] {policy_path} okunamadı: {exc}"],
        }

    approved = policy_doc.get("approved_servers", {})
    if not isinstance(approved, dict):
        return {
            "ok": False,
            "checked_files": [],
            "checked_servers": [],
            "violations": [f"[D5 POLİTİKA HATASI] {policy_path} içinde 'approved_servers' sözlüğü yok."],
        }

    for rel in candidates:
        cfg_path = repo_root / rel
        if not cfg_path.is_file():
            continue
        checked_files.append(rel)
        try:
            doc = json.loads(cfg_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            violations.append(f"[D5 GEÇERSİZ JSON] {rel} ayrıştırılamadı (fail-closed): {exc}")
            continue

        servers = extract_servers(doc)
        for name, cfg in servers.items():
            checked_servers.append(f"{rel}:{name}")
            if name not in approved:
                violations.append(
                    f"[D5 ONAYSIZ MCP] '{name}' ({rel}) onaylı listede ({policy_path.name}) yok."
                )
                continue

            entry = approved[name]
            expected_hash = str(entry.get("sha256", "")).strip().lower()
            actual_hash = canonical_sha256(cfg)
            if not expected_hash:
                violations.append(
                    f"[D5 HASH EKSİK] '{name}' için onaylı kayıtta 'sha256' sabitlenmemiş."
                )
            elif actual_hash != expected_hash:
                violations.append(
                    f"[D5 RUG-PULL / ŞEMA DEĞİŞİMİ] '{name}' ({rel}) tanımı onaylı hash ile "
                    f"uyuşmuyor (beklenen={expected_hash[:12]}..., bulunan={actual_hash[:12]}...)."
                )

    return {
        "ok": len(violations) == 0,
        "checked_files": checked_files,
        "checked_servers": checked_servers,
        "violations": violations,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify MCP server allowlist and schema SHA-256 lock (Defeater D5).")
    parser.add_argument("--root", default=".", help="Repository root directory")
    parser.add_argument("--policy", default=DEFAULT_POLICY_PATH, help="Approved MCP servers JSON path")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    repo_root = pathlib.Path(args.root).resolve()
    policy_path = pathlib.Path(args.policy)
    if not policy_path.is_absolute():
        policy_path = repo_root / policy_path

    res = verify_mcp_configs(repo_root, policy_path)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        if res["ok"]:
            print(
                f"D5 MCP Şema & İzin Listesi Kilidi: TEMİZ "
                f"({len(res['checked_files'])} dosya, {len(res['checked_servers'])} sunucu doğrulandı)."
            )
        else:
            print("D5 MCP Şema & İzin Listesi Kilidi: İHLAL TESPİT EDİLDİ!")
            for v in res["violations"]:
                print(f"  - {v}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
