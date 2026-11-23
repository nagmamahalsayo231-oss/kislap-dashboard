"""
tests/test_integrated_risk_engine.py
Comprehensive Unit & Integration Test Suite for Step 17:
Integrated Electricity Shortage and Interruption Prediction System

Geographic Scope: LUZON ONLY (NCR, CAR, Region I to V, MIMAROPA Off-Grid)
Strictly Excludes: Visayas Grid and Mindanao Grid
"""

import os
import sys
import unittest
import numpy as np
import pandas as pd

# Root path configuration
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from src.integrated_risk_engine import (
    calculate_supply_demand_balance,
    calculate_reserve_margin_pct,
    classify_grid_shortage_risk,
    evaluate_shortage_probability,
    get_compatible_demand_forecast,
    get_compatible_supply_forecast,
    get_distribution_interruption_status,
    get_weather_risk_assessment,
    get_generation_constraints_summary,
    run_integrated_risk_assessment,
    generate_integrated_risk_map,
    SUPPORTED_HORIZONS,
    INSUFFICIENT_COMPATIBLE_DATA_STATUS,
    PROBABILITY_NOT_VALIDATED_STATUS,
    INSUFFICIENT_INTERRUPTION_TRAINING_STATUS,
    SHORTAGE_RISK_TIERS
)


