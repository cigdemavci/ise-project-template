#!/usr/bin/env python3
"""Find pseudo-tested functions: covered by tests, but no test notices an empty body.

Each function body is replaced by a trivial return in a temporary copy and the
test command is run again. The project itself is never modified.

    python3 tools/pseudo_tested.py --src src

Statuses:
  pseudo-tested  every replacement survived (tests run it but do not check it)
  weak           some replacements survived
  tested         every replacement was detected
  not-covered    no test calls the function

Only run this on projects whose tests are safe to run with broken code: a
function that guards a dangerous operation is emptied like any other.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import queue
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Tuple

FunctionNode = (ast.FunctionDef, ast.AsyncFunctionDef)
SCOPES = FunctionNode + (ast.ClassDef, ast.Lambda)
IGNORED = shutil.ignore_patterns(
    "__pycache__", ".git", ".venv", "venv", "node_modules", ".env", ".env.*", "secrets")
TYPED_VALUES = {
    "bool": ("True", "False"), "int": ("0", "1"), "float": ("0.0", "1.0"),
    "str": ("''", "'A'"), "bytes": ("b''", "b'A'"), "None": ("None",),
    "list": ("[]",), "dict": ("{}",), "set": ("set()",), "tuple": ("()",),
}
ALIASES = {"List": "list", "Sequence": "list", "Iterable": "list", "Dict": "dict",
           "Mapping": "dict", "Set": "set", "Tuple": "tuple"}


class AuditError(Exception):
    """The audit cannot give a trustworthy answer."""


class Function(NamedTuple):
    path: str
    name: str
    line: int
    values: Tuple[str, ...]


def _own_nodes(func: ast.AST):
    """Nodes of a function body without nested functions, lambdas and classes."""
    stack = list(getattr(func, "body", []))
    while stack:
        node = stack.pop()
        yield node
        if not isinstance(node, SCOPES):
            stack.extend(ast.iter_child_nodes(node))


def _is_generator(func: ast.AST) -> bool:
    return any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in _own_nodes(func))


def _is_stub(func: Any) -> bool:
    """True if there is no behaviour to remove (docstring, pass, ..., NotImplementedError)."""
    for stmt in func.body:
        if isinstance(stmt, ast.Pass):
            continue
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        if isinstance(stmt, ast.Raise) and "NotImplementedError" in ast.unparse(stmt):
            continue
        if isinstance(stmt, ast.Return) and (stmt.value is None or ast.unparse(stmt.value) == "None"):
            continue
        return False
    return True


def replacement_values(func: Any) -> Tuple[str, ...]:
    """Trivial return values that fit the function's annotation as well as possible."""
    if _is_generator(func):
        return ("<empty generator>",)
    returns = [n.value for n in _own_nodes(func) if isinstance(n, ast.Return) and n.value is not None]
    if not returns:
        return ("None",)
    annotation = func.returns
    if isinstance(annotation, ast.Constant) and isinstance(annotation.value, str):
        try:
            annotation = ast.parse(annotation.value, mode="eval").body
        except SyntaxError:
            annotation = None
    if isinstance(annotation, ast.Subscript):
        annotation = annotation.value
    name = ast.unparse(annotation).split(".")[-1] if annotation is not None else ""
    values = TYPED_VALUES.get(ALIASES.get(name, name), ("None", "True"))
    # A function that is just `return True` cannot be distinguished from that replacement.
    body = [s for s in func.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
    if len(body) == 1 and isinstance(body[0], ast.Return):
        original = ast.unparse(body[0].value)
        values = tuple(v for v in values if v != original)
    return values


def _walk_functions(tree: ast.Module):
    """Yield (qualified name, node) for module functions and methods, not closures."""
    def visit(body, prefix):
        for node in body:
            if isinstance(node, FunctionNode):
                yield prefix + node.name, node
            elif isinstance(node, ast.ClassDef):
                yield from visit(node.body, f"{prefix}{node.name}.")
            elif isinstance(node, (ast.If, ast.Try)):
                yield from visit(node.body, prefix)
                yield from visit(node.orelse, prefix)
    yield from visit(tree.body, "")


def find_functions(root: Path, src: str) -> List[Function]:
    base = root / src
    files = [base] if base.is_file() else sorted(base.rglob("*.py"))
    found = []
    for file in files:
        if "__pycache__" in file.parts:
            continue
        for name, node in _walk_functions(ast.parse(file.read_text(encoding="utf-8"))):
            values = replacement_values(node)
            if values and not _is_stub(node):
                found.append(Function(file.relative_to(root).as_posix(), name, node.lineno, values))
    return found


def _split_docstring(body: List[ast.stmt]) -> Tuple[List[ast.stmt], List[ast.stmt]]:
    has_doc = (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
               and isinstance(body[0].value.value, str))
    return (body[:1], body[1:]) if has_doc else ([], body)


def mutate(source: str, line: int, value: str) -> str:
    """Return the source with the body of the function at `line` replaced."""
    tree = ast.parse(source)
    node = next(n for _, n in _walk_functions(tree) if n.lineno == line)
    doc, _ = _split_docstring(node.body)
    text = "return\nyield" if value == "<empty generator>" else f"return {value}"
    node.body = doc + ast.parse(f"def _():\n    {text}".replace("\nyield", "\n    yield")).body[0].body
    return ast.unparse(ast.fix_missing_locations(tree))


def instrument(source: str, markers: Dict[int, Path]) -> str:
    """Make each listed function create its marker file when it is called."""
    tree = ast.parse(source)
    for _, node in _walk_functions(tree):
        if node.lineno in markers:
            doc, rest = _split_docstring(node.body)
            call = ast.parse(f"__import__('pathlib').Path({str(markers[node.lineno])!r}).touch()").body
            node.body = doc + call + rest
    return ast.unparse(ast.fix_missing_locations(tree))


def run_tests(cwd: Path, command: Sequence[str], timeout: Optional[float]) -> Tuple[str, str]:
    """Return ('pass' | 'fail' | 'timeout', tail of the output)."""
    # Stale bytecode could stand in for a mutant. Delete it instead of setting
    # PYTHONDONTWRITEBYTECODE, which would change what the project's tests observe.
    for cache in list(cwd.rglob("__pycache__")):
        shutil.rmtree(cache, ignore_errors=True)
    with tempfile.TemporaryFile() as log:
        proc = subprocess.Popen(command, cwd=cwd, stdin=subprocess.DEVNULL,
                                stdout=log, stderr=log, start_new_session=True)
        try:
            code = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
            return "timeout", ""
        log.seek(0)
        output = log.read().decode("utf-8", "replace")
    return ("pass" if code == 0 else "fail"), output[-2000:]


def classify(outcomes: Dict[str, str]) -> str:
    survived = sum(o == "pass" for o in outcomes.values())
    if survived == len(outcomes):
        return "pseudo-tested"
    return "weak" if survived else "tested"


def audit(root: Path, src: str, command: Sequence[str], workers: int = 1,
          min_timeout: float = 10.0) -> Dict[str, Any]:
    root = root.resolve()
    target = (root / src).resolve()
    if not target.exists() or not target.is_relative_to(root):
        raise AuditError(f"--src bulunamadı veya proje dışında: {src}")
    functions = find_functions(root, src)
    if not functions:
        raise AuditError(f"{src} altında denetlenecek fonksiyon yok.")

    with tempfile.TemporaryDirectory(prefix="pseudo-tested-") as tmp:
        copies = []
        for i in range(max(1, workers)):
            copies.append(Path(tmp) / f"copy{i}")
            shutil.copytree(root, copies[-1], ignore=IGNORED, symlinks=True)

        state, output = run_tests(copies[0], command, None)
        if state != "pass":
            raise AuditError("Testler değişiklik yapılmadan da geçmiyor; önce bunu düzeltin.\n" + output)

        # Coverage: every function drops a marker file, which also works in subprocesses.
        marker_dir = Path(tmp) / "markers"
        marker_dir.mkdir()
        markers = {f: marker_dir / str(i) for i, f in enumerate(functions)}
        paths = sorted({f.path for f in functions})
        originals = {p: (root / p).read_text(encoding="utf-8") for p in paths}
        for p in paths:
            wanted = {f.line: m for f, m in markers.items() if f.path == p}
            (copies[0] / p).write_text(instrument(originals[p], wanted), encoding="utf-8")
        started = time.monotonic()
        state, output = run_tests(copies[0], command, None)
        timeout = max(min_timeout, 5 * (time.monotonic() - started))
        for p in paths:
            (copies[0] / p).write_text(originals[p], encoding="utf-8")
        if state != "pass":
            raise AuditError("Testler, kapsama ölçümü eklenince geçmiyor.\n" + output)
        covered = [f for f in functions if markers[f].exists()]
        if not covered:
            raise AuditError(
                "Testler hiçbir fonksiyona ulaşmadı. Test komutu yanlış olabilir ya da testler "
                "kopyayı değil, kurulu paketi içe aktarıyor olabilir.")

        free: "queue.Queue[Path]" = queue.Queue()
        for copy in copies:
            free.put(copy)

        def try_mutant(job: Tuple[Function, str]) -> str:
            func, value = job
            copy = free.get()
            file = copy / func.path
            try:
                file.write_text(mutate(originals[func.path], func.line, value), encoding="utf-8")
                return run_tests(copy, command, timeout)[0]
            finally:
                file.write_text(originals[func.path], encoding="utf-8")
                free.put(copy)

        jobs = [(f, v) for f in covered for v in f.values]
        with ThreadPoolExecutor(max_workers=len(copies)) as pool:
            states = list(pool.map(try_mutant, jobs))

    outcomes: Dict[Function, Dict[str, str]] = {f: {} for f in functions}
    for (func, value), state in zip(jobs, states):
        outcomes[func][value] = state
    results = [{"file": f.path, "line": f.line, "function": f.name,
                "status": classify(outcomes[f]) if outcomes[f] else "not-covered",
                "replacements": outcomes[f]} for f in functions]
    counts = {s: sum(r["status"] == s for r in results)
              for s in ("pseudo-tested", "weak", "tested", "not-covered")}
    return {"src": src, "test_command": list(command), "counts": counts, "functions": results}


def render(result: Dict[str, Any]) -> str:
    counts = result["counts"]
    covered = sum(counts.values()) - counts["not-covered"]
    lines = [
        f"Denetlenen fonksiyon: {sum(counts.values())} (testlerin çağırdığı: {covered})",
        f"  Sözde test edilmiş : {counts['pseudo-tested']}",
        f"  Zayıf              : {counts['weak']}",
        f"  Test edilmiş       : {counts['tested']}",
        f"  Hiç çağrılmayan    : {counts['not-covered']}",
    ]
    titles = {"pseudo-tested": "SÖZDE TEST EDİLMİŞ: içi boşaltıldı, hiçbir test fark etmedi",
              "weak": "ZAYIF: bazı sahte dönüş değerlerini testler fark etmedi",
              "not-covered": "HİÇ ÇAĞRILMAYAN: hiçbir test bu fonksiyonu çalıştırmıyor"}
    for status, title in titles.items():
        rows = [r for r in result["functions"] if r["status"] == status]
        if rows:
            lines += ["", title]
        for r in rows:
            survived = [v for v, s in r["replacements"].items() if s == "pass"]
            detail = f"  (fark edilmeyen: return {', '.join(survived)})" if status == "weak" else ""
            lines.append(f"  {r['file']}:{r['line']}  {r['function']}{detail}")
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Sözde test edilmiş fonksiyonları bulur.")
    parser.add_argument("--root", default=".", help="Proje klasörü (varsayılan: bulunulan klasör)")
    parser.add_argument("--src", default="src", help="Denetlenecek klasör veya dosya")
    parser.add_argument("--test-cmd", default=f"{shlex.quote(sys.executable)} -m unittest discover -f -s tests",
                        help="Testleri çalıştıran komut")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    parser.add_argument("--json", metavar="DOSYA", help="Sonucu JSON olarak da yaz")
    parser.add_argument("--fail-on-pseudo", action="store_true",
                        help="Sözde test edilmiş fonksiyon varsa 1 koduyla çık")
    args = parser.parse_args(argv)
    try:
        result = audit(Path(args.root), args.src, shlex.split(args.test_cmd), args.workers)
    except AuditError as err:
        print(f"HATA: {err}", file=sys.stderr)
        return 2
    print(render(result))
    if args.json:
        Path(args.json).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 1 if args.fail_on_pseudo and result["counts"]["pseudo-tested"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
