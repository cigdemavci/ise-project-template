"""SPEC-003: single-human approval mode for check_approvals.py."""
from __future__ import annotations

import copy
import json
import pathlib
import sys
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

HEAD = "a" * 40
OLD = "b" * 40
CREATED = "2026-12-01T09:00:00Z"
LATE = "2026-12-02T10:00:00Z"   # 25 h after CREATED
EARLY = "2026-12-01T11:00:00Z"  # 2 h after CREATED

BASE_POLICY = {
    "levels": {
        "low": {"min_approvals": 1, "groups": []},
        "medium": {"min_approvals": 1, "groups": ["senior"]},
        "high": {"min_approvals": 2, "groups": ["architecture", "security"]},
    },
    "groups": {"senior": ["owner"], "architecture": ["owner"], "security": ["owner"]},
    "maintainers": ["owner"],
    "upgrade_label": "risk:high",
    "downgrade_label_prefix": "risk-override:",
    "agent_accounts": ["lab-agent"],
    "single_human_mode": {
        "enabled": True,
        "levels": ["high"],
        "min_approvals": 1,
        "groups": ["architecture", "security"],
        "independent_review": True,
        "cooling_off_hours": 24,
    },
}


def _policy(enabled: bool = True) -> dict:
    p = copy.deepcopy(BASE_POLICY)
    p["single_human_mode"]["enabled"] = enabled
    return p


def _review(user: str, state: str = "APPROVED", commit: str = HEAD, at: str = LATE) -> dict:
    return {"user": user, "state": state, "commit_id": commit, "submitted_at": at}


def _ir(user: str = "owner", sha: str = HEAD, family: str = "gemini") -> dict:
    return {"user": user, "body": f"Inceleme tamam.\nIndependent-Review: {sha} {family}\n"}


class TestSingleHumanMode(unittest.TestCase):
    def _eval(self, level, reviews, author="lab-agent", policy=None, comments=None, created=CREATED, **kw):
        from scripts.check_approvals import evaluate_approvals

        return evaluate_approvals(
            level,
            reviews,
            author,
            HEAD,
            policy if policy is not None else _policy(),
            pr_created_at=created,
            comments=comments if comments is not None else [_ir()],
            **kw,
        )

    # T1
    def test_disabled_mode_keeps_two_person_rule(self) -> None:
        res = self._eval("high", [_review("owner")], policy=_policy(enabled=False))
        self.assertFalse(res["ok"])
        self.assertEqual(res["mode"], "standard")

    def test_shipped_policy_ships_disabled_and_strict(self) -> None:
        policy = json.loads((REPO_ROOT / ".github" / "approval-policy.json").read_text(encoding="utf-8"))
        shm = policy["single_human_mode"]
        self.assertIs(shm["enabled"], False)
        self.assertEqual(policy["agent_accounts"], [])
        self.assertIs(shm["independent_review"], True)
        self.assertGreaterEqual(shm["cooling_off_hours"], 24)
        self.assertEqual(policy["levels"]["high"]["min_approvals"], 2)

    # T2, T4
    def test_agent_pr_passes_with_one_human_review_and_waiting_period(self) -> None:
        res = self._eval("high", [_review("owner")])
        self.assertTrue(res["ok"], res["messages"])
        self.assertEqual(res["mode"], "single_human")
        self.assertEqual(res["approvers"], ["owner"])

    def test_human_authored_pr_uses_standard_rule(self) -> None:
        res = self._eval("high", [_review("owner")], author="someone-human")
        self.assertFalse(res["ok"])
        self.assertEqual(res["mode"], "standard")

    def test_mode_only_applies_to_listed_levels(self) -> None:
        res = self._eval("medium", [_review("owner")])
        self.assertEqual(res["mode"], "standard")
        self.assertTrue(res["ok"])

    def test_agent_author_match_is_case_insensitive(self) -> None:
        res = self._eval("high", [_review("owner")], author="Lab-Agent")
        self.assertEqual(res["mode"], "single_human")

    # T3
    def test_agent_account_approval_never_counts(self) -> None:
        res = self._eval("low", [_review("lab-agent")], author="student", policy=_policy(enabled=False))
        self.assertFalse(res["ok"])
        self.assertEqual(res["approvers"], [])

    # T4.2 independent review record
    def test_missing_independent_review_fails(self) -> None:
        self.assertFalse(self._eval("high", [_review("owner")], comments=[])["ok"])

    def test_independent_review_for_old_commit_fails(self) -> None:
        self.assertFalse(self._eval("high", [_review("owner")], comments=[_ir(sha=OLD)])["ok"])

    def test_independent_review_by_non_maintainer_or_agent_fails(self) -> None:
        self.assertFalse(self._eval("high", [_review("owner")], comments=[_ir(user="stranger")])["ok"])
        self.assertFalse(self._eval("high", [_review("owner")], comments=[_ir(user="lab-agent")])["ok"])

    def test_independent_review_needs_model_family(self) -> None:
        bare = {"user": "owner", "body": f"Independent-Review: {HEAD}\n"}
        self.assertFalse(self._eval("high", [_review("owner")], comments=[bare])["ok"])

    def test_independent_review_must_be_its_own_line(self) -> None:
        quoted = {"user": "owner", "body": f"> Independent-Review: {HEAD} gemini (template text)"}
        self.assertFalse(self._eval("high", [_review("owner")], comments=[quoted])["ok"])

    # T4.3 waiting period
    def test_approval_inside_waiting_period_does_not_count(self) -> None:
        self.assertFalse(self._eval("high", [_review("owner", at=EARLY)])["ok"])

    def test_unknown_creation_time_fails_closed(self) -> None:
        self.assertFalse(self._eval("high", [_review("owner")], created="")["ok"])

    def test_stale_approval_still_does_not_count(self) -> None:
        self.assertFalse(self._eval("high", [_review("owner", commit=OLD)])["ok"])

    # backwards compatibility: callers without the new keywords
    def test_old_call_signature_still_works(self) -> None:
        from scripts.check_approvals import evaluate_approvals

        policy = copy.deepcopy(BASE_POLICY)
        del policy["single_human_mode"]
        del policy["agent_accounts"]
        res = evaluate_approvals("low", [_review("owner")], "student", HEAD, policy)
        self.assertTrue(res["ok"])
        self.assertEqual(res["mode"], "standard")


class TestFetchContext(unittest.TestCase):
    # T6
    def test_fetch_reads_creation_time_comments_and_review_bodies(self) -> None:
        from scripts import check_approvals as ca

        pr = {"user": {"login": "lab-agent"}, "head": {"sha": HEAD}, "labels": [], "body": "", "created_at": CREATED}

        def fake_paged(url, token):
            if url.endswith("/reviews"):
                return [{"user": {"login": "owner"}, "state": "APPROVED", "commit_id": HEAD,
                         "submitted_at": LATE, "body": f"Independent-Review: {HEAD} gemini"}]
            if url.endswith("/comments"):
                return [{"user": {"login": "owner"}, "body": "bir yorum"}]
            return []

        with mock.patch.object(ca, "_api", return_value=pr), mock.patch.object(ca, "_paged", side_effect=fake_paged):
            ctx = ca.fetch_pr_context("o/r", 1, "t")
        self.assertEqual(ctx["created_at"], CREATED)
        bodies = [c["body"] for c in ctx["comments"]]
        self.assertIn("bir yorum", bodies)
        self.assertIn(f"Independent-Review: {HEAD} gemini", bodies)
        self.assertTrue(all(c["user"] == "owner" for c in ctx["comments"]))


if __name__ == "__main__":
    unittest.main()
