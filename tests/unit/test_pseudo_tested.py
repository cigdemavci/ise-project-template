"""Unit tests for tools/pseudo_tested.py."""
from __future__ import annotations

import ast
import contextlib
import io
import os
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

from tools.pseudo_tested import (
    AuditError, audit, find_functions, main, mutate, render, replacement_values, run_tests)

COMMAND = [sys.executable, "-m", "unittest", "discover", "-f", "-s", "tests"]

SRC = '''
    import time

    def add(a: int, b: int) -> int:
        return a + b

    def ignored(a: int) -> int:
        """Called by a test that checks nothing."""
        return a * 2

    def is_even(n: int) -> bool:
        return n % 2 == 0

    def never_called():
        return 5

    def numbers(n):
        for i in range(n):
            yield i

    def wait(state):
        state["done"] = True

    def wait_until_done(state):
        wait(state)
        while not state.get("done"):
            time.sleep(0.01)

    class Box:
        def __init__(self):
            self.items = []

        def put(self, item):
            self.items.append(item)

        def todo(self):
            raise NotImplementedError
'''
TESTS = '''
    import unittest
    from src import lib

    class T(unittest.TestCase):
        def test_all(self):
            self.assertEqual(lib.add(2, 3), 5)
            lib.ignored(4)
            self.assertTrue(lib.is_even(2))
            self.assertEqual(list(lib.numbers(2)), [0, 1])
            lib.wait_until_done({})
            lib.Box().put(1)
'''


def make_project(folder: str, src: str = SRC, tests: str = TESTS) -> Path:
    root = Path(folder)
    for name, text in (("src/lib.py", src), ("tests/test_lib.py", tests)):
        (root / name).parent.mkdir(exist_ok=True)
        (root / name).write_text(textwrap.dedent(text), encoding="utf-8")
    return root


class TestAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_project(tmp)
            before = (root / "src/lib.py").read_bytes()
            cls.result = audit(root, "src", COMMAND, workers=4, min_timeout=3.0)
            cls.unchanged = before == (root / "src/lib.py").read_bytes()
        cls.by_name = {f["function"]: f for f in cls.result["functions"]}

    def test_statuses(self):
        expected = {"add": "tested", "ignored": "pseudo-tested", "is_even": "weak",
                    "never_called": "not-covered", "numbers": "tested", "wait": "tested",
                    "wait_until_done": "pseudo-tested", "Box.__init__": "tested",
                    "Box.put": "pseudo-tested"}
        self.assertEqual({n: f["status"] for n, f in self.by_name.items()}, expected)

    def test_weak_result_names_the_surviving_value(self):
        self.assertEqual(self.by_name["is_even"]["replacements"], {"True": "pass", "False": "fail"})

    def test_infinite_loop_counts_as_detected(self):
        self.assertEqual(self.by_name["wait"]["replacements"], {"None": "timeout"})

    def test_project_is_not_modified(self):
        self.assertTrue(self.unchanged)

    def test_report_lists_problem_functions_only(self):
        text = render(self.result)
        self.assertIn("src/lib.py:7  ignored", text)
        self.assertNotIn("  add", text)


class TestUntrustworthyRuns(unittest.TestCase):
    def test_failing_baseline_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_project(tmp, tests="import unittest\nclass T(unittest.TestCase):\n"
                                           "    def test_x(self):\n        self.fail()\n")
            with self.assertRaises(AuditError):
                audit(root, "src", COMMAND)

    def test_tests_that_reach_nothing_are_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(AuditError):
                audit(make_project(tmp), "src", [sys.executable, "-c", "pass"])

    def test_src_outside_project_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(AuditError):
                audit(make_project(tmp), "..", COMMAND)

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_project(tmp, "def f(x):\n    print(x)\n",
                                "import unittest\nfrom src import lib\nclass T(unittest.TestCase):\n"
                                "    def test_x(self):\n        lib.f(1)\n")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(["--root", tmp]), 0)
                self.assertEqual(main(["--root", tmp, "--fail-on-pseudo"]), 1)
                self.assertEqual(main(["--root", str(root), "--src", "missing"]), 2)


class TestIsolation(unittest.TestCase):
    def test_same_size_replacements_are_not_hidden_by_stale_bytecode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_project(tmp, "def f(x) -> int:\n    return x + 1\n",
                                "import unittest\nfrom src import lib\nclass T(unittest.TestCase):\n"
                                "    def test_x(self):\n        self.assertEqual(lib.f(0), 1)\n")
            result = audit(root, "src", COMMAND)
        self.assertEqual(result["functions"][0]["replacements"], {"0": "fail", "1": "pass"})

    def test_python_settings_of_the_project_are_left_alone(self):
        code = "import os, sys; sys.exit('PYTHONDONTWRITEBYTECODE' in os.environ)"
        env = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(run_tests(Path(tmp), [sys.executable, "-c", code], 30)[0], "pass")


class TestUnannotatedCode(unittest.TestCase):
    def test_run_time_type_reveals_an_unchecked_string(self):
        # Found on a real project: None and True crash label().upper(), but any string goes unnoticed.
        src = """
            def label(name):
                return name.strip()

            def show(name):
                print(label(name).upper())
                return 3
        """
        tests = """
            import unittest
            from src import lib

            class T(unittest.TestCase):
                def test_show(self):
                    self.assertEqual(lib.show(" a "), 3)
        """
        with tempfile.TemporaryDirectory() as tmp:
            result = audit(make_project(tmp, src, tests), "src", COMMAND)
        found = {f["function"]: f for f in result["functions"]}
        self.assertEqual(found["label"]["replacements"], {"''": "pass", "'A'": "pass"})
        self.assertEqual(found["label"]["status"], "pseudo-tested")
        self.assertEqual(found["show"]["replacements"], {"0": "fail", "1": "fail"})

    def test_test_files_are_not_audited(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual({f.path for f in find_functions(make_project(tmp), ".")}, {"src/lib.py"})


class TestMutation(unittest.TestCase):
    def values(self, code):
        return replacement_values(ast.parse(textwrap.dedent(code)).body[0])

    def test_values_follow_annotation(self):
        self.assertEqual(self.values("def f(x) -> 'List[int]':\n    return x"), ("[]",))
        self.assertEqual(self.values("def f(x) -> str:\n    return x"), ("''", "'A'"))
        self.assertEqual(self.values("def f(x):\n    return x"), ("None", "True"))
        self.assertEqual(self.values("def f(x) -> int:\n    print(x)"), ("None",))

    def test_equivalent_replacement_is_dropped(self):
        self.assertEqual(self.values("def f() -> bool:\n    return True"), ("False",))

    def test_nested_function_does_not_decide_the_return_type(self):
        self.assertEqual(self.values("def f(x):\n    def g():\n        return 1\n    x(g)"), ("None",))

    def test_mutate_keeps_docstring_decorator_and_other_functions(self):
        code = "@dec\ndef f(x):\n    '''doc'''\n    return x\n\ndef g():\n    return 2\n"
        out = mutate(code, 2, "None")
        self.assertIn("@dec", out)
        self.assertIn("doc", out)
        self.assertIn("return None", out)
        self.assertNotIn("return x", out)
        self.assertIn("return 2", out)

    def test_stubs_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_project(tmp, "def a():\n    pass\n\ndef b():\n    '''doc'''\n    ...\n\ndef c(x):\n    return x\n")
            self.assertEqual([f.name for f in find_functions(root, "src")], ["c"])


if __name__ == "__main__":
    unittest.main()
