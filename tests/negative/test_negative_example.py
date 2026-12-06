"""Locked negative tests — verifies invalid inputs fail explicitly (no symptom suppression)."""

import unittest
from src.example_module import pass_power_k


class TestPassPowerKNegative(unittest.TestCase):
    def test_rejects_probability_above_one(self) -> None:
        with self.assertRaises(ValueError):
            pass_power_k(1.05, 3)

    def test_rejects_negative_probability(self) -> None:
        with self.assertRaises(ValueError):
            pass_power_k(-0.1, 3)

    def test_rejects_non_positive_k(self) -> None:
        with self.assertRaises(ValueError):
            pass_power_k(0.9, 0)
        with self.assertRaises(ValueError):
            pass_power_k(0.9, -2)

    def test_rejects_boolean_as_k(self) -> None:
        with self.assertRaises(ValueError):
            pass_power_k(0.9, True)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
