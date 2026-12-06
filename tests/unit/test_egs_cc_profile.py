"""Unit tests for the modular EGS-CC / ECSS domain profile (`profiles/egs-cc-ecss/`)."""
import unittest

from scripts.check_egs_cc_gates import (
    check_layer_violations,
    check_procedure_assurance,
    check_service_contract_compat,
    classify_ecss_category,
)
from scripts.classify_risk import classify_changes


class TestEGSCCGates(unittest.TestCase):
    def test_ecss_category_a_blocks_agent_commit(self) -> None:
        cat_a = classify_ecss_category(["src/flight_safety/fdir.py", "docs/readme.md"])
        self.assertEqual(cat_a["ecss_category"], "CAT_A")

        cat_b_core = classify_ecss_category(["src/egs_core/mc_model.py"])
        self.assertEqual(cat_b_core["ecss_category"], "CAT_B")

        cat_b_tmtc = classify_ecss_category(["data/tmtc/telemetry_limits.xml"])
        self.assertEqual(cat_b_tmtc["ecss_category"], "CAT_B")

        cat_c = classify_ecss_category(["src/egs_adaptation/mission_adapter.py"])
        self.assertEqual(cat_c["ecss_category"], "CAT_C")

        cat_d = classify_ecss_category(["docs/notes.md"])
        self.assertEqual(cat_d["ecss_category"], "CAT_D")

    def test_layer_skipping_and_upward_imports_are_blocked(self) -> None:
        # Violation: application skipping adaptation & core directly into infrastructure
        bad_skip = "from src.egs_infra.transport import SocketBus\n"
        v1 = check_layer_violations("src/egs_app/console.py", bad_skip)
        self.assertEqual(len(v1), 1)
        self.assertIn("KATMAN İHLALİ", v1[0])

        # Violation: core depending upward on mission adaptation (OPEN)
        bad_up = "import src.egs_adaptation.custom_mission\n"
        v2 = check_layer_violations("src/egs_core/engine.py", bad_up)
        self.assertEqual(len(v2), 1)
        self.assertIn("KATMAN İHLALİ", v2[0])

        # Valid: adaptation importing core, and core importing infra
        self.assertEqual(check_layer_violations("src/egs_adaptation/open.py", "from src.egs_core.model import MC\n"), [])
        self.assertEqual(check_layer_violations("src/egs_core/bus.py", "from src.egs_infra.net import Bus\n"), [])

    def test_service_contract_backward_compatibility(self) -> None:
        old_src = "def send_telemetry_check(param_id, limit_high):\n    return True\n"
        # Backward-compatible: adds optional parameter with default
        good_new = "def send_telemetry_check(param_id, limit_high, unit='K'):\n    return True\n"
        self.assertEqual(check_service_contract_compat("src/egs_core/services/tm.py", old_src, good_new), [])

        # Breaking: adds new mandatory argument
        bad_new = "def send_telemetry_check(param_id, limit_high, unit):\n    return True\n"
        violations = check_service_contract_compat("src/egs_core/services/tm.py", old_src, bad_new)
        self.assertEqual(len(violations), 1)
        self.assertIn("SÖZLEŞME KIRILMASI", violations[0])

    def test_procedure_requires_formal_conditions_sim_and_operator(self) -> None:
        incomplete = "# PRECONDITIONS: battery_soc >= 40%\n# OPERATOR_APPROVAL: PENDING\nfire_thruster()\n"
        v_bad = check_procedure_assurance("procedures/orbit_adjust.py", incomplete)
        self.assertEqual(len(v_bad), 3)

        complete = "\n".join(
            [
                "# PRECONDITIONS: battery_soc >= 40% AND mode == SUN_POINTING",
                "# POSTCONDITIONS: delta_v_ok OR abort_to_safe_mode",
                "# SIMULATOR_DRY_RUN: PASS (NOS3+cFS run #42)",
                "# OPERATOR_APPROVAL: @flight-director-2026-12-06",
                "execute_burn()",
            ]
        )
        self.assertEqual(check_procedure_assurance("procedures/orbit_adjust.py", complete), [])

    def test_profiles_directory_is_high_risk_governance_protected(self) -> None:
        res = classify_changes(
            ["profiles/egs-cc-ecss/ecss-tailoring.yml"],
            {"profiles/egs-cc-ecss/ecss-tailoring.yml": []},
        )
        self.assertEqual(res["risk_level"], "high")


if __name__ == "__main__":
    unittest.main()
