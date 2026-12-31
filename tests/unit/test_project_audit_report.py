"""SPEC-006 acceptance tests: monthly project audit report (tests first, D3)."""
import datetime as dt
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from scripts.project_audit_report import (  # noqa: E402
    GATE_CHECKS,
    commits_in_period,
    derive_findings,
    expected_runs,
    overall_status,
    previous_month,
    render_report,
)

CI, APPROVAL, SAST = GATE_CHECKS
GREEN = {CI: "success", APPROVAL: "success", SAST: "success"}
PERIOD = {"since": "2026-12-01", "until": "2026-12-31", "label": "2026-12"}
CLEAN_METRICS = {"overall": {"commit_count": 10, "missing_spec_rate": 0.1, "locked_test_touches": 0, "revert_rate": 0.0,
                             "rework_rate_7d": 0.2, "test_touch_rate": 0.5, "median_diff_lines": 50, "p90_diff_lines": 200},
                 "by_provenance": {"ai-generated": {"commit_count": 6}, "human-authored": {"commit_count": 4},
                                   "untagged": {"commit_count": 0}}}


def clean_data(**over):
    data = {
        "repo": "o/r",
        "period": PERIOD,
        "generated_at": "2027-01-02T06:23:00Z",
        "main_sha": "abc1234",
        "setup": {"findings": []},
        "prs": {"merged": [{"number": 5, "title": "t", "url": "u5", "merged_at": "2026-12-06T10:00:00Z",
                            "risk_level": "high", "risk_source": "artifact", "checks": dict(GREEN), "approvals": 2}],
                "open_stale": []},
        "metrics": CLEAN_METRICS,
        "drift": {"flagged_modules": [], "issue": None},
        "ledger": {"entries": [{"audit": "drift", "status": "ok", "date": f"2026-12-{d:02d}"} for d in (7, 14, 21, 28)]
                   + [{"audit": "setup", "status": "ok", "date": f"2026-12-{d:02d}"} for d in (7, 14, 21, 28)]
                   + [{"audit": "fn-sample", "status": "skip", "date": "2026-12-01"}],
                   "expected": {"drift": 4, "setup": 4, "fn-sample": 1}},
        "classifier_csv": {"rows": [], "sampled": False},
    }
    data.update(over)
    return data


def codes(findings):
    return [f["code"] for f in findings]


class TestPeriod(unittest.TestCase):
    def test_previous_calendar_month(self):
        self.assertEqual(previous_month(dt.date(2027, 1, 2)), ("2026-12-01", "2026-12-31", "2026-12"))
        self.assertEqual(previous_month(dt.date(2027, 3, 2)), ("2027-02-01", "2027-02-28", "2027-02"))

    def test_expected_runs_counts_mondays_and_first_days(self):
        self.assertEqual(expected_runs("2026-12-01", "2026-12-31"), {"drift": 4, "setup": 4, "fn-sample": 1})
        self.assertEqual(expected_runs("2026-12-15", "2026-12-20"), {"drift": 0, "setup": 0, "fn-sample": 0})

    def test_commits_filtered_by_period(self):
        ts = lambda s: int(dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp())  # noqa: E731
        commits = [{"sha": "a", "timestamp": ts("2026-11-30T23:59:59")},
                   {"sha": "b", "timestamp": ts("2026-12-01T00:00:00")},
                   {"sha": "c", "timestamp": ts("2026-12-31T23:59:59")},
                   {"sha": "d", "timestamp": ts("2027-01-01T00:00:00")}]
        self.assertEqual([c["sha"] for c in commits_in_period(commits, "2026-12-01", "2026-12-31")], ["b", "c"])


