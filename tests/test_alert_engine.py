"""
tests/test_alert_engine.py
Unit tests for KISLAP Grid Alert Classification Engine (src/alert_engine.py)
"""

import unittest
import numpy as np
import pandas as pd
import sys
import os

# Ensure src is accessible
SRC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src')
if SRC_DIR not in sys.path:
    sys.path.append(SRC_DIR)

from alert_engine import (
    AlertConfig,
    AlertAssessment,
    calculate_regulating_reserve,
    classify_grid_alert,
    batch_classify_dataframe,
    simulate_generation_outage,
    format_alert_summary,
)


class TestAlertEngine(unittest.TestCase):

    def setUp(self):
        # Default config: CR = 668 MW, RR = 4%
        self.config = AlertConfig(
            contingency_reserve_mw=668.0,
            regulating_reserve_pct=4.0,
            yellow_alert_mode="contingency_only"
        )

    def test_calculate_regulating_reserve(self):
        """Tests regulating reserve: 4% of demand."""
        # 4% of 10,000 MW = 400 MW
        self.assertEqual(calculate_regulating_reserve(10000.0, 4.0), 400.0)
        # Custom 5% of 12,000 MW = 600 MW
        self.assertEqual(calculate_regulating_reserve(12000.0, 5.0), 600.0)
        # Invalid / missing inputs return np.nan
        self.assertTrue(np.isnan(calculate_regulating_reserve(None)))
        self.assertTrue(np.isnan(calculate_regulating_reserve(np.nan)))
        self.assertTrue(np.isnan(calculate_regulating_reserve(0.0)))
        self.assertTrue(np.isnan(calculate_regulating_reserve(-100.0)))

    def test_normal_alert_classification(self):
        """Reserves exceed required threshold -> NORMAL."""
        # Supply: 14,000 MW, Demand: 12,000 MW -> OR = 2,000 MW >= 668 MW
        res = classify_grid_alert(14000.0, 12000.0, config=self.config)
        self.assertEqual(res.status, "NORMAL")
        self.assertEqual(res.operating_reserve_mw, 2000.0)
        self.assertAlmostEqual(res.reserve_margin_pct, (2000.0 / 12000.0) * 100.0, places=4)
        self.assertFalse(res.is_official_ngcp_alert)
        self.assertIn("NORMAL", res.explanation.upper())

    def test_yellow_alert_classification(self):
        """Operating reserve is positive but less than contingency reserve -> YELLOW ALERT."""
        # Supply: 12,500 MW, Demand: 12,000 MW -> OR = 500 MW (0 < 500 < 668)
        res = classify_grid_alert(12500.0, 12000.0, config=self.config)
        self.assertEqual(res.status, "YELLOW ALERT")
        self.assertEqual(res.operating_reserve_mw, 500.0)
        self.assertAlmostEqual(res.reserve_margin_pct, (500.0 / 12000.0) * 100.0, places=4)
        self.assertIn("YELLOW ALERT", res.status)
        self.assertFalse(res.is_official_ngcp_alert)

    def test_red_alert_classification_deficit(self):
        """Operating reserve is negative -> RED ALERT."""
        # Supply: 11,800 MW, Demand: 12,000 MW -> OR = -200 MW <= 0
        res = classify_grid_alert(11800.0, 12000.0, config=self.config)
        self.assertEqual(res.status, "RED ALERT")
        self.assertEqual(res.operating_reserve_mw, -200.0)
        self.assertLess(res.reserve_margin_pct, 0.0)
        self.assertIn("Generation Deficiency", res.explanation)

    def test_red_alert_classification_exact_zero(self):
        """Operating reserve is exactly zero -> RED ALERT."""
        # Supply: 12,000 MW, Demand: 12,000 MW -> OR = 0 MW <= 0
        res = classify_grid_alert(12000.0, 12000.0, config=self.config)
        self.assertEqual(res.status, "RED ALERT")
        self.assertEqual(res.operating_reserve_mw, 0.0)
        self.assertEqual(res.reserve_margin_pct, 0.0)

    def test_insufficient_data_handling(self):
        """Tests that missing, null, or non-positive values result in INSUFFICIENT DATA."""
        # None values
        res1 = classify_grid_alert(None, 12000.0, config=self.config)
        self.assertEqual(res1.status, "INSUFFICIENT DATA")

        res2 = classify_grid_alert(14000.0, None, config=self.config)
        self.assertEqual(res2.status, "INSUFFICIENT DATA")

        # NaN values
        res3 = classify_grid_alert(np.nan, 12000.0, config=self.config)
        self.assertEqual(res3.status, "INSUFFICIENT DATA")

        # Zero or negative demand
        res4 = classify_grid_alert(14000.0, 0.0, config=self.config)
        self.assertEqual(res4.status, "INSUFFICIENT DATA")

        res5 = classify_grid_alert(14000.0, -100.0, config=self.config)
        self.assertEqual(res5.status, "INSUFFICIENT DATA")

        # Non-numeric strings
        res6 = classify_grid_alert("not_a_number", 12000.0, config=self.config)
        self.assertEqual(res6.status, "INSUFFICIENT DATA")

    def test_configurable_thresholds_mode(self):
        """Tests configurable mode: contingency + regulating reserve threshold."""
        # Config: CR = 668 MW, RR = 4% of 10,000 MW = 400 MW. Total Required = 1,068 MW
        config_combo = AlertConfig(
            contingency_reserve_mw=668.0,
            regulating_reserve_pct=4.0,
            yellow_alert_mode="contingency_plus_regulating"
        )
        # Supply: 10,800 MW, Demand: 10,000 MW -> OR = 800 MW
        # Under contingency_only (668 MW): 800 >= 668 -> NORMAL
        res_only = classify_grid_alert(10800.0, 10000.0, config=self.config)
        self.assertEqual(res_only.status, "NORMAL")

        # Under contingency_plus_regulating (1,068 MW): 800 < 1068 -> YELLOW ALERT
        res_combo = classify_grid_alert(10800.0, 10000.0, config=config_combo)
        self.assertEqual(res_combo.status, "YELLOW ALERT")
        self.assertEqual(res_combo.required_reserve_mw, 1068.0)

    def test_config_validation(self):
        """Tests that invalid configurations raise ValueError."""
        with self.assertRaises(ValueError):
            AlertConfig(contingency_reserve_mw=-100.0).validate()

        with self.assertRaises(ValueError):
            AlertConfig(regulating_reserve_pct=150.0).validate()

        with self.assertRaises(ValueError):
            AlertConfig(yellow_alert_mode="invalid_mode").validate()

    def test_official_verification_status(self):
        """Verifies that is_official_ngcp_alert is strictly tracked."""
        # Unverified default
        res_unverified = classify_grid_alert(15000.0, 12000.0, config=self.config)
        self.assertFalse(res_unverified.is_official_ngcp_alert)
        self.assertEqual(res_unverified.verification_status, "UNVERIFIED_ANALYTICAL_MODEL")
        self.assertIn("NOT an official", res_unverified.disclaimer)

        # Verified with citation
        res_verified = classify_grid_alert(
            15000.0, 12000.0,
            config=self.config,
            is_officially_verified=True,
            official_source="NGCP Grid Advisory Bulletin 2024-04-16"
        )
        self.assertTrue(res_verified.is_official_ngcp_alert)
        self.assertIn("NGCP Grid Advisory Bulletin", res_verified.verification_status)

    def test_batch_classification(self):
        """Tests batch classification on a DataFrame."""
        df = pd.DataFrame({
            "Timestamp": ["2024-04-16 14:00", "2024-04-16 15:00", "2024-04-16 16:00"],
            "Supply_MW": [14000.0, 12500.0, 11500.0],
            "Demand_MW": [12000.0, 12000.0, 12000.0]
        })
        classified = batch_classify_dataframe(
            df,
            supply_col="Supply_MW",
            demand_col="Demand_MW",
            config=self.config,
            timestamp_col="Timestamp"
        )
        self.assertEqual(classified["Alert_Status"].tolist(), ["NORMAL", "YELLOW ALERT", "RED ALERT"])
        self.assertEqual(len(classified), 3)
        self.assertIn("Operating_Reserve_MW", classified.columns)
        self.assertIn("Required_Reserve_MW", classified.columns)

    def test_outage_simulation(self):
        """Tests generation outage simulation and state escalation."""
        # Base: 13,000 MW supply, 12,000 MW demand -> OR = 1,000 MW >= 668 MW -> NORMAL
        # Outage: 668 MW tripped -> 12,332 MW net supply -> OR = 332 MW < 668 MW -> YELLOW ALERT
        sim = simulate_generation_outage(
            base_supply_mw=13000.0,
            demand_mw=12000.0,
            forced_outage_mw=668.0,
            config=self.config,
            scenario_name="Sual 668 MW Outage"
        )
        self.assertEqual(sim["pre_outage_status"], "NORMAL")
        self.assertEqual(sim["post_outage_status"], "YELLOW ALERT")
        self.assertTrue(sim["state_escalated"])
        self.assertEqual(sim["reserve_loss_mw"], 668.0)


if __name__ == "__main__":
    unittest.main()
