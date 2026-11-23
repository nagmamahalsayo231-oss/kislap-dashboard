"""
tests/test_integrated_risk.py - Unit & Integration Tests for Evidence-Based Risk Decoupling
Geographic Scope: LUZON ONLY (NCR, CAR, Region I to V, MIMAROPA Off-Grid)
"""

import os
import sys
import unittest
import numpy as np
import pandas as pd

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.interruption_forecasting import (
    calculate_supply_shortage_risk,
    evaluate_power_interruption_probability,
    calculate_analytical_interruption_risk,
    run_integrated_interruption_risk_assessment,
    check_training_data_sufficiency,
    INSUFFICIENT_DATA_STATUS
)


class TestIntegratedRisk(unittest.TestCase):
    """Test suite for evidence-based risk decoupling and data sufficiency protocols."""

    def test_supply_shortage_risk_calculation(self):
        """Tests Output A: Statistical Supply Shortage Risk calculation."""
        res = calculate_supply_shortage_risk(
            operating_reserve_mw=1500.0,
            reserve_margin_pct=10.0,
            forecasted_demand_mw=15000.0,
            forecast_error_std_mw=350.0
        )
        self.assertEqual(res["analysis_type"], "SUPPLY SHORTAGE RISK (Scenario/Distributional)")
        self.assertFalse(res["is_empirical_blackout_probability"])
        self.assertEqual(res["shortage_risk_tier"], "LOW SHORTAGE RISK (Adequate Headroom)")
        self.assertLess(res["shortage_probability_pct"], 1.0)  # Z = 1500/350 = 4.28 -> ~0%

    def test_supply_shortage_deficit_escalation(self):
        """Tests that a supply deficit immediately results in CRITICAL DEFICIT."""
        res_deficit = calculate_supply_shortage_risk(
            operating_reserve_mw=-500.0,
            reserve_margin_pct=-3.5,
            forecasted_demand_mw=14500.0,
            forecast_error_std_mw=350.0
        )
        self.assertEqual(res_deficit["shortage_risk_tier"], "CRITICAL DEFICIT (Active Shortfall)")
        self.assertGreater(res_deficit["shortage_probability_pct"], 50.0)

        # Thin reserves below contingency (< 668 MW)
        res_high = calculate_supply_shortage_risk(
            operating_reserve_mw=400.0,
            reserve_margin_pct=2.8,
            forecasted_demand_mw=14000.0,
            forecast_error_std_mw=350.0
        )
        self.assertEqual(res_high["shortage_risk_tier"], "HIGH SHORTAGE RISK")
        self.assertTrue(5.0 <= res_high["shortage_probability_pct"] <= 20.0)

    def test_power_interruption_probability_refusal_protocol(self):
        """Tests Output B formal refusal: when interruption events are insufficient, ML is refused."""
        # Empty DataFrame
        res = evaluate_power_interruption_probability(pd.DataFrame())
        self.assertEqual(res["model_status"], "REFUSED_INSUFFICIENT_DATA")
        self.assertEqual(res["status_label"], INSUFFICIENT_DATA_STATUS)
        self.assertTrue(np.isnan(res["empirical_interruption_probability"]))
        self.assertFalse(res["is_trained"])
        self.assertIn("validation_metrics", res)
        self.assertTrue(np.isnan(res["validation_metrics"]["precision"]))
        self.assertTrue(np.isnan(res["validation_metrics"]["recall"]))
        self.assertTrue(np.isnan(res["validation_metrics"]["f1_score"]))

    def test_no_fabricated_interruption_probability(self):
        """Tests that empirical ML refuses to generate synthetic blackout probabilities on empty data."""
        sufficiency = check_training_data_sufficiency()
        self.assertFalse(sufficiency["is_sufficient"])
        self.assertEqual(sufficiency["status_label"], INSUFFICIENT_DATA_STATUS)
        self.assertEqual(sufficiency["verified_records_count"], 0)

    def test_decoupling_shortage_risk_from_blackout_probability(self):
        """Verifies that supply shortage risk and power interruption probability are two distinct keys and concepts."""
        assessment = run_integrated_interruption_risk_assessment(
            horizon_str="Next 7 Days",
            scenario_name="Moderate"
        )
        self.assertIn("supply_shortage_risk", assessment)
        self.assertIn("power_interruption_probability", assessment)
        self.assertIn("analytical_interruption_risk", assessment)

        # Check Output A characteristics
        shortage = assessment["supply_shortage_risk"]
        self.assertEqual(shortage["analysis_type"], "SUPPLY SHORTAGE RISK (Scenario/Distributional)")
        self.assertFalse(shortage["is_empirical_blackout_probability"])

        # Check Output B characteristics
        interruption = assessment["power_interruption_probability"]
        self.assertEqual(interruption["model_status"], "REFUSED_INSUFFICIENT_DATA")
        self.assertEqual(interruption["status_label"], INSUFFICIENT_DATA_STATUS)
        self.assertTrue(np.isnan(interruption["empirical_interruption_probability"]))

    def test_run_integrated_interruption_risk_assessment_horizons(self):
        """Tests integrated coordinator across horizons and scenarios."""
        for horizon in ["Next 24 Hours", "Next 7 Days", "Next 14 Days", "Next 30 Days"]:
            for scenario in ["Optimistic", "Moderate", "Stressed"]:
                res = run_integrated_interruption_risk_assessment(horizon_str=horizon, scenario_name=scenario)
                self.assertEqual(res["planning_horizon"], horizon)
                self.assertEqual(res["selected_supply_scenario"], scenario)
                self.assertIn("demand_forecast", res)
                self.assertIn("supply_scenario", res)
                self.assertIn("reserve_adequacy", res)

    def test_invalid_inputs_resilience(self):
        """Tests resilience to None, NaN, and invalid inputs."""
        res_null = calculate_supply_shortage_risk(None, None, None)
        self.assertEqual(res_null["shortage_risk_tier"], "INSUFFICIENT DATA")
        self.assertTrue(np.isnan(res_null["shortage_probability_pct"]))

        res_nan = calculate_supply_shortage_risk(np.nan, np.nan, 10000.0)
        self.assertEqual(res_nan["shortage_risk_tier"], "INSUFFICIENT DATA")


if __name__ == "__main__":
    unittest.main()
