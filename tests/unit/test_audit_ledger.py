"""Audit ledger: every scheduled audit leaves a durable, linkable record (tests first, D3).

Covers scripts/audit_ledger.py (ledger entries, drift follow-up, setup issue decision)
and scripts/sample_classifier_fn.py (monthly low-risk FN sample that survives the
90-day artifact limit of public repositories by recomputing the risk level from git).
"""
import os
import random
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from scripts.audit_ledger import (  # noqa: E402
    DRIFT_CLEAN_MARKER,
    drift_followup_body,
    drift_followup_needed,
    ledger_entry,
    parse_entries,
    setup_issue_action,
    truncate_summary,
)
from scripts.sample_classifier_fn import build_sample, recompute_level, render_issue  # noqa: E402

RUN = "https://github.com/o/r/actions/runs/1"


class TestLedgerEntry(unittest.TestCase):
    def test_entry_is_machine_readable_and_links_the_run(self):
        body = ledger_entry("drift", "warn", "3 modül eşiği aştı", RUN, "2026-12-28")
        self.assertIn(RUN, body)
        self.assertIn("3 modül eşiği aştı", body)
        self.assertEqual(parse_entries([body]), [{"audit": "drift", "status": "warn", "date": "2026-12-28"}])

    def test_clean_result_is_recorded_too(self):
        body = ledger_entry("setup", "ok", "Bulgu yok.", RUN, "2026-12-28")
        self.assertEqual(parse_entries([body])[0]["status"], "ok")

    def test_unknown_status_is_rejected(self):
        with self.assertRaises(ValueError):
            ledger_entry("drift", "green", "", RUN, "2026-12-28")

    def test_parse_ignores_comments_without_marker(self):
        entries = parse_entries(["insan yorumu", ledger_entry("fn-sample", "skip", "örnek yok", RUN, "2027-01-01")])
        self.assertEqual([e["audit"] for e in entries], ["fn-sample"])

    def test_long_summary_is_truncated_with_note(self):
        text = "\n".join(f"satır {i}" for i in range(50))
        out = truncate_summary(text, max_lines=10)
        self.assertEqual(len(out.splitlines()), 11)
        self.assertIn("40 satır daha", out)
        self.assertEqual(truncate_summary("kısa", max_lines=10), "kısa")


class TestDriftFollowup(unittest.TestCase):
    def test_clean_week_asks_for_human_review_once(self):
        self.assertTrue(drift_followup_needed(0, ["⚠️ rapor"]))
        self.assertTrue(drift_followup_needed(0, []))
        already = ["⚠️ rapor", drift_followup_body(RUN)]
        self.assertFalse(drift_followup_needed(0, already))

    def test_flagged_week_does_not_post_followup(self):
        self.assertFalse(drift_followup_needed(2, ["⚠️ rapor"]))

    def test_new_flag_after_followup_rearms_it(self):
        comments = ["⚠️ rapor", drift_followup_body(RUN), "⚠️ yeni rapor"]
        self.assertTrue(drift_followup_needed(0, comments))

    def test_followup_never_claims_review_was_done(self):
        body = drift_followup_body(RUN)
        self.assertIn(DRIFT_CLEAN_MARKER, body)
        self.assertIn("insan", body.lower())
        self.assertNotIn("otomatik kapatıldı", body)


class TestSetupIssueAction(unittest.TestCase):
    def test_errors_fail_and_open_issue(self):
        self.assertEqual(setup_issue_action([{"level": "error"}], existing=False), "fail")

    def test_warnings_open_issue_without_failing(self):
        self.assertEqual(setup_issue_action([{"level": "warning"}], existing=False), "upsert")

    def test_clean_closes_existing_issue(self):
        self.assertEqual(setup_issue_action([], existing=True), "close")
        self.assertEqual(setup_issue_action([], existing=False), "none")


PRS = [
    {"number": 1, "title": "a", "url": "u1"},
    {"number": 2, "title": "b", "url": "u2"},
    {"number": 3, "title": "c", "url": "u3"},
    {"number": 4, "title": "d", "url": "u4"},
]


