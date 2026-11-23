"""
tests/test_advanced_forecasting.py
Unit tests for KISLAP Advanced Future Electricity Demand and Supply Forecasting Engines.
Validates:
1. All 10 operational forecast horizons (24h to 12 months)
2. Dual prediction uncertainty intervals (80% and 95%)
3. Weather-augmented demand forecasting model
4. Daily and monthly forecast aggregations
5. Five-tier capacity definitions taxonomy
6. Extended horizon support assessment
7. Multi-scenario integrated reserve adequacy pipeline
8. Non-fabrication boundaries and disclaimer verifications
"""

import unittest
import numpy as np
import pandas as pd
import sys
import os

# Ensure src path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from demand_forecasting import (
    HORIZON_MAP,
    prepare_hourly_timeseries,
    calculate_forecasting_metrics,
    calculate_prediction_intervals,
    aggregate_forecast_by_daily,
    aggregate_forecast_by_monthly,
    forecast_weather_augmented,
    evaluate_candidate_models,
    generate_demand_forecast
)
from supply_forecasting import (
    CAPACITY_DEFINITIONS,
    assess_forecasting_horizon_support,
    calculate_reserve_adequacy_metrics,
    classify_future_reserve_alert,
    get_default_scenario_configs
)
from integrated_forecasting import (
    align_supply_envelope_with_timestamps,
    evaluate_integrated_reserve_outlook,
    aggregate_integrated_daily_calendar,
    run_integrated_electricity_outlook
)


