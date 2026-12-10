"""PR body says ai-generated/ai-assisted: the commits must record AI involvement.

Either a `Model-ID:` trailer or an AI `Co-Authored-By:` line counts as that record.
A PR that declares AI work but whose commits carry neither is still a mismatch.
"""

from __future__ import annotations

import pathlib
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.verify_provenance_trailer import commits_record_ai


class CommitsRecordAI(unittest.TestCase):
    def test_model_id_trailer_counts(self):
        self.assertTrue(commits_record_ai(["fix\n\nModel-ID: some-model\n"]))

    def test_ai_coauthor_line_counts(self):
        msg = "fix\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n"
        self.assertTrue(commits_record_ai([msg]))

    def test_human_coauthor_does_not_count(self):
        msg = "fix\n\nCo-Authored-By: Ayse Yilmaz <ayse@example.org>\n"
        self.assertFalse(commits_record_ai([msg]))

    def test_no_record_is_mismatch(self):
        self.assertFalse(commits_record_ai(["fix\n", "docs: update\n"]))

    def test_any_commit_is_enough(self):
        msgs = ["fix\n", "feat\n\nCo-Authored-By: GitHub Copilot <x@y>\n"]
        self.assertTrue(commits_record_ai(msgs))


if __name__ == "__main__":
    unittest.main()
