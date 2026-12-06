#!/usr/bin/env python3
"""Zero-dependency diff-based AST mutation testing gate (Section 2, 7 Sn2 & D2).

Mutates changed lines in `src/**/*.py` files (comparison, arithmetic, and boolean operators),
runs the project's unittest suite against each mutant, respects human-reviewed exclusions
in `docs/policy/excluded-mutants.md`, and checks the resulting mutation score against a
configured threshold (default: 0.80, defined via ADR).
"""
from __future__ import annotations

import argparse
import ast
import copy
import os
import re
import subprocess
import sys
from typing import Dict, List, Sequence, Set, Tuple

HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")

BINOP_SWAPS = {
    ast.Add: ast.Sub,
    ast.Sub: ast.Add,
    ast.Mult: ast.Div,
    ast.Pow: ast.Mult,
}

CMP_SWAPS = {
    ast.Lt: ast.LtE,
    ast.LtE: ast.Lt,
    ast.Gt: ast.GtE,
    ast.GtE: ast.Gt,
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
}

BOOL_SWAPS = {
    ast.And: ast.Or,
    ast.Or: ast.And,
}


def parse_changed_src_lines(diff_text: str) -> Dict[str, Set[int]]:
    """Return {src_file_path: {1-indexed added/modified line numbers}}."""
    changed: Dict[str, Set[int]] = {}
    current_file = ""
    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            current_file = ""
        elif line.startswith("+++ b/"):
            p = line[6:].strip()
            current_file = p if (p.startswith("src/") and p.endswith(".py")) else ""
        elif current_file and line.startswith("@@ "):
            m = HUNK_RE.match(line)
            if m:
                start = int(m.group(1))
                count = int(m.group(2)) if m.group(2) is not None else 1
                if count > 0:
                    changed.setdefault(current_file, set()).update(range(start, start + count))
    return changed


def load_excluded_mutants(path: str) -> Set[str]:
    """Read human-reviewed exclusion IDs like `src/example_module.py:24:Pow->Mult`."""
    if not os.path.exists(path):
        return set()
    excluded: Set[str] = set()
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            low = line.lower()
            if "örnek" in low or "example" in low or "etkin değil" in low:
                continue
            for token in re.findall(r"`([^`]+:\d+:[^`]+)`", line):
                excluded.add(token.strip())
    return excluded


def load_threshold_from_adr(adr_path: str, default: float = 0.80) -> float:
    """Parse `Mutation-Threshold: 0.80` from an ADR markdown document."""
    if not adr_path or not os.path.exists(adr_path):
        return default
    with open(adr_path, "r", encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"Mutation-Threshold\s*[:*` ]+([0-9]+(?:\.[0-9]+)?)", text, flags=re.IGNORECASE)
    if not m:
        return default
    val = float(m.group(1))
    return val / 100.0 if val > 1.0 else val


def generate_mutants(source: str, file_path: str, target_lines: Set[int] | None = None) -> List[Tuple[str, str]]:
    """Generate (mutant_id, mutated_source) pairs for AST operators on target_lines."""
    tree = ast.parse(source)
    candidates: List[Tuple[int, str, int]] = []  # (node_index, label, lineno)
    all_nodes = list(ast.walk(tree))

    for idx, node in enumerate(all_nodes):
        lineno = getattr(node, "lineno", None)
        if target_lines is not None and lineno not in target_lines:
            continue
        if isinstance(node, ast.BinOp) and type(node.op) in BINOP_SWAPS:
            old_name = type(node.op).__name__
            new_name = BINOP_SWAPS[type(node.op)].__name__
            candidates.append((idx, f"{file_path}:{lineno}:{old_name}->{new_name}", lineno or 0))
        elif isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in CMP_SWAPS:
            old_name = type(node.ops[0]).__name__
            new_name = CMP_SWAPS[type(node.ops[0])].__name__
            candidates.append((idx, f"{file_path}:{lineno}:{old_name}->{new_name}", lineno or 0))
        elif isinstance(node, ast.BoolOp) and type(node.op) in BOOL_SWAPS:
            old_name = type(node.op).__name__
            new_name = BOOL_SWAPS[type(node.op)].__name__
            candidates.append((idx, f"{file_path}:{lineno}:{old_name}->{new_name}", lineno or 0))

    mutants: List[Tuple[str, str]] = []
    for idx, label, _lineno in candidates:
        cloned = copy.deepcopy(tree)
        target_node = list(ast.walk(cloned))[idx]
        if isinstance(target_node, ast.BinOp):
            target_node.op = BINOP_SWAPS[type(target_node.op)]()
        elif isinstance(target_node, ast.Compare):
            target_node.ops[0] = CMP_SWAPS[type(target_node.ops[0])]()
        elif isinstance(target_node, ast.BoolOp):
            target_node.op = BOOL_SWAPS[type(target_node.op)]()
        mutants.append((label, ast.unparse(cloned) + "\n"))
    return mutants