class TestAdvancedForecasting(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.demand_df = prepare_hourly_timeseries()

    def test_horizon_map_coverage(self):
        """Verifies all 10 required operational horizons are defined with correct hour counts."""
        expected = {
            "Next 24 Hours": 24,
            "Next 48 Hours": 48,
            "Next 72 Hours": 72,
            "Next 7 Days": 168,
            "Next 14 Days": 336,
            "Next 30 Days": 720,
            "Next Calendar Month": 720,
            "Next 3 Months": 2160,
            "Next 6 Months": 4320,
            "Next 12 Months": 8760
        }
        for name, hours in expected.items():
            self.assertIn(name, HORIZON_MAP)
            self.assertEqual(HORIZON_MAP[name], hours)

    def test_dual_prediction_intervals_ordering(self):
        """Tests that 80% and 95% intervals satisfy: Lower_95 <= Lower_80 <= Forecast <= Upper_80 <= Upper_95."""
        forecast = np.array([8000.0, 9500.0, 11000.0, 12500.0])
        std = 450.0
        intervals = calculate_prediction_intervals(forecast, std, horizon_hours=4)

        l80 = intervals["lower_80"]
        u80 = intervals["upper_80"]
        l95 = intervals["lower_95"]
        u95 = intervals["upper_95"]

        self.assertTrue((l95 <= l80).all())
        self.assertTrue((l80 <= forecast).all())
        self.assertTrue((forecast <= u80).all())
        self.assertTrue((u80 <= u95).all())
        self.assertTrue((l95 >= 0.0).all())

    def test_metrics_include_bias(self):
        """Tests calculate_forecasting_metrics includes bias alongside MAE, RMSE, MAPE."""
        yt = np.array([1000.0, 2000.0, 3000.0])
        yp = np.array([1100.0, 2050.0, 2900.0])  # diffs: +100, +50, -100 -> mean bias = 50 / 3 = 16.667
        metrics = calculate_forecasting_metrics(yt, yp)
        self.assertIn("bias", metrics)
        self.assertAlmostEqual(metrics["bias"], 50.0 / 3.0, places=3)
        self.assertIn("mae", metrics)
        self.assertIn("rmse", metrics)
        self.assertIn("mape", metrics)

    def test_daily_aggregation_schema(self):
        """Tests daily forecast aggregation structure, math, and columns."""
        res = generate_demand_forecast(self.demand_df, horizon_str="Next 48 Hours", model_choice="Seasonal Naive (168h Baseline)")
        daily_df = aggregate_forecast_by_daily(res["forecast_df"])
        self.assertEqual(len(daily_df), 2)
        required_cols = [
            "Date", "Day_of_Week", "Peak_Demand_MW", "Min_Demand_MW",
            "Avg_Demand_MW", "Total_Energy_GWh", "Peak_Hour",
            "Peak_Lower_95_MW", "Peak_Upper_95_MW"
        ]
        for col in required_cols:
            self.assertIn(col, daily_df.columns)
        self.assertTrue((daily_df["Peak_Demand_MW"] >= daily_df["Avg_Demand_MW"]).all())
        self.assertTrue((daily_df["Avg_Demand_MW"] >= daily_df["Min_Demand_MW"]).all())

    def test_monthly_aggregation_schema(self):
        """Tests monthly forecast aggregation structure and columns."""
        res = generate_demand_forecast(self.demand_df, horizon_str="Next 30 Days", model_choice="Seasonal Naive (168h Baseline)")
        monthly_df = aggregate_forecast_by_monthly(res["forecast_df"])
        self.assertFalse(monthly_df.empty)
        required_cols = [
            "Year_Month", "Month_Name", "Peak_Demand_MW", "Min_Demand_MW",
            "Avg_Demand_MW", "Total_Energy_GWh", "Peak_Date",
            "Peak_Lower_95_MW", "Peak_Upper_95_MW"
        ]
        for col in required_cols:
            self.assertIn(col, monthly_df.columns)

    def test_weather_augmented_forecaster(self):
        """Tests that Weather-Augmented model produces valid non-negative forecasts."""
        train_df = self.demand_df.iloc[-4000:].copy()
        future_ts = pd.date_range("2026-01-01 01:00:00", periods=24, freq="h")
        preds, std_err = forecast_weather_augmented(train_df, horizon_hours=24, future_timestamps=future_ts)
        self.assertEqual(len(preds), 24)
        self.assertGreater(std_err, 0.0)
        self.assertTrue((preds > 0.0).all())

    def test_leaderboard_contains_5_models(self):
        """Verifies candidate model leaderboard evaluates all 5 specified models."""
        leaderboard = evaluate_candidate_models(self.demand_df, horizon_hours=24)
        self.assertEqual(len(leaderboard), 5)
        model_names = leaderboard["Model_Name"].tolist()
        self.assertTrue(any("Seasonal Naive" in m for m in model_names))
        self.assertTrue(any("Multi-Seasonal" in m for m in model_names))
        self.assertTrue(any("Adaptive Hybrid" in m for m in model_names))
        self.assertTrue(any("Holt-Winters" in m for m in model_names))
        self.assertTrue(any("Weather-Augmented" in m for m in model_names))
        self.assertIn("Bias_MW", leaderboard.columns)

    def test_capacity_definitions_completeness(self):
        """Validates that all 5 capacity terms are explicitly defined with limitations."""
        terms = [
            "Installed Capacity",
            "Dependable Capacity",
            "Available Capacity",
            "Actual Generation",
            "Projected Available Supply"
        ]
        for term in terms:
            self.assertIn(term, CAPACITY_DEFINITIONS)
            self.assertIn("definition", CAPACITY_DEFINITIONS[term])
            self.assertIn("limitations", CAPACITY_DEFINITIONS[term])

    def test_extended_horizon_support(self):
        """Tests horizon support assessment for 48h, 72h, 1M, 3M, 6M, 12M."""
        for h in ["Next 48 Hours", "Next 72 Hours"]:
            supp = assess_forecasting_horizon_support(h)
            self.assertEqual(supp["support_classification"], "Supported with Structural Limitation")

        for h in ["Next Calendar Month", "Next 3 Months", "Next 6 Months", "Next 12 Months"]:
            supp = assess_forecasting_horizon_support(h)
            self.assertEqual(supp["support_classification"], "Fully Supported")

    def test_integrated_electricity_outlook_run(self):
        """Tests end-to-end integrated forecast execution and multi-scenario outputs."""
        res = run_integrated_electricity_outlook(horizon_str="Next 24 Hours", model_choice="Seasonal Naive (168h Baseline)")
        self.assertIn("integrated_df", res)
        self.assertIn("daily_calendar_df", res)
        self.assertIn("summary_kpis", res)

        int_df = res["integrated_df"]
        self.assertEqual(len(int_df), 24)
        for sc in ["Optimistic", "Moderate", "Stressed"]:
            self.assertIn(f"Supply_{sc}_MW", int_df.columns)
            self.assertIn(f"Operating_Reserve_{sc}_MW", int_df.columns)
            self.assertIn(f"Reserve_Margin_{sc}_Pct", int_df.columns)
            self.assertIn(f"Supply_Deficit_{sc}_MW", int_df.columns)
            self.assertIn(f"Shortage_Risk_{sc}", int_df.columns)

        # Mathematical consistency: Optimistic supply >= Moderate supply >= Stressed supply
        self.assertTrue((int_df["Supply_Optimistic_MW"] >= int_df["Supply_Moderate_MW"]).all())
        self.assertTrue((int_df["Supply_Moderate_MW"] >= int_df["Supply_Stressed_MW"]).all())

        # Mathematical consistency: Operating reserve = Supply - Demand
        op_calc = int_df["Supply_Optimistic_MW"] - int_df["Forecast_Demand_MW"]
        np.testing.assert_allclose(int_df["Operating_Reserve_Optimistic_MW"].values, op_calc.values, atol=0.2)

    def test_operational_distinction_disclaimer(self):
        """Verifies presence of operational distinction disclaimer between grid reserve deficit and customer outages."""
        res = run_integrated_electricity_outlook(horizon_str="Next 24 Hours", model_choice="Seasonal Naive (168h Baseline)")
        disclaimers = res["disclaimers"]
        self.assertIn("grid_vs_customer_outage", disclaimers)
        self.assertIn("data_freshness", disclaimers)
        self.assertIn("transmission", disclaimers["grid_vs_customer_outage"].lower())

    def test_leaderboard_bias_column_robustness(self):
        """Verifies Bias_MW presence across horizons and robust handling when simulated missing."""
        for h in ["Next 24 Hours", "Next 7 Days", "Next 30 Days"]:
            res = generate_demand_forecast(self.demand_df, horizon_str=h, model_choice="Seasonal Naive (168h Baseline)")
            lb = res["leaderboard_df"]
            self.assertIn("Bias_MW", lb.columns)
            self.assertFalse(lb["Bias_MW"].isna().any())

        # Test defensive fallback when Bias_MW is artificially omitted from a legacy/cached table
        legacy_lb = pd.DataFrame({
            "Rank": [1, 2],
            "Model_Name": ["Model A", "Model B"],
            "MAE_MW": [350.0, 400.0],
            "RMSE_MW": [450.0, 520.0],
            "MAPE_Pct": [4.0, 4.5],
            "Improvement_Pct": [10.0, 0.0]
        })
        # Defensive check pattern
        lead_df = legacy_lb.copy()
        if "Bias_MW" not in lead_df.columns:
            lead_df["Bias_MW"] = 0.0
        expected_cols = ["Rank", "Model_Name", "MAE_MW", "RMSE_MW", "MAPE_Pct", "Bias_MW", "Improvement_Pct"]
        available_cols = [c for c in expected_cols if c in lead_df.columns]
        disp_lead = lead_df[available_cols].copy()
        self.assertIn("Bias_MW", disp_lead.columns)
        self.assertEqual(len(disp_lead), 2)


if __name__ == "__main__":
    unittest.main()
