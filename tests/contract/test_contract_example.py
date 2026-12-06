"""Locked contract tests — DO NOT modify via agent without explicit human approval."""

import unittest
from src.example_module import pass_power_k


class TestPassPowerKContract(unittest.TestCase):
    def test_single_trial_equals_rate(self) -> None:
        self.assertAlmostEqual(pass_power_k(0.85, 1), 0.85)

    def test_multi_trial_reliability_decay(self) -> None:
        # 0.90^5 = 0.59049: high single-run success still yields <60% 5-run reliability
        self.assertAlmostEqual(pass_power_k(0.90, 5), 0.59049, places=5)

    def test_perfect_and_zero_boundaries(self) -> None:
        self.assertEqual(pass_power_k(1.0, 8), 1.0)
        self.assertEqual(pass_power_k(0.0, 8), 0.0)


if __name__ == "__main__":
    unittest.main()
# temporary negative CI verification probe (will be closed without merge)