class TestClassifierFnSample(unittest.TestCase):
    def test_artifact_level_wins_and_missing_artifacts_are_recomputed(self):
        recomputed = {3: "low", 4: None}
        result = build_sample(PRS, {"1": "low", "2": "high"}, lambda pr: recomputed[pr["number"]], k=5,
                              rng=random.Random(0))
        sources = {c["number"]: c["source"] for c in result["candidates"]}
        self.assertEqual(sources, {1: "artifact", 3: "recomputed"})
        self.assertEqual(result["unknown"], [4])
        self.assertEqual(len(result["sample"]), 2)

    def test_sample_is_capped_at_k(self):
        result = build_sample(PRS, {}, lambda pr: "low", k=2, rng=random.Random(1))
        self.assertEqual(len(result["candidates"]), 4)
        self.assertEqual(len(result["sample"]), 2)

    def test_empty_month_still_renders_a_record(self):
        result = build_sample(PRS, {}, lambda pr: "high", k=5, rng=random.Random(0))
        text = render_issue(result, "2027-01")
        self.assertEqual(result["sample"], [])
        self.assertIn("2027-01", text)
        self.assertIn("düşük riskli PR yok", text)

    def test_rendered_sample_shows_source_and_csv_instruction(self):
        result = build_sample(PRS[:1], {}, lambda pr: "low", k=5, rng=random.Random(0))
        text = render_issue(result, "2027-01")
        self.assertIn("- [ ] PR #1", text)
        self.assertIn("yeniden hesaplandı", text)
        self.assertIn("docs/metrics/classifier-audit.csv", text)


def _git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class TestRecomputeLevel(unittest.TestCase):
    def test_recomputes_from_merge_commit_when_head_is_gone(self):
        with tempfile.TemporaryDirectory() as d:
            _git(d, "init", "-q", "-b", "main")
            _git(d, "config", "user.email", "t@example.invalid")
            _git(d, "config", "user.name", "t")
            with open(os.path.join(d, "README.md"), "w", encoding="utf-8") as f:
                f.write("x\n")
            _git(d, "add", ".")
            _git(d, "commit", "-q", "-m", "init")
            with open(os.path.join(d, "README.md"), "a", encoding="utf-8") as f:
                f.write("y\n")
            _git(d, "commit", "-q", "-am", "docs")
            sha = _git(d, "rev-parse", "HEAD")
            pr = {"number": 9, "merge_commit_sha": sha, "head_sha": "0" * 40, "base_sha": "0" * 40}
            self.assertEqual(recompute_level(pr, cwd=d, classifier=os.path.join(ROOT, "scripts", "classify_risk.py")),
                             "low")

    def test_unknown_commit_returns_none(self):
        with tempfile.TemporaryDirectory() as d:
            _git(d, "init", "-q")
            pr = {"number": 9, "merge_commit_sha": "f" * 40, "head_sha": "f" * 40, "base_sha": "f" * 40}
            self.assertIsNone(recompute_level(pr, cwd=d, classifier=os.path.join(ROOT, "scripts", "classify_risk.py")))


class TestWorkflowsUseLedger(unittest.TestCase):
    def _read(self, *parts):
        with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
            return f.read()

    def test_live_and_docs_copies_are_identical_and_record_to_ledger(self):
        for name in ("scheduled-audits.yml", "setup-check.yml"):
            live = self._read(".github", "workflows", name)
            self.assertEqual(live, self._read("docs", "ci", name), name)
            self.assertIn("audit_ledger.py record", live, name)
            self.assertIn("group: ise-audit-ledger", live, name)

    def test_fn_audit_uses_sampler_with_full_history(self):
        wf = self._read(".github", "workflows", "scheduled-audits.yml")
        self.assertIn("sample_classifier_fn.py", wf)
        self.assertIn("drift-followup", wf)


if __name__ == "__main__":
    unittest.main()