class TestFindings(unittest.TestCase):
    def test_clean_project_has_no_findings_and_is_good(self):
        findings = derive_findings(clean_data())
        self.assertEqual(findings, [])
        self.assertEqual(overall_status(findings), "iyi")

    def test_setup_error_is_critical(self):
        data = clean_data(setup={"findings": [{"level": "error", "code": "BRANCH_UNPROTECTED", "message": "m"}]})
        findings = derive_findings(data)
        self.assertEqual(findings[0]["code"], "SETUP_ERROR")
        self.assertEqual(findings[0]["severity"], "kritik")
        self.assertEqual(overall_status(findings), "kritik")

    def test_setup_warning_is_medium(self):
        data = clean_data(setup={"findings": [{"level": "warning", "code": "CODEOWNERS_SINGLE_OWNER", "message": "m"}]})
        findings = derive_findings(data)
        self.assertEqual([(f["code"], f["severity"]) for f in findings], [("SETUP_WARNING", "orta")])
        self.assertEqual(overall_status(findings), "dikkat")

    def test_merged_with_red_or_missing_gate(self):
        red = dict(GREEN, **{APPROVAL: "failure"})
        merged = [{"number": 7, "title": "x", "url": "u7", "merged_at": "2026-12-10T00:00:00Z", "risk_level": "high",
                   "risk_source": "artifact", "checks": red, "approvals": 1},
                  {"number": 8, "title": "y", "url": "u8", "merged_at": "2026-12-11T00:00:00Z", "risk_level": "low",
                   "risk_source": "recomputed", "checks": {}, "approvals": 1}]
        findings = derive_findings(clean_data(prs={"merged": merged, "open_stale": []}))
        by_code = {f["code"]: f for f in findings}
        self.assertEqual(by_code["MERGED_WITH_RED_GATE"]["severity"], "yüksek")
        self.assertIn("#7", by_code["MERGED_WITH_RED_GATE"]["detail"])
        self.assertIn(APPROVAL, by_code["MERGED_WITH_RED_GATE"]["detail"])
        self.assertEqual(by_code["MERGED_WITHOUT_GATE"]["severity"], "orta")
        self.assertIn("#8", by_code["MERGED_WITHOUT_GATE"]["detail"])

    def test_process_metrics_rules(self):
        metrics = {"overall": dict(CLEAN_METRICS["overall"], locked_test_touches=1, missing_spec_rate=0.4),
                   "by_provenance": {"untagged": {"commit_count": 3}}}
        found = set(codes(derive_findings(clean_data(metrics=metrics))))
        self.assertTrue({"LOCKED_TEST_TOUCHED", "MISSING_SPEC_REF", "UNTAGGED_PROVENANCE"} <= found)

    def test_drift_rules(self):
        drift = {"flagged_modules": [{"module": ".github", "agent_share": 0.55}],
                 "issue": {"number": 27, "url": "u27", "open": True, "age_days": 16}}
        findings = {f["code"]: f for f in derive_findings(clean_data(drift=drift))}
        self.assertEqual(findings["DRIFT_FLAGGED"]["severity"], "orta")
        self.assertEqual(findings["DRIFT_REVIEW_OVERDUE"]["severity"], "yüksek")
        self.assertIn("u27", findings["DRIFT_REVIEW_OVERDUE"]["evidence"])

    def test_audit_execution_rules(self):
        ledger = {"entries": [{"audit": "drift", "status": "ok", "date": "2026-12-07"},
                              {"audit": "setup", "status": "fail", "date": "2026-12-07"}],
                  "expected": {"drift": 4, "setup": 4, "fn-sample": 1}}
        findings = derive_findings(clean_data(ledger=ledger))
        missing = [f for f in findings if f["code"] == "AUDIT_RUN_MISSING"]
        self.assertEqual({m["detail"].split(":")[0] for m in missing}, {"drift", "setup", "fn-sample"})
        self.assertIn("AUDIT_RUN_FAILED", codes(findings))

    def test_classifier_rules(self):
        rows = [{"audit_date": "2026-12-03", "pr_number": "1", "false_negative": "true"}]
        found = codes(derive_findings(clean_data(classifier_csv={"rows": rows, "sampled": True})))
        self.assertIn("FN_FOUND", found)
        pending = codes(derive_findings(clean_data(classifier_csv={"rows": [], "sampled": True})))
        self.assertEqual(pending, ["FN_REVIEW_PENDING"])

    def test_stale_pr_is_low(self):
        stale = [{"number": 8, "title": "t", "url": "u8", "age_days": 18}]
        findings = derive_findings(clean_data(prs={"merged": [], "open_stale": stale}))
        self.assertEqual([(f["code"], f["severity"]) for f in findings], [("STALE_PR", "düşük")])
        self.assertEqual(overall_status(findings), "iyi")

    def test_unreadable_sources_do_not_create_findings(self):
        data = clean_data(setup=None, prs=None, metrics=None, drift=None, ledger=None, classifier_csv=None)
        self.assertEqual(derive_findings(data), [])

    def test_findings_are_sorted_by_severity(self):
        data = clean_data(setup={"findings": [{"level": "warning", "code": "W", "message": "m"},
                                              {"level": "error", "code": "E", "message": "m"}]},
                          prs={"merged": [], "open_stale": [{"number": 8, "title": "t", "url": "u8", "age_days": 18}]})
        self.assertEqual([f["severity"] for f in derive_findings(data)], ["kritik", "orta", "düşük"])


class TestRender(unittest.TestCase):
    def test_report_has_all_sections_and_evidence(self):
        data = clean_data(setup={"findings": [{"level": "warning", "code": "CODEOWNERS_SINGLE_OWNER", "message": "m"}]})
        text = render_report(data, derive_findings(data))
        for heading in ("Özet", "Kapıların Bağlayıcılığı", "Dönemde Birleşen PR'lar", "Köken ve Süreç Uyumu",
                        "Mimari Sürüklenme", "Denetim Yürütme Kaydı", "Sınıflandırıcı Örneklemi",
                        "Bulgular ve Öneriler", "Yöntem ve Sınırlar"):
            self.assertIn(heading, text)
        self.assertIn("2026-12-01 – 2026-12-31", text)
        self.assertIn("dikkat", text)
        self.assertIn("[#5](u5)", text)
        self.assertIn("SETUP_WARNING", text)
        self.assertIn("abc1234", text)

    def test_unreadable_source_is_stated(self):
        text = render_report(clean_data(metrics=None), [])
        self.assertIn("okunamadı", text)

    def test_recomputed_level_is_marked(self):
        merged = [dict(clean_data()["prs"]["merged"][0], risk_source="recomputed")]
        text = render_report(clean_data(prs={"merged": merged, "open_stale": []}), [])
        self.assertIn("yeniden hesaplandı", text)


class TestWorkflow(unittest.TestCase):
    def test_monthly_workflow_publishes_report(self):
        with open(os.path.join(ROOT, ".github", "workflows", "project-audit-report.yml"), encoding="utf-8") as f:
            live = f.read()
        with open(os.path.join(ROOT, "docs", "ci", "project-audit-report.yml"), encoding="utf-8") as f:
            self.assertEqual(live, f.read())
        for needle in ("schedule:", "workflow_dispatch:", "project_audit_report.py", "audit_ledger.py record",
                       "group: ise-audit-ledger", "checks: read", "fetch-depth: 0", "upload-artifact"):
            self.assertIn(needle, live)


if __name__ == "__main__":
    unittest.main()