def run_mutation_on_file(
    file_path: str,
    target_lines: Set[int] | None,
    test_cmd: Sequence[str],
    excluded: Set[str],
    cwd: str,
    max_mutants: int = 30,
) -> Dict[str, object]:
    abs_path = file_path if os.path.isabs(file_path) else os.path.join(cwd, file_path)
    with open(abs_path, "r", encoding="utf-8") as f:
        original = f.read()

    mutants = generate_mutants(original, file_path, target_lines=target_lines)[:max_mutants]
    killed = 0
    survived: List[str] = []
    skipped_excluded: List[str] = []

    try:
        for mut_id, mutated_src in mutants:
            if mut_id in excluded:
                skipped_excluded.append(mut_id)
                continue
            with open(abs_path, "w", encoding="utf-8") as f:
                f.write(mutated_src)
            proc = subprocess.run(list(test_cmd), cwd=cwd, capture_output=True, text=True, timeout=30)
            if proc.returncode != 0:
                killed += 1
            else:
                survived.append(mut_id)
    finally:
        with open(abs_path, "w", encoding="utf-8") as f:
            f.write(original)

    evaluated = killed + len(survived)
    score = (killed / evaluated) if evaluated > 0 else 1.0
    return {
        "file": file_path,
        "evaluated": evaluated,
        "killed": killed,
        "survived": survived,
        "excluded": skipped_excluded,
        "score": round(score, 4),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run diff-based AST mutation testing (Sn2 & D2).")
    parser.add_argument("--base", default=None)
    parser.add_argument("--head", default=None)
    parser.add_argument("--files", nargs="*", default=None, help="Explicit src/*.py files to mutate (all lines).")
    parser.add_argument("--threshold", type=float, default=None)
    parser.add_argument("--threshold-adr", default="docs/adr/ADR-001-mutation-threshold.md")
    parser.add_argument("--excluded", default="docs/policy/excluded-mutants.md")
    parser.add_argument("--cwd", default=".")
    args = parser.parse_args()

    cwd = os.path.abspath(args.cwd)
    adr_path = args.threshold_adr if os.path.isabs(args.threshold_adr) else os.path.join(cwd, args.threshold_adr)
    threshold = args.threshold if args.threshold is not None else load_threshold_from_adr(adr_path, default=0.80)
    target_map: Dict[str, Set[int] | None] = {}

    if args.files:
        for fp in args.files:
            target_map[fp] = None
    elif args.base and args.head:
        diff_text = subprocess.check_output(
            ["git", "diff", "--no-renames", "-U0", f"{args.base}...{args.head}"],
            text=True,
            cwd=cwd,
        )
        for fp, lines in parse_changed_src_lines(diff_text).items():
            if os.path.exists(os.path.join(cwd, fp)):
                target_map[fp] = lines
    else:
        parser.error("--files veya --base/--head belirtilmelidir.")

    if not target_map:
        print("Diff Tabanlı Mutation Testi (Sn2): TEMİZ (değişen src/*.py yok).")
        return 0

    excluded_path = args.excluded if os.path.isabs(args.excluded) else os.path.join(cwd, args.excluded)
    excluded = load_excluded_mutants(excluded_path)
    test_cmd = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]

    total_eval = 0
    total_killed = 0
    all_survived: List[str] = []
    all_excluded: List[str] = []

    for fp, lines in target_map.items():
        res = run_mutation_on_file(fp, lines, test_cmd, excluded, cwd=cwd)
        total_eval += int(res["evaluated"])
        total_killed += int(res["killed"])
        all_survived.extend(res["survived"])
        all_excluded.extend(res["excluded"])

    score = (total_killed / total_eval) if total_eval > 0 else 1.0
    print(
        f"Diff Tabanlı Mutation Testi (Sn2): {total_killed}/{total_eval} mutant öldürüldü "
        f"(Skor: %{score * 100:.1f} · ADR Eşiği: %{threshold * 100:.0f})"
    )
    if all_excluded:
        print(f"- İnsan onaylı dışlanan mutant sayısı (D2): {len(all_excluded)}")
    if all_survived:
        print("- Yaşayan (öldürülemeyen) mutantlar:")
        for s in all_survived:
            print(f"  - `{s}`")

    return 0 if score >= threshold else 1


if __name__ == "__main__":
    sys.exit(main())
