"""Unit tests for the Appendix H protocol v2 analysis."""
from __future__ import annotations

import unittest

from experiments.appendix_h.paired_analysis import analyze, estimate, mcnemar_exact, pilot_summary, plan_prs, simulate


def make_rows(n_tasks=40, detect=lambda task, producer, critic: critic != producer):
    rows = []
    for t in range(n_tasks):
        for producer in ("A", "B"):
            for label in ("defective", "clean"):
                for critic in ("A", "B"):
                    hit = label == "defective" and bool(detect(t, producer, critic))
                    rows.append({"pr_id": f"{t}-{producer}-{label}", "task_id": f"T{t}",
                                 "producer": producer, "critic": critic, "rep": 1,
                                 "label": label, "detected": hit, "blocked": hit})
    return rows


class TestEstimate(unittest.TestCase):
    def test_hand_computed_example(self):
        # A: mean(1, 0) = .5; B: mean(1, 1) = 1; delta = .75
        # clusters: T1 = .5/4 + 0, T2 = -.5/4 + 0 -> se = sqrt(2 * 2 * .125**2) = .25
        res = estimate([("T1", "A", 1), ("T2", "A", 0), ("T1", "B", 1), ("T2", "B", 1)])
        self.assertAlmostEqual(res["delta"], 0.75)
        self.assertAlmostEqual(res["se"], 0.25)
        self.assertFalse(res["inference_ok"])

    def test_critic_capability_cancels_even_with_unequal_strata(self):
        units = [(f"T{i}", "A", 1.0) for i in range(90)] + [(f"T{i}", "B", -1.0) for i in range(10)]
        self.assertAlmostEqual(estimate(units)["delta"], 0.0)

    def test_single_producer_is_rejected(self):
        with self.assertRaises(ValueError):
            estimate([("T1", "A", 1.0), ("T2", "A", 0.0)])


class TestAnalyze(unittest.TestCase):
    def test_general_capability_is_not_reported_as_match_effect(self):
        res = analyze(make_rows(detect=lambda t, p, c: c == "B"))
        self.assertAlmostEqual(res["primary_match_effect"]["delta"], 0.0)

    def test_match_effect_and_false_blocks(self):
        res = analyze(make_rows(detect=lambda t, p, c: c != p and t % 2 == 0))
        self.assertAlmostEqual(res["primary_match_effect"]["delta"], 0.5)
        self.assertLess(res["primary_match_effect"]["p_value"], 0.001)
        self.assertEqual(res["false_block_rate"], {"same": 0.0, "cross": 0.0})

    def test_invalid_designs_are_rejected(self):
        rows = make_rows(3)
        bad = {
            "missing cell": rows[1:],
            "duplicate": rows + [rows[0]],
            "string boolean": [dict(rows[0], detected="false")] + rows[1:],
            "changing label": [dict(rows[0], label="clean")] + rows[1:],
            "unequal repetitions": rows + [dict(rows[0], rep=2)],
        }
        for name, data in bad.items():
            with self.subTest(name), self.assertRaises(ValueError):
                analyze(data)


class TestPlanningAndSimulation(unittest.TestCase):
    def test_pilot_summary_hides_direction(self):
        cross_better = pilot_summary(make_rows(detect=lambda t, p, c: c != p))
        same_better = pilot_summary(make_rows(detect=lambda t, p, c: c == p))
        self.assertEqual(cross_better, same_better)
        self.assertEqual(cross_better["discordance"], 1.0)

    def test_mcnemar_known_values(self):
        self.assertAlmostEqual(mcnemar_exact(0, 5), 0.0625)
        self.assertEqual(mcnemar_exact(0, 0), 1.0)

    def test_plan(self):
        # (1.95996 + 0.84162)^2 * (.30 - .01) / .01 = 227.6
        self.assertEqual(plan_prs(0.10, 0.30), 228)
        with self.assertRaises(ValueError):
            plan_prs(0.30, 0.10)

    def test_capability_gap_misleads_v1_but_not_v2(self):
        res = simulate(300, 100, capability=0.15, match=0.0, reps=1, seed=1)
        self.assertGreater(res["v1_single_producer_z"], 0.5)
        self.assertLess(res["v2_two_sided_rejection"], 0.10)


if __name__ == "__main__":
    unittest.main()
