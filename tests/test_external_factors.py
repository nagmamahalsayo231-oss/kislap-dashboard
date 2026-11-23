"""
tests/test_external_factors.py - Unit & Integration Tests for Weather and External Factors Analytics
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

from src.demand_weather import (
    calculate_heat_index,
    classify_heat_index,
    load_pagasa_normals,
    synthesize_diurnal_weather_series,
    analyze_temperature_demand_sensitivity,
    compare_demand_forecast_with_weather
)


class TestExternalFactors(unittest.TestCase):
    """Test suite for weather telemetry, heat index, and temperature-demand analytics."""

    def test_pagasa_normals_dataset_integrity(self):
        """Verifies PAGASA 1991-2020 normals dataset exists, has 72 rows, 6 Luzon stations."""
        df = load_pagasa_normals()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 72)
        expected_cols = ["Station", "Province", "Region", "Month", "Mean_Temp_C", "Max_Temp_C", "Min_Temp_C", "Relative_Humidity_Pct", "Heat_Index_C"]
        for col in expected_cols:
            self.assertIn(col, df.columns)

        # Check unique stations
        stations = df["Station"].unique()
        self.assertEqual(len(stations), 6)
        self.assertIn("Science Garden", stations)
        self.assertIn("Ambulong", stations)

        # Physical bounds checks
        self.assertTrue((df["Mean_Temp_C"] >= 15.0).all() and (df["Mean_Temp_C"] <= 35.0).all())
        self.assertTrue((df["Relative_Humidity_Pct"] >= 50.0).all() and (df["Relative_Humidity_Pct"] <= 100.0).all())

    def test_heat_index_calculation_accuracy(self):
        """Tests NOAA / PAGASA Rothfusz Heat Index formula accuracy against reference pairs."""
        # Science Garden April: 34.6°C, 68% RH -> 47.8°C (Danger tier)
        hi_danger = calculate_heat_index(34.6, 68.0)
        self.assertAlmostEqual(hi_danger, 47.8, delta=0.5)

        # Science Garden January: 26.0°C, 77% RH -> Steadman formula (< 80°F / 26.7°C)
        hi_mild = calculate_heat_index(26.0, 77.0)
        self.assertTrue(25.0 <= hi_mild <= 28.0)

        # Missing input handling
        self.assertTrue(np.isnan(calculate_heat_index(None, 70.0)))
        self.assertTrue(np.isnan(calculate_heat_index(30.0, None)))

    def test_heat_index_classification_tiers(self):
        """Tests categorization into PAGASA risk tiers."""
        self.assertEqual(classify_heat_index(25.0), "Normal")
        self.assertEqual(classify_heat_index(30.0), "Caution")
        self.assertEqual(classify_heat_index(38.0), "Extreme Caution")
        self.assertEqual(classify_heat_index(45.0), "Danger")
        self.assertEqual(classify_heat_index(54.0), "Extreme Danger")
        self.assertEqual(classify_heat_index(np.nan), "Unknown")

    def test_diurnal_weather_synthesis(self):
        """Tests synthesizing hourly diurnal weather from monthly normals."""
        # Create a sample hourly dataframe
        sample_df = pd.DataFrame({
            "Date": ["2025-05-15"] * 24,
            "Month": [5] * 24,
            "Hour": list(range(1, 25)),
            "Demand_MW": [8000.0 + (i * 100.0) for i in range(24)]
        })

        res_df = synthesize_diurnal_weather_series(sample_df, station_name="Science Garden")
        self.assertIn("Temperature_C", res_df.columns)
        self.assertIn("Heat_Index_C", res_df.columns)
        self.assertIn("Cooling_Degree_Hours", res_df.columns)

        # Check peak hour temperature: 14:00H (Hour 14) should be higher than 05:00H (Hour 5)
        temp_14h = res_df.loc[res_df["Hour"] == 14, "Temperature_C"].values[0]
        temp_05h = res_df.loc[res_df["Hour"] == 5, "Temperature_C"].values[0]
        self.assertGreater(temp_14h, temp_05h)
        self.assertTrue((res_df["Cooling_Degree_Hours"] >= 0.0).all())

    def test_temperature_demand_sensitivity_regression(self):
        """Tests statistical regression and sensitivity slope calculation."""
        sample_df = pd.DataFrame({
            "Date": ["2025-05-15"] * 24,
            "Month": [5] * 24,
            "Hour": list(range(1, 25)),
            "Demand_MW": [7000.0 + (i * 200.0) for i in range(24)]
        })
        res_df = synthesize_diurnal_weather_series(sample_df)
        sens = analyze_temperature_demand_sensitivity(res_df)

        self.assertIn("cooling_sensitivity_slope_mw_per_c", sens)
        self.assertIn("temperature_demand_correlation", sens)
        self.assertIn("scientific_disclaimer", sens)
        self.assertIsInstance(sens["cooling_sensitivity_slope_mw_per_c"], float)

    def test_chronological_split_and_weather_model_comparison(self):
        """Tests chronological out-of-sample comparison with vs without weather features."""
        # Synthetic time-series of 400 hours
        hours = 400
        demand_vals = [8000.0 + 1000.0 * np.sin(2.0 * np.pi * i / 24.0) + (i % 168) * 10.0 for i in range(hours)]
        test_df = pd.DataFrame({
            "Date": ["2025-05-01"] * hours,
            "Month": [5] * hours,
            "Hour": [(i % 24) + 1 for i in range(hours)],
            "Demand_MW": demand_vals
        })
        
        comp = compare_demand_forecast_with_weather(test_df, test_hours=48, station_name="Science Garden")
        self.assertEqual(comp["test_horizon_hours"], 48)
        self.assertIn("baseline_model", comp)
        self.assertIn("weather_augmented_model", comp)
        self.assertIn("performance_improvement", comp)
        self.assertTrue(comp["baseline_model"]["MAPE_pct"] >= 0.0)
        self.assertTrue(comp["weather_augmented_model"]["MAPE_pct"] >= 0.0)

    def test_external_factors_template_schema(self):
        """Verifies the standardized 19-column schema template exists and has correct columns."""
        template_path = os.path.join(ROOT_DIR, "cleaned_datasets", "luzon_external_factors_template.csv")
        self.assertTrue(os.path.exists(template_path))
        df = pd.read_csv(template_path)
        expected_19_cols = [
            "DateTime", "Temperature_C", "Heat_Index_C", "Humidity_Percent", "Rainfall_mm",
            "Weather_Condition", "Province", "Power_Plant", "Generation_Company",
            "Installed_Capacity_MW", "Dependable_Capacity_MW", "Available_Capacity_MW",
            "Actual_Generation_MW", "Planned_Outage_MW", "Forced_Outage_MW",
            "Derated_Capacity_MW", "Transmission_Constraint_MW", "Source", "Verification_Status"
        ]
        self.assertEqual(len(df.columns), 19)
        self.assertEqual(list(df.columns), expected_19_cols)


if __name__ == "__main__":
    unittest.main()
