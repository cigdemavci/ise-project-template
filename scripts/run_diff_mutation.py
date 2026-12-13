#!/usr/bin/env python3
"""Zero-dependency diff-based AST mutation testing gate (Section 2, 7 Sn2 & D2).

Mutates changed lines in `src/**/*.py` files (comparison, arithmetic, and boolean operators),
runs the project's unittest suite against each mutant, respects human-reviewed exclusions
in `docs/policy/excluded-mutants.md`, and checks the resulting mutation score against a
configured threshold (default: 0.80, defined via ADR).

SPEC-001 K3 evidence fixes:
- the target's bytecode cache is purged before every mutant and tests run with
  `-B` / PYTHONDONTWRITEBYTECODE=1, so a stale .pyc can never stand in for a mutant;
- a mutant that times out is counted as killed (infinite loop = detected);
- every operator of a chained comparison is mutated; `return <expr>` -> `return None`;
- an executable change that yields no evaluable mutant is reported KANITSIZ and fails,
  unless a human records `<file>:0:NoMutants` in docs/policy/excluded-mutants.md.

SPEC-002 S1 (SCM-05, PASS_VACUOUS): the source directory is configurable
(`--source-dir`, else `MUTATION_SOURCE_DIR`, else `src`). In diff mode a missing,
empty (no `.py`) or out-of-repo source directory is KANITSIZ and fails instead of
reporting a clean result; changed Python files outside it are listed for the reviewer.
"""
from __future__ import annotations

import argparse
import ast
import copy
import glob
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


def _normalize_source_prefix(source_dir: str) -> str:
    """Normalize relative source_dir ('./aios' -> 'aios/', '.' -> '') for git diff matching."""
    norm = os.path.normpath(source_dir.replace("\\", "/").strip()).replace("\\", "/")
    if norm in ("", "."):
        return ""
    return norm.strip("/") + "/"


def parse_changed_src_lines(diff_text: str, source_dir: str = "src") -> Dict[str, Set[int]]:
    """Return {src_file_path: {1-indexed added/modified line numbers}} under `source_dir`."""
    prefix = _normalize_source_prefix(source_dir)
    changed: Dict[str, Set[int]] = {}
    current_file = ""
    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            current_file = ""
        elif line.startswith("+++ b/"):
            p = line[6:].strip()
            in_scope = p.startswith(prefix) if prefix else (not p.startswith("tests/") and "/tests/" not in p)
            current_file = p if (in_scope and p.endswith(".py")) else ""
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
            # Only the template's explicit inactive sample row is skipped; a real file whose
            # path contains "example" (e.g. src/example_module.py) must stay excludable.
            if "etkin değil" in line.lower():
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


def _cmp_label(file_path: str, lineno: int, old, new, pos: int) -> str:
    suffix = f"@{pos}" if pos else ""
    return f"{file_path}:{lineno}:{old.__name__}->{new.__name__}{suffix}"


def generate_mutants(source: str, file_path: str, target_lines: Set[int] | None = None) -> List[Tuple[str, str]]:
    """Generate (mutant_id, mutated_source) pairs for AST operators on target_lines."""
    tree = ast.parse(source)
    candidates: List[Tuple[int, str, int]] = []  # (node_index, label, operator position)
    all_nodes = list(ast.walk(tree))

    for idx, node in enumerate(all_nodes):
        lineno = getattr(node, "lineno", None)
        if target_lines is not None and lineno not in target_lines:
            continue
        if isinstance(node, ast.BinOp) and type(node.op) in BINOP_SWAPS:
            old = type(node.op)
            candidates.append((idx, f"{file_path}:{lineno}:{old.__name__}->{BINOP_SWAPS[old].__name__}", 0))
        elif isinstance(node, ast.Compare):
            for pos, op in enumerate(node.ops):
                if type(op) in CMP_SWAPS:
                    candidates.append((idx, _cmp_label(file_path, lineno, type(op), CMP_SWAPS[type(op)], pos), pos))
        elif isinstance(node, ast.BoolOp) and type(node.op) in BOOL_SWAPS:
            old = type(node.op)
            candidates.append((idx, f"{file_path}:{lineno}:{old.__name__}->{BOOL_SWAPS[old].__name__}", 0))
        elif isinstance(node, ast.Return) and node.value is not None and not (
            isinstance(node.value, ast.Constant) and node.value.value is None
        ):
            candidates.append((idx, f"{file_path}:{lineno}:Return->None", 0))

    mutants: List[Tuple[str, str]] = []
    for idx, label, pos in candidates:
        cloned = copy.deepcopy(tree)
        target_node = list(ast.walk(cloned))[idx]
        if isinstance(target_node, ast.BinOp):
            target_node.op = BINOP_SWAPS[type(target_node.op)]()
        elif isinstance(target_node, ast.Compare):
            target_node.ops[pos] = CMP_SWAPS[type(target_node.ops[pos])]()
        elif isinstance(target_node, ast.BoolOp):
            target_node.op = BOOL_SWAPS[type(target_node.op)]()
        elif isinstance(target_node, ast.Return):
            target_node.value = ast.Constant(value=None)
        mutants.append((label, ast.unparse(cloned) + "\n"))
    return mutants


