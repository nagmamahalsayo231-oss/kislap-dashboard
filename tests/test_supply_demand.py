"""
tests/test_supply_demand.py
Unit tests for KISLAP Supply-Demand Analysis Engine (src/supply_demand.py)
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

from supply_demand import (
    calculate_operating_reserve,
    calculate_reserve_margin,
    validate_luzon_scope,
    get_total_capacity_time_series,
    get_capacity_by_technology,
    get_historical_peak_demand,
    analyze_historical_demand,
    build_annual_supply_demand_balance,
    build_monthly_supply_demand_indicative_balance,
    generate_chart_ready_supply_demand,
)


class TestSupplyDemandEngine(unittest.TestCase):

    def test_calculate_operating_reserve_valid(self):
        """Tests standard operating reserve calculation: Capacity - Demand."""
        self.assertEqual(calculate_operating_reserve(15000.0, 12000.0), 3000.0)
        self.assertEqual(calculate_operating_reserve(10000.0, 10000.0), 0.0)
        self.assertEqual(calculate_operating_reserve(9000.0, 10000.0), -1000.0)

    def test_calculate_operating_reserve_invalid_and_missing(self):
        """Tests that None, NaN, or non-numeric inputs return np.nan."""
        self.assertTrue(np.isnan(calculate_operating_reserve(None, 12000.0)))
        self.assertTrue(np.isnan(calculate_operating_reserve(15000.0, None)))
        self.assertTrue(np.isnan(calculate_operating_reserve(np.nan, 12000.0)))
        self.assertTrue(np.isnan(calculate_operating_reserve(15000.0, np.nan)))
        self.assertTrue(np.isnan(calculate_operating_reserve("invalid", 12000.0)))

    def test_calculate_reserve_margin_valid(self):
        """Tests reserve margin percentage calculation: ((Cap - Peak) / Peak) * 100."""
        # Case 1: 15,000 MW dependable, 12,000 MW peak -> (3,000 / 12,000) * 100 = 25.0%
        self.assertAlmostEqual(calculate_reserve_margin(15000.0, 12000.0), 25.0, places=4)

        # Case 2: 20,340 MW dependable (2025 Luzon), 13,839 MW peak (2025 Luzon)
        # Margin = ((20340 - 13839) / 13839) * 100 = 46.9759%
        expected = ((20340.0 - 13839.0) / 13839.0) * 100.0
        self.assertAlmostEqual(calculate_reserve_margin(20340.0, 13839.0), expected, places=4)

        # Case 3: Supply equals demand -> 0.0%
        self.assertAlmostEqual(calculate_reserve_margin(10000.0, 10000.0), 0.0, places=4)

        # Case 4: Deficit: 9,000 MW supply, 10,000 MW demand -> -10.0%
        self.assertAlmostEqual(calculate_reserve_margin(9000.0, 10000.0), -10.0, places=4)

    def test_calculate_reserve_margin_edge_cases(self):
        """Tests division by zero, non-positive peak demand, and missing inputs."""
        self.assertTrue(np.isnan(calculate_reserve_margin(10000.0, 0.0)))
        self.assertTrue(np.isnan(calculate_reserve_margin(10000.0, -500.0)))
        self.assertTrue(np.isnan(calculate_reserve_margin(None, 10000.0)))
        self.assertTrue(np.isnan(calculate_reserve_margin(10000.0, None)))
        self.assertTrue(np.isnan(calculate_reserve_margin(np.nan, 10000.0)))

    def test_luzon_only_geographic_filtering(self):
        """Verifies that geographic validation retains Luzon and rejects non-Luzon records."""
        # Sample mixed DataFrame
        mixed_df = pd.DataFrame({
            "Grid": ["Luzon", "Visayas", "Mindanao", "LUZON"],
            "Demand_MW": [10000, 2500, 2000, 11000]
        })

        # Filtering mode (raise_on_invalid=False)
        cleaned = validate_luzon_scope(mixed_df, grid_col="Grid", raise_on_invalid=False)
        self.assertEqual(len(cleaned), 2)
        self.assertTrue(all(cleaned["Grid"].str.upper() == "LUZON"))

        # Strict validation mode (raise_on_invalid=True)
        with self.assertRaises(ValueError):
            validate_luzon_scope(mixed_df, grid_col="Grid", raise_on_invalid=True)

    def test_luzon_regional_entity_filtering(self):
        """Verifies that regional entity checks filter out Visayas and Mindanao keywords."""
        regional_df = pd.DataFrame({
            "Geographic_Entity": [
                "NCR", "REGION 1 (Ilocos Region)", "REGION VII (Central Visayas)", "REGION XI (Davao Region)"
            ]
        })
        cleaned = validate_luzon_scope(regional_df, entity_col="Geographic_Entity", raise_on_invalid=False)
        self.assertEqual(len(cleaned), 2)
        self.assertIn("NCR", cleaned["Geographic_Entity"].values)
        self.assertIn("REGION 1 (Ilocos Region)", cleaned["Geographic_Entity"].values)

    def test_capacity_time_series_derating(self):
        """Verifies total capacity extraction and confirms dependable <= installed."""
        cap_df = get_total_capacity_time_series(grid_connection="On-Grid")
        self.assertFalse(cap_df.empty)
        self.assertIn("Installed_Capacity_MW", cap_df.columns)
        self.assertIn("Dependable_Capacity_MW", cap_df.columns)
        self.assertIn("Derating_MW", cap_df.columns)
        self.assertIn("Dependable_Ratio_Pct", cap_df.columns)

        # In physical electricity systems, dependable capacity is derated and <= installed
        valid_rows = cap_df.dropna(subset=["Installed_Capacity_MW", "Dependable_Capacity_MW"])
        self.assertTrue((valid_rows["Dependable_Capacity_MW"] <= valid_rows["Installed_Capacity_MW"]).all())
        self.assertTrue((valid_rows["Derating_MW"] >= 0).all())

    def test_annual_supply_demand_balance_compatibility(self):
        """
        Tests the annual supply-demand balance table.
        Verifies correct handling of overlapping (2008-2025) and incompatible periods (pre-2008, post-2025).
        """
        balance = build_annual_supply_demand_balance(grid_connection="On-Grid")
        self.assertFalse(balance.empty)

        # 1. Check overlapping years (2008-2025)
        comparable = balance[balance["Year"].between(2008, 2025)]
        self.assertTrue((comparable["Data_Compatibility_Status"] == "Comparable").all())
        self.assertTrue(comparable["Operating_Reserve_MW"].notna().all())
        self.assertTrue(comparable["Reserve_Margin_Pct"].notna().all())

        # 2. Check pre-2008 years (2003-2007)
        pre_2008 = balance[balance["Year"] < 2008]
        if not pre_2008.empty:
            self.assertTrue(all("Missing Peak Demand" in str(s) for s in pre_2008["Data_Compatibility_Status"]))
            self.assertTrue(pre_2008["Operating_Reserve_MW"].isna().all())

        # 3. Check post-2025 (2026)
        post_2025 = balance[balance["Year"] > 2025]
        if not post_2025.empty:
            self.assertTrue(all("Missing Capacity Data" in str(s) for s in post_2025["Data_Compatibility_Status"]))
            self.assertTrue(post_2025["Operating_Reserve_MW"].isna().all())

        # 4. Verify disclaimer & comparison type label
        self.assertTrue((balance["Comparison_Type"].str.contains("Macro Benchmark")).all())

    def test_demand_analysis_hourly(self):
        """Verifies hourly demand analysis across 113,952 records."""
        stats = analyze_historical_demand("hourly")
        self.assertIn("summary_statistics", stats)
        self.assertIn("diurnal_profile", stats)
        self.assertIn("annual_metrics", stats)

        s = stats["summary_statistics"]
        self.assertEqual(s["record_count"], 113952)
        self.assertGreater(s["mean_mw"], 7000.0)
        self.assertLess(s["mean_mw"], 9000.0)
        self.assertGreater(s["max_mw"], s["min_mw"])

        diurnal = stats["diurnal_profile"]
        self.assertEqual(len(diurnal), 24)
        self.assertEqual(set(diurnal["Hour"]), set(range(1, 25)))

    def test_chart_ready_datasets(self):
        """Verifies chart-ready dataset structure and metrics."""
        chart_data = generate_chart_ready_supply_demand("On-Grid")
        self.assertIn("annual_comparison_tidy", chart_data)
        self.assertIn("technology_mix_annual", chart_data)
        self.assertIn("reserve_margin_trend", chart_data)

        tidy = chart_data["annual_comparison_tidy"]
        self.assertIn("Metric", tidy.columns)
        self.assertIn("Value_MW", tidy.columns)
        self.assertEqual(set(tidy["Metric"].unique()), {"Installed Capacity", "Dependable Capacity", "Peak Demand"})


if __name__ == "__main__":
    unittest.main()