class TestIntegratedRiskEngine(unittest.TestCase):
    """Rigorous test suite for KISLAP Step 17 Integrated Risk Engine."""

    # 1. Supply-Demand Balance Calculations
    def test_supply_demand_balance_calculations(self):
        """Verifies deterministic supply-demand balance arithmetic across positive and negative states."""
        # Supply > Demand
        bal = calculate_supply_demand_balance(16000.0, 13000.0)
        self.assertEqual(bal, 3000.0)

        # Supply < Demand (Deficit)
        bal_def = calculate_supply_demand_balance(12500.0, 13500.0)
        self.assertEqual(bal_def, -1000.0)

        # Zero balance
        bal_zero = calculate_supply_demand_balance(13000.0, 13000.0)
        self.assertEqual(bal_zero, 0.0)

    # 2. Reserve Margin Calculations
    def test_reserve_margin_calculations(self):
        """Verifies reserve margin percentage calculation: (Balance / Demand) * 100."""
        # 3000 / 13000 * 100 = 23.08%
        rm = calculate_reserve_margin_pct(3000.0, 13000.0)
        self.assertAlmostEqual(rm, 23.08, places=2)

        # Negative margin: -1000 / 10000 * 100 = -10.0%
        rm_neg = calculate_reserve_margin_pct(-1000.0, 10000.0)
        self.assertAlmostEqual(rm_neg, -10.0, places=2)

    # 3. Missing Data Handling
    def test_missing_data_handling(self):
        """Verifies safe handling of None, NaN, and non-finite inputs without raising exceptions."""
        self.assertIsNone(calculate_supply_demand_balance(None, 13000.0))
        self.assertIsNone(calculate_supply_demand_balance(16000.0, np.nan))
        self.assertIsNone(calculate_supply_demand_balance(np.inf, 13000.0))

        self.assertIsNone(calculate_reserve_margin_pct(None, 13000.0))
        self.assertIsNone(calculate_reserve_margin_pct(3000.0, np.nan))

        # Risk classification with missing data returns INSUFFICIENT DATA
        res = classify_grid_shortage_risk(None, None, None)
        self.assertEqual(res["classification"], "INSUFFICIENT DATA")
        self.assertIsNone(res["operating_reserve_mw"])

    # 4. Invalid Demand Handling
    def test_invalid_demand_handling(self):
        """Verifies that non-positive demand and invalid string types do not trigger ZeroDivisionError."""
        self.assertIsNone(calculate_reserve_margin_pct(1000.0, 0.0))
        self.assertIsNone(calculate_reserve_margin_pct(1000.0, -500.0))
        self.assertIsNone(calculate_reserve_margin_pct("invalid", 13000.0))

    # 5. Forecast Horizon Compatibility
    def test_forecast_horizon_compatibility(self):
        """Verifies support for 24h, 48h, 72h, 7d, 14d, 30d horizons and rejection of unsupported ones."""
        required_horizons = [
            "Next 24 Hours",
            "Next 48 Hours",
            "Next 72 Hours",
            "Next 7 Days",
            "Next 14 Days",
            "Next 30 Days"
        ]
        for hz in required_horizons:
            self.assertIn(hz, SUPPORTED_HORIZONS)
            fc = get_compatible_demand_forecast(horizon=hz)
            self.assertIn(fc["status"], ["SUCCESS", "FALLBACK_BASELINE"])
            self.assertIsNotNone(fc["forecast_demand_mw"])
            self.assertGreater(fc["forecast_demand_mw"], 0)

        # Unsupported horizon rejection
        bad_fc = get_compatible_demand_forecast(horizon="Next 99 Years")
        self.assertEqual(bad_fc["status"], "UNSUPPORTED_HORIZON")
        self.assertIsNone(bad_fc["forecast_demand_mw"])

    # 6. Historical Versus Forecast Separation
    def test_historical_versus_forecast_separation(self):
        """Verifies that demand forecasts are explicitly labeled as model projections, never actual telemetry."""
        fc = get_compatible_demand_forecast(horizon="Next 7 Days")
        self.assertFalse(fc["is_actual_measurement"])
        self.assertIn("Forecast", fc["data_category"])

    # 7. Generation Constraint Handling
    def test_generation_constraint_handling(self):
        """Verifies plant registry counts, dependable capacity totals, and outage summation."""
        gen = get_generation_constraints_summary(target_year=2025, target_week=1)
        self.assertEqual(gen["audited_plants_count"], 38)
        self.assertAlmostEqual(gen["total_dependable_capacity_mw"], 16929.0, places=0)
        self.assertGreaterEqual(gen["planned_outages_mw"], 0.0)
        self.assertGreaterEqual(gen["forced_outages_mw"], 0.0)
        self.assertEqual(
            gen["total_unavailability_mw"],
            gen["planned_outages_mw"] + gen["forced_outages_mw"]
        )

    # 8. Duplicate Event Prevention and Double-Counting Safeguards
    def test_double_counting_safeguard(self):
        """Verifies that generation constraint summary includes the anti-double-counting policy notice."""
        gen = get_generation_constraints_summary()
        self.assertIn("double_counting_safeguard", gen)
        self.assertIn("NOT be subtracted a second time", gen["double_counting_safeguard"])

    # 9. Demonstration Data Exclusion
    def test_demonstration_data_exclusion(self):
        """Verifies that benchmark/sample outage reports are quarantined from live brownout counts."""
        intr = get_distribution_interruption_status()
        self.assertIsInstance(intr["active_brownout_reports_count"], int)
        # In clean production state, active reports should be 0 (no fake outages)
        self.assertEqual(intr["active_brownout_reports_count"], 0)
        self.assertEqual(intr["affected_provinces_count"], 0)

    # 10. Interruption Model Eligibility (Refusal Protocol)
    def test_interruption_model_eligibility_refusal(self):
        """Verifies that empirical ML training is refused when historical interruption records < 100."""
        intr = get_distribution_interruption_status()
        self.assertEqual(intr["historical_interruption_ml_status"], "REFUSED_INSUFFICIENT_DATA")
        self.assertEqual(intr["historical_status_label"], INSUFFICIENT_INTERRUPTION_TRAINING_STATUS)
        self.assertLess(intr["historical_records_count"], intr["historical_records_threshold"])

    # 11. Probability Model Validation Safeguards
    def test_probability_model_validation_safeguards(self):
        """Verifies that shortage probability is refused if validation sample size is below threshold."""
        # Unvalidated state (sample size = 0)
        res_unval = evaluate_shortage_probability(
            operating_reserve_mw=1500.0,
            forecast_demand_mw=13000.0,
            forecast_error_std_mw=350.0,
            historical_samples_count=10  # Below 30 threshold
        )
        self.assertEqual(res_unval["model_status"], "REFUSED_INSUFFICIENT_VALIDATION_DATA")
        self.assertEqual(res_unval["status_label"], PROBABILITY_NOT_VALIDATED_STATUS)
        self.assertIsNone(res_unval["probability_pct"])
        self.assertFalse(res_unval["is_calibrated"])

        # Calibrated state (sample size >= 30)
        res_cal = evaluate_shortage_probability(
            operating_reserve_mw=1500.0,
            forecast_demand_mw=13000.0,
            forecast_error_std_mw=350.0,
            historical_samples_count=52  # Validated samples
        )
        self.assertEqual(res_cal["model_status"], "CALIBRATED_PROBABILISTIC_MODEL")
        self.assertIsNotNone(res_cal["probability_pct"])
        self.assertTrue(res_cal["is_calibrated"])
        self.assertLess(res_cal["probability_pct"], 1.0)  # Z = 1500/350 = 4.28 -> ~0%

    # 12. Weather Data Integration
    def test_weather_data_integration(self):
        """Verifies weather risk assessment, 6 synoptic stations, and heat index classification."""
        w = get_weather_risk_assessment()
        self.assertEqual(w["verified_synoptic_stations_count"], 6)
        self.assertIn("heat_index_classification", w)
        self.assertIn("thermal_pressure_tier", w)
        self.assertIn(w["thermal_pressure_tier"], [
            "HIGH THERMAL PRESSURE",
            "MODERATE THERMAL PRESSURE",
            "NORMAL THERMAL CONDITIONS"
        ])
        # Live observations declaration
        self.assertIn(w["live_observations_status"], ["DATA NOT AVAILABLE", f"{w.get('live_count', 0)} Active Observations"])

    # 13. Geographic Scope Restrictions
    def test_geographic_scope_restrictions(self):
        """Verifies that geographic summary specifies Luzon grid boundaries and excludes Visayas/Mindanao."""
        assessment = run_integrated_risk_assessment(horizon="Next 7 Days")
        geo = assessment["section_f_geographic_summary"]
        self.assertIn("Luzon", geo["geographic_scope"])
        self.assertIn("Visayas Grid and Mindanao Grid (Strictly Excluded)", geo["excluded_territories"])

    # 14. Off-Grid and Interconnected Grid Separation
    def test_offgrid_and_interconnected_grid_separation(self):
        """Verifies that MIMAROPA off-grid capacity is tracked distinctly from interconnected spinning reserves."""
        sup = get_compatible_supply_forecast(horizon="Next 7 Days", target_year=2025)
        self.assertEqual(sup["off_grid_dependable_mw"], 544.0)
        self.assertGreater(sup["dependable_capacity_mw"], sup["off_grid_dependable_mw"])

    # 15. Risk Classification Consistency
    def test_risk_classification_consistency(self):
        """Verifies standard classification tiers: NORMAL, LOW RESERVE, HIGH SHORTAGE RISK, SUPPLY DEFICIT."""
        # 1. Normal (op_res >= 1200, rm >= 15%)
        r_normal = classify_grid_shortage_risk(2500.0, 19.2, 13000.0)
        self.assertEqual(r_normal["classification"], "NORMAL")

        # 2. Low Reserve (668 <= op_res < 1200 or 10% <= rm < 15%)
        r_low = classify_grid_shortage_risk(900.0, 6.9, 13000.0, largest_unit_contingency_mw=668.0)
        # Note: If rm < 10% it triggers HIGH SHORTAGE RISK. Let's test rm = 12%
        r_low2 = classify_grid_shortage_risk(1000.0, 12.0, 13000.0, largest_unit_contingency_mw=668.0)
        self.assertEqual(r_low2["classification"], "LOW RESERVE")

        # 3. High Shortage Risk (op_res < 668 or rm < 10%)
        r_high = classify_grid_shortage_risk(400.0, 3.0, 13000.0, largest_unit_contingency_mw=668.0)
        self.assertEqual(r_high["classification"], "HIGH SHORTAGE RISK")

        # 4. Supply Deficit (op_res < 0 or rm < 0%)
        r_def = classify_grid_shortage_risk(-500.0, -3.8, 13000.0)
        self.assertEqual(r_def["classification"], "SUPPLY DEFICIT")

    # 16. Data Provenance and Timestamps
    def test_data_provenance_and_timestamps(self):
        """Verifies that full integrated assessment includes timestamps, datasets used, and assumptions."""
        assessment = run_integrated_risk_assessment(horizon="Next 7 Days", scenario_name="Moderate")
        self.assertIn("timestamp", assessment)
        self.assertTrue(assessment["is_data_compatible"])
        self.assertEqual(assessment["compatibility_status"], "COMPATIBLE_DATA_ALIGNED")

        sec_g = assessment["section_g_explanations_evidence"]
        self.assertIn("datasets_utilized", sec_g)
        self.assertIn("unobserved_measurements", sec_g)
        self.assertIn("applied_assumptions", sec_g)
        self.assertGreater(len(sec_g["datasets_utilized"]), 0)

    # 17. Integrated Geospatial Map Generation
    def test_integrated_geospatial_map_generation(self):
        """Verifies that generate_integrated_risk_map builds a valid Plotly Figure without runtime errors."""
        assessment = run_integrated_risk_assessment(horizon="Next 7 Days")
        fig = generate_integrated_risk_map(assessment)
        self.assertIsNotNone(fig)
        self.assertGreater(len(fig.data), 0)


if __name__ == "__main__":
    unittest.main()