NON_EXECUTABLE_STMTS = (ast.Pass, ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def has_executable_change(source: str, target_lines: Set[int]) -> bool:
    """True if any changed line starts an executable statement (not a docstring, import, pass or def header)."""
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.stmt) or node.lineno not in target_lines:
            continue
        if isinstance(node, NON_EXECUTABLE_STMTS):
            continue
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue
        return True
    return False


def _purge_bytecode(abs_path: str) -> None:
    folder, name = os.path.split(abs_path)
    stem = os.path.splitext(name)[0]
    for pyc in glob.glob(os.path.join(folder, "__pycache__", f"{stem}.*.pyc")):
        try:
            os.remove(pyc)
        except OSError:
            pass


def run_mutation_on_file(
    file_path: str,
    target_lines: Set[int] | None,
    test_cmd: Sequence[str],
    excluded: Set[str],
    cwd: str,
    max_mutants: int = 30,
    timeout: int = 30,
) -> Dict[str, object]:
    abs_path = file_path if os.path.isabs(file_path) else os.path.join(cwd, file_path)
    with open(abs_path, "r", encoding="utf-8") as f:
        original = f.read()

    mutants = generate_mutants(original, file_path, target_lines=target_lines)[:max_mutants]
    killed = 0
    survived: List[str] = []
    timed_out: List[str] = []
    skipped_excluded: List[str] = []
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

    try:
        for mut_id, mutated_src in mutants:
            if mut_id in excluded:
                skipped_excluded.append(mut_id)
                continue
            with open(abs_path, "w", encoding="utf-8") as f:
                f.write(mutated_src)
            _purge_bytecode(abs_path)
            try:
                proc = subprocess.run(list(test_cmd), cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
            except subprocess.TimeoutExpired:
                killed += 1
                timed_out.append(mut_id)
                continue
            if proc.returncode != 0:
                killed += 1
            else:
                survived.append(mut_id)
    finally:
        with open(abs_path, "w", encoding="utf-8") as f:
            f.write(original)
        _purge_bytecode(abs_path)

    evaluated = killed + len(survived)
    score = (killed / evaluated) if evaluated > 0 else 1.0
    return {
        "file": file_path,
        "evaluated": evaluated,
        "killed": killed,
        "survived": survived,
        "timed_out": timed_out,
        "excluded": skipped_excluded,
        "score": round(score, 4),
    }


def changed_python_files(diff_text: str) -> List[str]:
    """All added/modified `.py` paths in a diff (post-image names)."""
    out: List[str] = []
    for line in diff_text.splitlines():
        if line.startswith("+++ b/"):
            p = line[6:].strip()
            if p.endswith(".py") and p not in out:
                out.append(p)
    return out


def source_dir_problem(cwd: str, source_dir: str) -> str:
    """Return a reason the source directory cannot back a mutation result, or ''."""
    norm = source_dir.replace("\\", "/").strip()
    if not norm or os.path.isabs(norm) or ".." in norm.split("/"):
        return f"kaynak dizini depo içinde göreli bir yol olmalı: `{source_dir}`"
    root = os.path.realpath(cwd)
    full = os.path.realpath(os.path.join(root, norm))
    if full != root and not full.startswith(root + os.sep):
        return f"kaynak dizini depo dışını gösteriyor: `{source_dir}`"
    if not os.path.isdir(full):
        return f"kaynak dizini yok: `{norm}`"
    for _dirpath, _dirs, files in os.walk(full):
        if any(f.endswith(".py") for f in files):
            return ""
    return f"kaynak dizininde hiç .py dosyası yok: `{norm}`"


def main() -> int:
    parser = argparse.ArgumentParser(description="Run diff-based AST mutation testing (Sn2 & D2).")
    parser.add_argument("--base", default=None)
    parser.add_argument("--head", default=None)
    parser.add_argument("--files", nargs="*", default=None, help="Explicit src/*.py files to mutate (all lines).")
    parser.add_argument("--threshold", type=float, default=None)
    parser.add_argument("--threshold-adr", default="docs/adr/ADR-001-mutation-threshold.md")
    parser.add_argument("--excluded", default="docs/policy/excluded-mutants.md")
    parser.add_argument("--cwd", default=".")
    parser.add_argument("--mutant-timeout", type=int, default=30, help="Seconds per mutant; a timeout counts as killed.")
    parser.add_argument(
        "--source-dir",
        default=os.environ.get("MUTATION_SOURCE_DIR") or "src",
        help="Mutasyona girecek kaynak dizini (varsayılan: MUTATION_SOURCE_DIR veya src).",
    )
    args = parser.parse_args()

    cwd = os.path.abspath(args.cwd)
    adr_path = args.threshold_adr if os.path.isabs(args.threshold_adr) else os.path.join(cwd, args.threshold_adr)
    threshold = args.threshold if args.threshold is not None else load_threshold_from_adr(adr_path, default=0.80)
    target_map: Dict[str, Set[int] | None] = {}

    if args.files:
        for fp in args.files:
            target_map[fp] = None
    elif args.base and args.head:
        problem = source_dir_problem(cwd, args.source_dir)
        if problem:
            print(f"Diff Tabanlı Mutation Testi (Sn2): KANITSIZ — {problem}.")
            print(
                "- Boş geçiş (PASS_VACUOUS) kabul edilmez. Gerçek kod dizinini `--source-dir` "
                "veya `MUTATION_SOURCE_DIR` ile belirtin."
            )
            return 1
        diff_text = subprocess.check_output(
            ["git", "diff", "--no-renames", "-U0", f"{args.base}...{args.head}"],
            text=True,
            cwd=cwd,
        )
        prefix = _normalize_source_prefix(args.source_dir)
        outside = [
            p for p in changed_python_files(diff_text)
            if (prefix and not p.startswith(prefix)) and not p.startswith("tests/") and "/tests/" not in p
        ]
        if outside:
            print(f"- Bilgi: `{prefix}` dışında değişen Python dosyaları mutasyona girmedi:")
            for p in outside:
                print(f"  - `{p}`")
        for fp, lines in parse_changed_src_lines(diff_text, args.source_dir.strip()).items():
            if os.path.exists(os.path.join(cwd, fp)):
                target_map[fp] = lines
    else:
        parser.error("--files veya --base/--head belirtilmelidir.")

    if not target_map:
        print(f"Diff Tabanlı Mutation Testi (Sn2): TEMİZ (değişen {args.source_dir.strip().strip('/')}/*.py yok).")
        return 0

    excluded_path = args.excluded if os.path.isabs(args.excluded) else os.path.join(cwd, args.excluded)
    excluded = load_excluded_mutants(excluded_path)
    test_cmd = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"]

    total_eval = 0
    total_killed = 0
    all_survived: List[str] = []
    all_excluded: List[str] = []
    all_timed_out: List[str] = []
    vacuous: List[str] = []
    waived: List[str] = []

    for fp, lines in target_map.items():
        res = run_mutation_on_file(fp, lines, test_cmd, excluded, cwd=cwd, timeout=args.mutant_timeout)
        total_eval += int(res["evaluated"])
        total_killed += int(res["killed"])
        all_survived.extend(res["survived"])
        all_excluded.extend(res["excluded"])
        all_timed_out.extend(res["timed_out"])
        if int(res["evaluated"]) == 0 and not res["excluded"]:
            with open(os.path.join(cwd, fp), "r", encoding="utf-8") as f:
                source = f.read()
            if lines is None or has_executable_change(source, lines):
                if f"{fp}:0:NoMutants" in excluded:
                    waived.append(fp)
                else:
                    vacuous.append(fp)

    score = (total_killed / total_eval) if total_eval > 0 else 1.0
    print(
        f"Diff Tabanlı Mutation Testi (Sn2): {total_killed}/{total_eval} mutant öldürüldü "
        f"(Skor: %{score * 100:.1f} · ADR Eşiği: %{threshold * 100:.0f})"
    )
    if all_excluded:
        print(f"- İnsan onaylı dışlanan mutant sayısı (D2): {len(all_excluded)}")
    if all_timed_out:
        print(f"- Zaman aşımı (öldürüldü sayıldı): {len(all_timed_out)}")
    if all_survived:
        print("- Yaşayan (öldürülemeyen) mutantlar:")
        for s in all_survived:
            print(f"  - `{s}`")
    for fp in waived:
        print(f"- İnsan onaylı muafiyet (D2): `{fp}:0:NoMutants` — değerlendirilebilir mutant yok.")
    if vacuous:
        print("- KANITSIZ: Çalıştırılabilir kod değişti ama değerlendirilebilir mutant üretilemedi (0/0 geçiş sayılmaz):")
        for fp in vacuous:
            print(f"  - `{fp}` → gerekçeli muafiyet için docs/policy/excluded-mutants.md içine `{fp}:0:NoMutants` ekleyin.")
        return 1

    return 0 if score >= threshold else 1


if __name__ == "__main__":
    sys.exit(main())
