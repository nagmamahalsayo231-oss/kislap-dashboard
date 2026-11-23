"""
tests/test_demand_forecasting.py
Unit tests for KISLAP Electricity Demand Forecasting Engine (src/demand_forecasting.py)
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

from demand_forecasting import (
    HORIZON_MAP,
    prepare_hourly_timeseries,
    chronological_train_test_split,
    calculate_forecasting_metrics,
    forecast_seasonal_naive,
    forecast_harmonic_calendar_ols,
    forecast_adaptive_hybrid,
    forecast_exponential_smoothing,
    evaluate_candidate_models,
    generate_demand_forecast,
)
from supply_demand import validate_luzon_scope


class TestDemandForecasting(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Load sample or full cleaned dataset
        cls.full_df = prepare_hourly_timeseries()

    def test_prepare_hourly_timeseries_validity(self):
        """Tests that prepared time-series has valid timestamps, correct shape, and no nulls."""
        self.assertFalse(self.full_df.empty)
        self.assertIn("Timestamp", self.full_df.columns)
        self.assertIn("Demand_MW", self.full_df.columns)
        self.assertEqual(self.full_df["Demand_MW"].isnull().sum(), 0)
        self.assertEqual(self.full_df["Timestamp"].isnull().sum(), 0)
        # Check monotonic increase in time
        self.assertTrue(self.full_df["Timestamp"].is_monotonic_increasing)

    def test_chronological_split(self):
        """Verifies that time-series train-test splitting is strictly chronological without leakage."""
        test_h = 168
        train_df, test_df = chronological_train_test_split(self.full_df, test_hours=test_h)

        self.assertEqual(len(test_df), test_h)
        self.assertEqual(len(train_df) + len(test_df), len(self.full_df))
        # Ensure latest train timestamp is strictly before earliest test timestamp
        self.assertLess(train_df["Timestamp"].max(), test_df["Timestamp"].min())
        # Step between train max and test min should be exactly 1 hour
        delta = test_df["Timestamp"].min() - train_df["Timestamp"].max()
        self.assertEqual(delta, pd.Timedelta(hours=1))

    def test_chronological_split_invalid_bounds(self):
        """Tests that non-positive or oversized test_hours raise ValueError."""
        with self.assertRaises(ValueError):
            chronological_train_test_split(self.full_df, test_hours=0)
        with self.assertRaises(ValueError):
            chronological_train_test_split(self.full_df, test_hours=-10)
        with self.assertRaises(ValueError):
            chronological_train_test_split(self.full_df, test_hours=len(self.full_df) + 100)

    def test_calculate_forecasting_metrics_accuracy(self):
        """Tests MAE, RMSE, and MAPE calculations with known vectors."""
        y_true = np.array([100.0, 200.0, 300.0, 400.0])
        y_pred = np.array([110.0, 190.0, 315.0, 380.0])

        # Errors: [10, 10, 15, 20] -> MAE = 55 / 4 = 13.75
        # Squared errors: [100, 100, 225, 400] = 825 / 4 = 206.25 -> RMSE = sqrt(206.25) = 14.3614
        # Pct errors: [10%, 5%, 5%, 5%] = 25% / 4 = 6.25%
        metrics = calculate_forecasting_metrics(y_true, y_pred)
        self.assertAlmostEqual(metrics["mae"], 13.75, places=3)
        self.assertAlmostEqual(metrics["rmse"], np.sqrt(206.25), places=3)
        self.assertAlmostEqual(metrics["mape"], 6.25, places=3)

    def test_calculate_forecasting_metrics_edge_cases(self):
        """Tests length mismatch and handling of invalid inputs."""
        with self.assertRaises(ValueError):
            calculate_forecasting_metrics([100, 200], [100])

        # Test with NaNs
        res_nan = calculate_forecasting_metrics([np.nan, 200.0], [100.0, np.nan])
        self.assertTrue(np.isnan(res_nan["mae"]))

    def test_forecast_seasonal_naive_length(self):
        """Verifies Seasonal Naive outputs expected horizon length and replicates 168h cycle."""
        series = np.arange(336, dtype=float)  # 2 weeks
        pred_24 = forecast_seasonal_naive(series, horizon_hours=24, seasonal_period=168)
        self.assertEqual(len(pred_24), 24)
        # Should equal the corresponding hours from 168 hours earlier
        np.testing.assert_array_equal(pred_24, series[-168:-144])

    def test_forecast_exponential_smoothing_validity(self):
        """Verifies Exponential Smoothing generates valid non-negative forecasts."""
        train_series = self.full_df["Demand_MW"].values[-672:]
        pred_24, std_err = forecast_exponential_smoothing(train_series, horizon_hours=24)
        self.assertEqual(len(pred_24), 24)
        self.assertGreater(std_err, 0.0)
        self.assertTrue((pred_24 > 0).all())

    def test_forecast_horizons_supported(self):
        """Tests that all 4 required horizons generate valid forecast outputs."""
        for horizon_name, expected_hours in HORIZON_MAP.items():
            res = generate_demand_forecast(self.full_df, horizon_str=horizon_name, model_choice="Seasonal Naive (168h Baseline)")
            fc_df = res["forecast_df"]
            self.assertEqual(len(fc_df), expected_hours)
            self.assertIn("Forecast_Demand_MW", fc_df.columns)
            self.assertIn("Lower_Bound_95_MW", fc_df.columns)
            self.assertIn("Upper_Bound_95_MW", fc_df.columns)
            # Confirm uncertainty bounds contain logical ordering: Lower <= Forecast <= Upper
            self.assertTrue((fc_df["Lower_Bound_95_MW"] <= fc_df["Forecast_Demand_MW"]).all())
            self.assertTrue((fc_df["Forecast_Demand_MW"] <= fc_df["Upper_Bound_95_MW"]).all())

    def test_candidate_models_evaluation_leaderboard(self):
        """Verifies that out-of-sample model evaluation generates valid comparative metrics."""
        leaderboard = evaluate_candidate_models(self.full_df, horizon_hours=168)
        self.assertFalse(leaderboard.empty)
        self.assertIn("Model_Name", leaderboard.columns)
        self.assertIn("MAE_MW", leaderboard.columns)
        self.assertIn("RMSE_MW", leaderboard.columns)
        self.assertIn("MAPE_Pct", leaderboard.columns)
        self.assertIn("Improvement_Pct", leaderboard.columns)

        # Baseline model improvement should be 0.0%
        base_row = leaderboard[leaderboard["Model_Type"] == "Baseline"].iloc[0]
        self.assertEqual(base_row["Improvement_Pct"], 0.0)

        # All MAE and RMSE values must be positive
        self.assertTrue((leaderboard["MAE_MW"] > 0).all())
        self.assertTrue((leaderboard["RMSE_MW"] > 0).all())

    def test_luzon_only_geographic_filtering(self):
        """Ensures that forecasting engine strictly enforces the Luzon geographic boundary."""
        dirty_df = self.full_df.copy()
        dirty_df.loc[0, "Grid"] = "Visayas"

        # Filtering mode retains only Luzon
        cleaned = validate_luzon_scope(dirty_df, grid_col="Grid", raise_on_invalid=False)
        self.assertEqual(len(cleaned), len(self.full_df) - 1)
        self.assertTrue(all(cleaned["Grid"].str.upper() == "LUZON"))

        # Raising mode raises ValueError
        with self.assertRaises(ValueError):
            validate_luzon_scope(dirty_df, grid_col="Grid", raise_on_invalid=True)

    def test_forecast_summary_kpis(self):
        """Verifies summary KPI outputs (Peak, Average, Min, Timestamps)."""
        res = generate_demand_forecast(self.full_df, horizon_str="Next 24 Hours", model_choice="Auto-Select Best Model")
        kpis = res["summary_kpis"]
        self.assertGreater(kpis["expected_peak_mw"], 0.0)
        self.assertGreater(kpis["forecasted_avg_mw"], 0.0)
        self.assertGreater(kpis["expected_peak_mw"], kpis["forecasted_avg_mw"])
        self.assertGreater(kpis["forecasted_avg_mw"], kpis["forecasted_min_mw"])
        self.assertEqual(kpis["forecast_hours"], 24)
        self.assertIn("disclaimer", res)


if __name__ == "__main__":
    unittest.main()
