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

SPEC-002 follow-up (independent review D4 + self-review W1/W2):
- source paths are normalised (`./aios` == `aios`; `.` = whole repo, tests excluded);
- a changed non-test `.py` outside every source dir fails KANITSIZ unless an
  `exempt:` pattern in the scope file names it (W1);
- `--scope-file` (CI passes the BASE commit's docs/policy/mutation-scope.txt) fixes
  the source dirs; when given, MUTATION_SOURCE_DIR is ignored (W2).
- W3: before any mutant runs, the suite runs once on unmutated code. If no test
  ran (exit 5 / "Ran 0 tests") or it already fails, the result is KANITSIZ:
  a non-zero exit would otherwise count every mutant as killed.
"""
from __future__ import annotations

import argparse
import ast
import copy
import fnmatch
import glob
import os
import posixpath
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


def normalize_source_dir(source_dir: str) -> str:
    """`./aios/` -> `aios`; `.` -> `` (repository root). Raises ValueError outside the repo."""
    raw = source_dir.replace("\\", "/").strip()
    if not raw or raw.startswith("/") or os.path.isabs(raw):
        raise ValueError(f"kaynak dizini depo içinde göreli bir yol olmalı: `{source_dir}`")
    norm = posixpath.normpath(raw)
    if norm == ".." or norm.startswith("../"):
        raise ValueError(f"kaynak dizini depo dışını gösteriyor: `{source_dir}`")
    return "" if norm == "." else norm


def _prefix(norm: str) -> str:
    return norm + "/" if norm else ""


def is_test_path(path: str) -> bool:
    parts = path.split("/")
    name = parts[-1]
    return (
        "tests" in parts[:-1]
        or name.startswith("test_")
        or name.endswith("_test.py")
        or name == "conftest.py"
    )


def load_scope_file(path: str) -> Tuple[List[str], List[str]]:
    """Read `source:` and `exempt:` lines; `#` starts a comment. Raises ValueError if unusable."""
    if not os.path.isfile(path):
        raise ValueError(f"kapsam dosyası yok: `{path}`")
    sources: List[str] = []
    exempts: List[str] = []
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            key, _, value = line.partition(":")
            key, value = key.strip().lower(), value.strip()
            if key == "source" and value:
                sources.append(value)
            elif key == "exempt" and value:
                exempts.append(value)
            else:
                raise ValueError(f"kapsam dosyasında anlaşılmayan satır: `{raw.strip()}`")
    if not sources:
        raise ValueError(f"kapsam dosyasında `source:` satırı yok: `{path}`")
    return sources, exempts


def parse_changed_src_lines(diff_text: str, source_dir: str = "src") -> Dict[str, Set[int]]:
    """Return {src_file_path: {1-indexed added/modified line numbers}} under `source_dir`."""
    prefix = _prefix(normalize_source_dir(source_dir))
    changed: Dict[str, Set[int]] = {}
    current_file = ""
    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            current_file = ""
        elif line.startswith("+++ b/"):
            p = line[6:].strip()
            current_file = p if (p.startswith(prefix) and p.endswith(".py")) else ""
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


RAN_RE = re.compile(r"^Ran (\d+) tests? in", re.MULTILINE)


def baseline_problem(test_cmd: Sequence[str], cwd: str, timeout: int) -> str:
    """Run the suite on unmutated code; return why it cannot kill mutants, or ''."""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        proc = subprocess.run(list(test_cmd), cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        return f"testler bozmasız kodda {timeout} sn içinde bitmedi"
    out = proc.stdout + proc.stderr
    ran = RAN_RE.search(out)
    if proc.returncode == 5 or (ran is not None and int(ran.group(1)) == 0):
        return "hiç test çalışmadı; mutantları öldürecek test yok"
    if proc.returncode != 0:
        tail = " | ".join(line for line in out.strip().splitlines()[-3:])
        return f"testler bozmasız kodda zaten başarısız (çıkış {proc.returncode}): {tail}"
    return ""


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
    try:
        norm = normalize_source_dir(source_dir)
    except ValueError as exc:
        return str(exc)
    root = os.path.realpath(cwd)
    full = os.path.realpath(os.path.join(root, norm)) if norm else root
    if full != root and not full.startswith(root + os.sep):
        return f"kaynak dizini depo dışını gösteriyor: `{source_dir}`"
    if not os.path.isdir(full):
        return f"kaynak dizini yok: `{norm}`"
    for dirpath, _dirs, files in os.walk(full):
        rel = os.path.relpath(dirpath, root).replace(os.sep, "/")
        for f in files:
            if f.endswith(".py") and not is_test_path(f"{rel}/{f}" if rel != "." else f):
                return ""
    return f"kaynak dizininde test dışı hiç .py dosyası yok: `{norm or '.'}`"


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
        default=None,
        help="Mutasyona girecek kaynak dizini. Öncelik: bu seçenek > --scope-file > MUTATION_SOURCE_DIR > src.",
    )
    parser.add_argument(
        "--scope-file",
        default=None,
        help="`source:` ve `exempt:` satırları içeren kapsam dosyası (CI: base commit'teki docs/policy/mutation-scope.txt).",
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
        def vacuous(reason: str) -> int:
            print(f"Diff Tabanlı Mutation Testi (Sn2): KANITSIZ — {reason}.")
            print(
                "- Boş geçiş (PASS_VACUOUS) kabul edilmez. Gerçek kod dizinini `--source-dir`, "
                "`docs/policy/mutation-scope.txt` veya `MUTATION_SOURCE_DIR` ile belirtin."
            )
            return 1

        exempts: List[str] = []
        if args.source_dir is not None:
            sources = [args.source_dir]
        elif args.scope_file:
            scope_path = args.scope_file if os.path.isabs(args.scope_file) else os.path.join(cwd, args.scope_file)
            try:
                sources, exempts = load_scope_file(scope_path)
            except ValueError as exc:
                return vacuous(str(exc))
            print(f"- Kapsam dosyası kullanıldı; MUTATION_SOURCE_DIR yok sayıldı: `{args.scope_file}`")
        else:
            sources = [os.environ.get("MUTATION_SOURCE_DIR") or "src"]
        for src_dir in sources:
            problem = source_dir_problem(cwd, src_dir)
            if problem:
                return vacuous(problem)
        prefixes = [_prefix(normalize_source_dir(d)) for d in sources]

        diff_text = subprocess.check_output(
            ["git", "diff", "--no-renames", "-U0", f"{args.base}...{args.head}"],
            text=True,
            cwd=cwd,
        )
        exempted: List[str] = []
        unscoped: List[str] = []
        for fp, lines in parse_changed_src_lines(diff_text, ".").items():
            if is_test_path(fp) or not os.path.exists(os.path.join(cwd, fp)):
                continue
            if any(fp.startswith(px) for px in prefixes):
                target_map[fp] = lines
            elif any(fnmatch.fnmatchcase(fp, pat) for pat in exempts):
                exempted.append(fp)
            else:
                unscoped.append(fp)
        shown = ", ".join(f"`{px or './'}`" for px in prefixes)
        if exempted:
            print("- İnsan onaylı kapsam muafiyeti (mutasyona girmedi):")
            for fp in exempted:
                print(f"  - `{fp}`")
        if unscoped:
            print(
                f"Diff Tabanlı Mutation Testi (Sn2): KANITSIZ — kaynak dizinleri ({shown}) dışında "
                "değişen, test olmayan ve muafiyeti bulunmayan Python kodu var:"
            )
            for fp in unscoped:
                print(f"  - `{fp}`")
            print(
                "- Bu kod sınanmadan geçemez. Dizini kapsam dosyasına `source:` olarak ekleyin "
                "veya gerekçesiyle `exempt:` kaydı açın (insan onaylı, base commit'ten okunur)."
            )
            return 1
    else:
        parser.error("--files veya --base/--head belirtilmelidir.")

    if not target_map:
        label = shown if args.base and args.head and not args.files else "`src/`"
        print(f"Diff Tabanlı Mutation Testi (Sn2): TEMİZ (kaynak dizinlerinde ({label}) değişen .py yok).")
        return 0

    excluded_path = args.excluded if os.path.isabs(args.excluded) else os.path.join(cwd, args.excluded)
    excluded = load_excluded_mutants(excluded_path)
    test_cmd = [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"]

    # W3: a suite that runs no test, or already fails, "kills" every mutant.
    pending = 0
    for fp, lines in target_map.items():
        with open(os.path.join(cwd, fp), "r", encoding="utf-8") as f:
            pending += sum(1 for mid, _ in generate_mutants(f.read(), fp, target_lines=lines) if mid not in excluded)
    if pending:
        problem = baseline_problem(test_cmd, cwd, args.mutant_timeout * 4)
        if problem:
            print(f"Diff Tabanlı Mutation Testi (Sn2): KANITSIZ — {problem}.")
            print("- Mutant skoru hesaplanmadı: öldürülen mutant ancak geçen bir test takımıyla kanıt sayılır.")
            return 1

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
