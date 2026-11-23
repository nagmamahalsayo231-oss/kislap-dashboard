"""
tests/test_supply_constraints.py - Unit & Integration Tests for Supply Constraints Engine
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

from src.supply_constraints import (
    validate_capacity_metrics_distinction,
    load_genco_portfolio,
    calculate_genco_market_shares,
    calculate_aggregate_supply_constraints,
    separate_mimaropa_offgrid_capacity,
    load_weekly_technology_outages
)


class TestSupplyConstraints(unittest.TestCase):
    """Test suite for generation company supply constraints and plant availability."""

    def test_installed_vs_dependable_vs_available_validation(self):
        """Tests that Installed >= Dependable >= Available physical constraints are checked."""
        # Valid hierarchy
        res = validate_capacity_metrics_distinction(
            installed_mw=1200.0,
            dependable_mw=1150.0,
            available_mw=1000.0
        )
        self.assertTrue(res["is_physically_sound"])
        self.assertEqual(res["mechanical_derated_mw"], 50.0)
        self.assertEqual(res["outage_derated_mw"], 150.0)
        self.assertEqual(len(res["warnings"]), 0)

        # Invalid: Dependable > Installed
        res_inv = validate_capacity_metrics_distinction(
            installed_mw=1000.0,
            dependable_mw=1200.0,
            available_mw=900.0
        )
        self.assertFalse(res_inv["is_physically_sound"])
        self.assertTrue(any("exceeds installed" in w for w in res_inv["warnings"]))

    def test_unit_distinction_mw_vs_mwh(self):
        """Tests distinction between instantaneous MW and integrated energy MWh."""
        res = validate_capacity_metrics_distinction(
            installed_mw=1000.0,
            dependable_mw=1000.0,
            available_mw=1000.0,
            generation_mwh=20000.0
        )
        self.assertIn("actual_generation_mwh", res)
        self.assertEqual(res["max_possible_24h_mwh"], 24000.0)
        self.assertEqual(len(res["warnings"]), 0)

        # Exceeding 24h physical limit
        res_over = validate_capacity_metrics_distinction(
            installed_mw=1000.0,
            dependable_mw=1000.0,
            available_mw=1000.0,
            generation_mwh=30000.0  # > 24,000 MWh
        )
        self.assertTrue(any("exceeds 24-hour dependable limit" in w for w in res_over["warnings"]))

    def test_genco_portfolio_loader_and_market_shares(self):
        """Tests loading verified GenCo portfolio and calculating HHI."""
        df = load_genco_portfolio(include_offgrid=False)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertGreater(len(df), 20)
        self.assertTrue(all(df["Grid_Connection"] == "Grid-Connected"))

        shares = calculate_genco_market_shares(df)
        self.assertIsInstance(shares, pd.DataFrame)
        self.assertIn("Market_Share_Pct", shares.columns)
        self.assertIn("HHI", shares.attrs)
        self.assertGreater(shares.attrs["HHI"], 1500.0)  # Moderate-to-high concentration
        self.assertAlmostEqual(shares["Market_Share_Pct"].sum(), 100.0, places=1)

        # Top companies check
        top_gencos = shares["Generation_Company"].tolist()
        self.assertIn("San Miguel Global Power", top_gencos[:2])
        self.assertIn("Aboitiz Power", top_gencos[:3])

    def test_mimaropa_offgrid_isolation_rule(self):
        """Tests strict physical separation between mainland grid and MIMAROPA off-grid systems."""
        mimaropa = separate_mimaropa_offgrid_capacity()
        self.assertIn("interconnected_luzon_grid", mimaropa)
        self.assertIn("mimaropa_offgrid_systems", mimaropa)

        ongrid_dep = mimaropa["interconnected_luzon_grid"]["dependable_capacity_mw"]
        offgrid_dep = mimaropa["mimaropa_offgrid_systems"]["dependable_capacity_mw"]

        self.assertGreater(ongrid_dep, 10000.0)
        self.assertGreater(offgrid_dep, 300.0)
        self.assertLess(offgrid_dep, 1500.0)
        self.assertIn("Palawan", mimaropa["mimaropa_offgrid_systems"]["provinces_included"])
        self.assertIn("Strictly excluded", mimaropa["mimaropa_offgrid_systems"]["regulatory_rule"])

    def test_aggregate_supply_constraints_calculation(self):
        """Tests calculation of total unavailable MW and net available supply."""
        res = calculate_aggregate_supply_constraints(
            dependable_mw=17000.0,
            planned_outage_mw=1500.0,
            forced_outage_mw=600.0,
            ambient_derated_mw=300.0
        )
        self.assertEqual(res["total_unavailable_mw"], 2400.0)
        self.assertEqual(res["net_available_supply_mw"], 14600.0)
        self.assertAlmostEqual(res["availability_factor_pct"], (14600 / 17000) * 100.0, places=2)
        self.assertAlmostEqual(res["constraint_ratio_pct"], (2400 / 17000) * 100.0, places=2)

    def test_weekly_gomp_outage_loader(self):
        """Tests loading 156-week NGCP outlook and computing outage rates."""
        df = load_weekly_technology_outages()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 156)
        self.assertIn("Outage_Rate_Pct", df.columns)
        self.assertIn("Thermal_Available_MW", df.columns)
        self.assertIn("Renewable_Available_MW", df.columns)
        self.assertTrue((df["Outage_Rate_Pct"] >= 0.0).all())

    def test_missing_and_invalid_data_handling(self):
        """Tests handling of negative or invalid inputs without crashing."""
        with self.assertRaises(ValueError):
            validate_capacity_metrics_distinction(-500.0, 100.0, 100.0)

        with self.assertRaises(ValueError):
            validate_capacity_metrics_distinction(1000.0, -100.0, 100.0)

        res_zero = calculate_aggregate_supply_constraints(0.0, 100.0, 50.0)
        self.assertIn("error", res_zero)
        self.assertEqual(res_zero["net_available_mw"], 0.0)


if __name__ == "__main__":
    unittest.main()
