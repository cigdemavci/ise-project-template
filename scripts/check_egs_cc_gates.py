#!/usr/bin/env python3
"""EGS-CC / ECSS Domain Assurance Gates (pure Python 3 stdlib, zero external deps).

Implements 4 domain-specific checks for space ground systems (EGS-CC & NOS3/cFS/YAMCS):
  1. ECSS Criticality Classification (CAT_A / CAT_B / CAT_C / CAT_D) + Cat-A agent commit block.
  2. EGS-CC Strict Layered Architecture AST Check (`egs_app -> egs_adaptation -> egs_core -> egs_infra`).
  3. Core Service Contract Backward-Compatibility Check (`src/egs_core/services/*.py`).
  4. Telecommand Procedure Formal Pre/Post-Condition, Simulator Dry-Run & Operator Audit Gate (`procedures/`).
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import subprocess
import sys
from typing import Dict, List, Sequence, Set, Tuple

CATEGORY_ORDER = {"CAT_D": 0, "CAT_C": 1, "CAT_B": 2, "CAT_A": 3}

CATEGORY_PREFIXES: Sequence[Tuple[str, str]] = (
    ("src/flight_safety/", "CAT_A"),
    ("src/critical_fdir/", "CAT_A"),
    ("src/egs_core/", "CAT_B"),
    ("data/tmtc/", "CAT_B"),
    ("mib/", "CAT_B"),
    ("xtce/", "CAT_B"),
    ("procedures/", "CAT_B"),
    ("src/egs_adaptation/", "CAT_C"),
    ("src/egs_app/", "CAT_C"),
    ("src/egs_infra/", "CAT_C"),
    ("docs/", "CAT_D"),
    ("ui/", "CAT_D"),
    ("tools/offline/", "CAT_D"),
)

# Strict EGS-CC downward adjacent layer imports
ALLOWED_LAYER_IMPORTS: Dict[str, Set[str]] = {
    "egs_app": {"egs_app", "egs_adaptation"},
    "egs_adaptation": {"egs_adaptation", "egs_core"},
    "egs_core": {"egs_core", "egs_infra"},
    "egs_infra": {"egs_infra"},
}

EGS_LAYERS = set(ALLOWED_LAYER_IMPORTS.keys())

REQUIRED_PROCEDURE_FIELDS = (
    ("PRECONDITIONS", re.compile(r"(?im)^\s*(?:#\s*)?PRECONDITIONS\s*:\s*\S+")),
    ("POSTCONDITIONS", re.compile(r"(?im)^\s*(?:#\s*)?POSTCONDITIONS\s*:\s*\S+")),
    ("SIMULATOR_DRY_RUN", re.compile(r"(?im)^\s*(?:#\s*)?SIMULATOR_DRY_RUN\s*:\s*PASS\b")),
    ("OPERATOR_APPROVAL", re.compile(r"(?im)^\s*(?:#\s*)?OPERATOR_APPROVAL\s*:\s*(?!PENDING\b|NONE\b)\S+")),
)


def normalize_path(path: str) -> str:
    p = path.strip().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    return p


def classify_ecss_category(changed_files: Sequence[str]) -> Dict[str, object]:
    """Max-criticality ECSS category rule (ECSS-Q-ST-80C: highest critical function governs)."""
    cat = "CAT_D"
    reasons: List[str] = []
    for raw in changed_files:
        p = normalize_path(raw)
        matched = False
        for prefix, target_cat in CATEGORY_PREFIXES:
            if p.startswith(prefix):
                if CATEGORY_ORDER[target_cat] > CATEGORY_ORDER[cat]:
                    cat = target_cat
                reasons.append(f"[{target_cat}] {p}")
                matched = True
                break
        if not matched and p.startswith("src/"):
            if CATEGORY_ORDER["CAT_C"] > CATEGORY_ORDER[cat]:
                cat = "CAT_C"
            reasons.append(f"[CAT_C · varsayılan src] {p}")
    return {"ecss_category": cat, "reasons": reasons}


def detect_layer(file_path: str) -> str | None:
    parts = normalize_path(file_path).split("/")
    for part in parts:
        if part in EGS_LAYERS:
            return part
    return None


def check_layer_violations(file_path: str, source_code: str) -> List[str]:
    """Check Python AST imports for EGS-CC layer skipping or upward dependencies."""
    src_layer = detect_layer(file_path)
    if not src_layer:
        return []
    allowed = ALLOWED_LAYER_IMPORTS[src_layer]
    try:
        tree = ast.parse(source_code)
    except SyntaxError as exc:
        return [f"[KATMAN AST HATASI] {file_path}: sözdizimi hatası ({exc})"]

    violations: List[str] = []
    for node in ast.walk(tree):
        imported_modules: List[str] = []
        if isinstance(node, ast.Import):
            imported_modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported_modules = [node.module]
        for mod in imported_modules:
            for seg in mod.split("."):
                if seg in EGS_LAYERS and seg not in allowed:
                    violations.append(
                        f"[EGS-CC KATMAN İHLALİ] {file_path} ({src_layer}) -> '{mod}' ({seg}) import edilemez! "
                        f"İzin verilen katmanlar: {sorted(allowed)}."
                    )
    return violations


def extract_public_signatures(source_code: str) -> Dict[str, Tuple[List[str], int]]:
    """Return {func_name: ([all_arg_names], required_positional_count)} for top-level public functions."""
    tree = ast.parse(source_code)
    sigs: Dict[str, Tuple[List[str], int]] = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            args = [a.arg for a in node.args.posonlyargs + node.args.args]
            required = len(args) - len(node.args.defaults)
            sigs[node.name] = (args, required)
    return sigs


def check_service_contract_compat(file_path: str, old_src: str, new_src: str) -> List[str]:
    """Catch breaking changes in EGS-CC core service interfaces (removed func, removed/renamed param, new required param)."""
    old_sigs = extract_public_signatures(old_src)
    new_sigs = extract_public_signatures(new_src)
    violations: List[str] = []

    for fname, (old_args, old_req) in old_sigs.items():
        if fname not in new_sigs:
            violations.append(
                f"[SERVİS SÖZLEŞME KIRILMASI] {file_path}: genel servis fonksiyonu '{fname}' silinmiş/yeniden adlandırılmış."
            )
            continue
        new_args, new_req = new_sigs[fname]
        if new_args[: len(old_args)] != old_args:
            violations.append(
                f"[SERVİS SÖZLEŞME KIRILMASI] {file_path}: '{fname}' parametre sırası/adı değişmiş "
                f"({old_args} -> {new_args})."
            )
        if new_req > old_req:
            violations.append(
                f"[SERVİS SÖZLEŞME KIRILMASI] {file_path}: '{fname}' yeni zorunlu parametre eklemiş "
                f"(zorunlu: {old_req} -> {new_req}); geriye dönük uyumluluk için varsayılan değer verin."
            )
    return violations


def check_procedure_assurance(file_path: str, content: str) -> List[str]:
    """Ensure telecommand procedures include formal preconditions, postconditions, simulator dry-run, and operator approval."""
    violations: List[str] = []
    for field_name, pat in REQUIRED_PROCEDURE_FIELDS:
        if not pat.search(content):
            violations.append(
                f"[PROSEDÜR GÜVENCE EKSİK · {field_name}] {file_path}: canlı/telekomut prosedüründe "
                f"geçerli '{field_name}' kaydı zorunludur (DLR SpaceOps 2025 / ASTREA sınırı)."
            )
    return violations


def git_show_file(ref: str, path: str, cwd: str | None = None) -> str | None:
    proc = subprocess.run(["git", "show", f"{ref}:{path}"], text=True, capture_output=True, cwd=cwd)
    return proc.stdout if proc.returncode == 0 else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Run EGS-CC / ECSS domain assurance gates.")
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--agent-authored", action="store_true", help="Flag if PR contains agent-authored commits.")
    parser.add_argument("--cwd", default=".")
    args = parser.parse_args()

    out = subprocess.check_output(
        ["git", "diff", "--no-renames", "--name-only", f"{args.base}...{args.head}"],
        text=True,
        cwd=args.cwd,
    )
    changed = [normalize_path(line) for line in out.splitlines() if line.strip()]
    cat_info = classify_ecss_category(changed)
    ecss_cat = str(cat_info["ecss_category"])

    violations: List[str] = []
    if ecss_cat == "CAT_A" and args.agent_authored:
        violations.append(
            "[ECSS CAT_A YASAĞI] Kategori A bileşenlerinde agent kaynaklı commit birleştirilemez "
            "(ECSS-E-HB-40-02A ihtiyat ilkesi: agent yalnızca salt-okunur öneri yapabilir)."
        )

    for path in changed:
        abs_path = os.path.join(args.cwd, path)
        if not os.path.exists(abs_path):
            continue
        with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        if path.endswith(".py"):
            violations.extend(check_layer_violations(path, content))

        if path.startswith("src/egs_core/services/") and path.endswith(".py"):
            old_src = git_show_file(args.base, path, cwd=args.cwd)
            if old_src is not None:
                violations.extend(check_service_contract_compat(path, old_src, content))

        if path.startswith("procedures/"):
            violations.extend(check_procedure_assurance(path, content))

    print(f"ECSS Kritiklik Kategorisi: {ecss_cat}")
    for r in cat_info["reasons"]:
        print(f"  - {r}")

    if not violations:
        print("EGS-CC / ECSS Alan Kapıları: TEMİZ.")
        return 0

    print("EGS-CC / ECSS Alan Kapıları: İHLAL TESPİT EDİLDİ!")
    for v in violations:
        print(f"- {v}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
