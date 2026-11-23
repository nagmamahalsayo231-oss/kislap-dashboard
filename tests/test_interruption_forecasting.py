"""
tests/test_interruption_forecasting.py
Unit and Integration Tests for KISLAP Predictive Interruption Risk Modeling
Geographic Scope: LUZON ONLY (NCR, CAR, Region I to V, MIMAROPA Off-Grid)
"""

import unittest
import os
import sys
import numpy as np
import pandas as pd

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from src.interruption_forecasting import (
    INSUFFICIENT_DATA_STATUS,
    MIN_VERIFIED_EVENTS_REQUIRED,
    check_training_data_sufficiency,
    chronological_split_interruption_data,
    train_evaluate_interruption_models,
    calculate_analytical_interruption_risk,
    run_integrated_interruption_risk_assessment
)


class TestInterruptionForecasting(unittest.TestCase):
    """Test suite for predictive interruption modeling, sufficiency checks, and analytical risk scoring."""

    def setUp(self):
        # Sample chronological time series dataframe for unit testing splitting logic
        dates = pd.date_range("2024-01-01", periods=120, freq="12h")
        self.sample_sufficient_events = pd.DataFrame({
            "Event_ID": [f"EVT_{i:03d}" for i in range(120)],
            "Start_DateTime": dates,
            "End_DateTime": dates + pd.Timedelta(hours=2),
            "Duration_Minutes": [120.0] * 120,
            "Province": ["Batangas"] * 120,
            "Region": ["Region IV-A"] * 120,
            "Interruption_Cause": ["Feeder Trip"] * 120,
            "Grid_or_Distribution_Level": ["Distribution Level"] * 120
        })

    # 1. Data sufficiency check on empty repository dataset
    def test_sufficiency_check_empty_repo_data(self):
        """Verifies that an empty repository dataset correctly triggers the formal refusal label."""
        empty_df = pd.DataFrame()
        result = check_training_data_sufficiency(empty_df)
        self.assertFalse(result["is_sufficient"])
        self.assertEqual(result["status_label"], INSUFFICIENT_DATA_STATUS)
        self.assertEqual(result["verified_records_count"], 0)
        self.assertIn("scientific integrity", result["reason"].lower())

    # 2. Data sufficiency check on sub-threshold dataset (< 100 events)
    def test_sufficiency_check_sub_threshold_data(self):
        """Verifies that small sample sizes (< 100 events) are rejected to prevent unreliable model training."""
        small_df = self.sample_sufficient_events.iloc[:50].copy()
        result = check_training_data_sufficiency(small_df, min_records=100)
        self.assertFalse(result["is_sufficient"])
        self.assertEqual(result["status_label"], INSUFFICIENT_DATA_STATUS)
        self.assertEqual(result["verified_records_count"], 50)

    # 3. Data sufficiency check on sufficient dataset
    def test_sufficiency_check_sufficient_data(self):
        """Verifies that a valid dataset with >= 100 events passes the sufficiency check."""
        result = check_training_data_sufficiency(self.sample_sufficient_events, min_records=100)
        self.assertTrue(result["is_sufficient"])
        self.assertEqual(result["verified_records_count"], 120)

    # 4. Chronological train-test splitting (no data leakage)
    def test_chronological_splitting_no_leakage(self):
        """Verifies strictly chronological splitting without temporal leakage."""
        train_df, test_df = chronological_split_interruption_data(
            self.sample_sufficient_events,
            test_ratio=0.20,
            time_column="Start_DateTime"
        )
        self.assertEqual(len(train_df) + len(test_df), 120)
        self.assertEqual(len(test_df), 24)  # 20% of 120
        
        # Verify chronological ordering: all train timestamps < all test timestamps
        max_train_time = train_df["Start_DateTime"].max()
        min_test_time = test_df["Start_DateTime"].min()
        self.assertLess(max_train_time, min_test_time, "Data leakage detected: train time exceeds test time.")

    # 5. Refusal to train ML models on empty data
    def test_refusal_to_train_on_empty_data(self):
        """Verifies that train_evaluate_interruption_models halts and returns formal disclaimer on empty data."""
        empty_df = pd.DataFrame()
        result = train_evaluate_interruption_models(empty_df)
        self.assertEqual(result["model_status"], "NOT_TRAINED")
        self.assertEqual(result["status_label"], INSUFFICIENT_DATA_STATUS)
        self.assertIn("disclaimer", result)

    # 6. Analytical Grid Vulnerability Risk Scorer - Low Risk Tier
    def test_analytical_risk_low_tier(self):
        """Operating reserve >= 1,200 MW produces LOW INTERRUPTION RISK (0.05 to 0.20)."""
        risk = calculate_analytical_interruption_risk(
            operating_reserve_mw=2500.0,
            reserve_margin_pct=17.2,
            forecasted_demand_mw=14500.0
        )
        self.assertEqual(risk["risk_tier"], "LOW INTERRUPTION RISK")
        self.assertEqual(risk["risk_color"], "#38A169")
        self.assertLessEqual(risk["risk_score"], 0.20)
        self.assertGreaterEqual(risk["risk_score"], 0.05)
        self.assertFalse(risk["is_empirical_ml_model"])

    # 7. Analytical Grid Vulnerability Risk Scorer - Moderate Risk Tier
    def test_analytical_risk_moderate_tier(self):
        """Operating reserve between 668 MW and 1,200 MW produces MODERATE / ELEVATED RISK (0.25 to 0.55)."""
        risk = calculate_analytical_interruption_risk(
            operating_reserve_mw=900.0,
            reserve_margin_pct=6.2,
            forecasted_demand_mw=14500.0
        )
        self.assertEqual(risk["risk_tier"], "MODERATE / ELEVATED RISK")
        self.assertEqual(risk["risk_color"], "#D69E2E")
        self.assertGreaterEqual(risk["risk_score"], 0.25)
        self.assertLessEqual(risk["risk_score"], 0.55)

    # 8. Analytical Grid Vulnerability Risk Scorer - High Risk Tier
    def test_analytical_risk_high_tier(self):
        """Operating reserve between 0 MW and 668 MW produces HIGH INTERRUPTION RISK (0.60 to 0.85)."""
        risk = calculate_analytical_interruption_risk(
            operating_reserve_mw=300.0,
            reserve_margin_pct=2.1,
            forecasted_demand_mw=14500.0
        )
        self.assertEqual(risk["risk_tier"], "HIGH INTERRUPTION RISK")
        self.assertEqual(risk["risk_color"], "#DD6B20")
        self.assertGreaterEqual(risk["risk_score"], 0.60)
        self.assertLessEqual(risk["risk_score"], 0.85)

    # 9. Analytical Grid Vulnerability Risk Scorer - Critical Deficit Tier
    def test_analytical_risk_critical_deficit_tier(self):
        """Negative operating reserve (Demand > Supply) produces CRITICAL SHORTAGE DEFICIT (>= 0.90)."""
        risk = calculate_analytical_interruption_risk(
            operating_reserve_mw=-500.0,
            reserve_margin_pct=-3.4,
            forecasted_demand_mw=14500.0
        )
        self.assertEqual(risk["risk_tier"], "CRITICAL SHORTAGE DEFICIT")
        self.assertEqual(risk["risk_color"], "#E53E3E")
        self.assertGreaterEqual(risk["risk_score"], 0.90)
        self.assertLessEqual(risk["risk_score"], 1.00)

    # 10. Multi-engine integration and categorical separation
    def test_multi_engine_integration(self):
        """Verifies multi-engine integration and categorical separation between demand, supply, reserves, and risk."""
        assessment = run_integrated_interruption_risk_assessment(
            horizon_str="Next 7 Days",
            target_year=2025,
            scenario_name="Moderate"
        )
        self.assertIn("demand_forecast", assessment)
        self.assertIn("supply_scenario", assessment)
        self.assertIn("reserve_adequacy", assessment)
        self.assertIn("historical_interruption_data", assessment)
        self.assertIn("empirical_ml_status", assessment)
        self.assertIn("analytical_interruption_risk", assessment)
        
        # Verify categorical separation
        self.assertEqual(assessment["empirical_ml_status"]["status_label"], INSUFFICIENT_DATA_STATUS)
        self.assertEqual(assessment["historical_interruption_data"]["verified_records_in_repo"], 0)
        self.assertIn("governance_notice", assessment)


if __name__ == "__main__":
    unittest.main()
