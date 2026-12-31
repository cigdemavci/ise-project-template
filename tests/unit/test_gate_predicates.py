"""Cases that tools/pseudo_tested.py reported as unchecked in the assurance scripts."""
from __future__ import annotations

import math
import unittest

from scripts.analyze_appendix_h import cohens_h
from scripts.check_dependencies import is_manifest, parse_added_packages_from_diff
from scripts.scan_secret_content import is_placeholder, scan_diff_text


class TestGatePredicates(unittest.TestCase):
    def test_documentation_is_not_a_dependency_manifest(self):
        self.assertTrue(is_manifest("requirements.txt"))
        self.assertFalse(is_manifest("docs/notes.md"))
        diff = "diff --git a/docs/notes.md b/docs/notes.md\n+++ b/docs/notes.md\n@@ -0,0 +1 @@\n+requests==2.0\n"
        self.assertEqual(parse_added_packages_from_diff(diff), {})

    def test_placeholder_secret_is_not_reported(self):
        value = 'api_key = "EXAMPLE_PLACEHOLDER_VALUE"'
        self.assertTrue(is_placeholder(value))
        diff = f"diff --git a/a.py b/a.py\n+++ b/a.py\n@@ -0,0 +1 @@\n+{value}\n"
        self.assertEqual(scan_diff_text(diff), [])

    def test_cohens_h_known_values(self):
        self.assertAlmostEqual(cohens_h(1.0, 0.0), math.pi, places=3)
        self.assertEqual(cohens_h(0.5, 0.5), 0.0)


if __name__ == "__main__":
    unittest.main()
