"""
tests/test_supply_forecasting.py
Unit and Integration Tests for KISLAP Electricity Supply Forecasting Engine
Geographic Scope: LUZON GRID ONLY (NCR, CAR, Region I-V, MIMAROPA Off-Grid)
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

from src.supply_forecasting import (
    SupplyScenarioConfig,
    get_default_scenario_configs,
    load_weekly_supply_outlook,
    load_dependable_capacity_benchmarks,
    validate_luzon_geographic_scope,
    calculate_scenario_available_supply,
    generate_multi_scenario_outlook,
    assess_forecasting_horizon_support,
    calculate_reserve_adequacy_metrics,
    classify_future_reserve_alert,
    evaluate_future_reserve_adequacy,
    run_horizon_supply_demand_assessment,
    DOE_ON_GRID_DEPENDABLE_BENCHMARKS,
    DOE_OFF_GRID_DEPENDABLE_BENCHMARKS
)


class TestSupplyForecasting(unittest.TestCase):
    """Test suite for scenario-based electricity supply forecasting and reserve adequacy."""

    def setUp(self):
        self.default_scenarios = get_default_scenario_configs()
        self.base_available_mw = 17500.0
        self.sample_demand_mw = 14000.0

    # 1. Weekly supply dataset preparation
    def test_weekly_supply_dataset_preparation(self):
        """Verifies that the extracted weekly supply dataset exists, has 156 rows, and has expected columns."""
        df = load_weekly_supply_outlook()
        self.assertFalse(df.empty, "Weekly supply outlook dataframe is empty.")
        self.assertEqual(len(df), 156, f"Expected 156 weekly records (3 years x 52 weeks), got {len(df)}")
        
        required_cols = [
            "Grid", "Year", "Week", "Start Date", "End Date", "Dependable MW",
            "Available MW", "Planned Outage MW", "Planned Outage Derived MW",
            "Demand MW", "Operating Margin MW", "Source"
        ]
        for col in required_cols:
            self.assertIn(col, df.columns, f"Required column '{col}' missing from weekly outlook.")
            
        # Verify years covered
        years = sorted(df["Year"].unique().tolist())
        self.assertEqual(years, [2024, 2025, 2026], f"Unexpected years in outlook: {years}")
        
        # Verify all weeks are 1 to 52
        for y in years:
            sub = df[df["Year"] == y]
            self.assertEqual(len(sub), 52, f"Year {y} does not have exactly 52 weeks.")
            self.assertEqual(sub["Week"].min(), 1)
            self.assertEqual(sub["Week"].max(), 52)
            
        # Verify Available MW and Demand MW have no nulls
        self.assertTrue(df["Available MW"].notna().all(), "Found NaN in Available MW.")
        self.assertTrue(df["Demand MW"].notna().all(), "Found NaN in Demand MW.")

    # 2. Missing and invalid data handling
    def test_missing_and_invalid_data_handling(self):
        """Tests that None, NaN, inf, and negative inputs are handled gracefully without uncaught exceptions."""
        cfg = self.default_scenarios["Moderate"]
        
        # calculate_scenario_available_supply with invalid inputs
        for invalid in [None, np.nan, np.inf, -np.inf]:
            res = calculate_scenario_available_supply(invalid, cfg)
            self.assertFalse(res["is_valid"])
            self.assertTrue(np.isnan(res["projected_supply_mw"]))
            
        # calculate_reserve_adequacy_metrics with invalid inputs
        res_m = calculate_reserve_adequacy_metrics(None, 14000.0)
        self.assertFalse(res_m["is_valid"])
        res_m2 = calculate_reserve_adequacy_metrics(17000.0, -100.0)
        self.assertFalse(res_m2["is_valid"])
        
        # classify_future_reserve_alert with missing inputs
        alert_res = classify_future_reserve_alert(np.nan, 14000.0)
        self.assertEqual(alert_res["risk_classification"], "INSUFFICIENT DATA")

    # 3. Scenario calculations
    def test_scenario_calculations(self):
        """Verifies mathematical correctness of Optimistic, Moderate, and Stressed projections."""
        base_mw = 17000.0
        
        # Optimistic: Deductions = 0
        opt_res = calculate_scenario_available_supply(base_mw, self.default_scenarios["Optimistic"])
        self.assertEqual(opt_res["projected_supply_mw"], 17000.0)
        self.assertEqual(opt_res["total_hypothetical_deduction_mw"], 0.0)
        
        # Moderate: Deductions = 650.0
        mod_res = calculate_scenario_available_supply(base_mw, self.default_scenarios["Moderate"])
        self.assertEqual(mod_res["projected_supply_mw"], 16350.0)
        self.assertEqual(mod_res["total_hypothetical_deduction_mw"], 650.0)
        
        # Stressed: Deductions = 1300 + 500 = 1800
        str_res = calculate_scenario_available_supply(base_mw, self.default_scenarios["Stressed"])
        self.assertEqual(str_res["projected_supply_mw"], 15200.0)
        self.assertEqual(str_res["total_hypothetical_deduction_mw"], 1800.0)
        
        # Floor test: Supply cannot be negative
        low_base = 500.0
        str_low = calculate_scenario_available_supply(low_base, self.default_scenarios["Stressed"])
        self.assertEqual(str_low["projected_supply_mw"], 0.0)

    # 4. Configurable outage allowances
    def test_configurable_outage_allowances(self):
        """Tests custom scenario configurations with custom allowances and parameter validation."""
        custom_cfg = SupplyScenarioConfig(
            scenario_name="Custom Severe Outage",
            unplanned_outage_allowance_mw=2000.0,
            capacity_derating_mw=800.0,
            assumptions_description="Custom test stress run"
        )
        res = calculate_scenario_available_supply(18000.0, custom_cfg)
        self.assertEqual(res["projected_supply_mw"], 15200.0)
        self.assertEqual(res["total_hypothetical_deduction_mw"], 2800.0)
        
        # Negative values must raise ValueError
        with self.assertRaises(ValueError):
            SupplyScenarioConfig("Invalid", unplanned_outage_allowance_mw=-100.0)
        with self.assertRaises(ValueError):
            SupplyScenarioConfig("Invalid", capacity_derating_mw=-50.0)

    # 5. Dependable capacity validation & discrepancy reconciliation
    def test_dependable_capacity_validation(self):
        """Validates benchmark dependable capacity and discrepancy reconciliation data."""
        bench = load_dependable_capacity_benchmarks()
        self.assertIn("benchmarks_by_year", bench)
        self.assertIn("discrepancy_reconciliation", bench)
        
        # Check verified 2024 and 2025 On-Grid benchmarks
        self.assertEqual(bench["benchmarks_by_year"][2024]["on_grid_dependable_mw"], 18770.0)
        self.assertEqual(bench["benchmarks_by_year"][2025]["on_grid_dependable_mw"], 20340.0)
        
        # Verify reconciliation notes exist
        recon = bench["discrepancy_reconciliation"]
        self.assertEqual(recon["accepted_grid_benchmark"], 20340.0)
        self.assertIn("justification", recon)
        self.assertIn("off_grid_inclusion", recon)

    # 6. Supply-demand integration
    def test_supply_demand_integration(self):
        """Verifies multi-scenario reserve adequacy integration and high-level orchestrator."""
        eval_res = evaluate_future_reserve_adequacy(
            demand_forecast_mw=14500.0,
            available_supply_base_mw=17500.0
        )
        self.assertIn("Optimistic", eval_res)
        self.assertIn("Moderate", eval_res)
        self.assertIn("Stressed", eval_res)
        
        for sc_name in ["Optimistic", "Moderate", "Stressed"]:
            d = eval_res[sc_name]
            self.assertIn("scenario_config", d)
            self.assertIn("supply_details", d)
            self.assertIn("reserve_metrics", d)
            self.assertIn("alert_assessment", d)
            
        # Test orchestrator
        orch = run_horizon_supply_demand_assessment(
            horizon_str="Next 7 Days",
            forecasted_peak_demand_mw=14200.0,
            target_year=2025
        )
        self.assertEqual(orch["horizon_assessed"], "Next 7 Days")
        self.assertEqual(orch["target_year"], 2025)
        self.assertIn("scenario_evaluations", orch)

    # 7. Reserve calculations
    def test_reserve_calculations(self):
        """Tests Operating Reserve, Reserve Margin, and Supply-Demand Gap mathematical formulas."""
        supply = 18000.0
        demand = 15000.0
        res = calculate_reserve_adequacy_metrics(supply, demand)
        
        expected_op_res = 3000.0
        expected_margin = (3000.0 / 15000.0) * 100.0  # 20.0%
        expected_gap = -3000.0  # Negative = surplus
        
        self.assertAlmostEqual(res["operating_reserve_mw"], expected_op_res, places=2)
        self.assertAlmostEqual(res["reserve_margin_pct"], expected_margin, places=2)
        self.assertAlmostEqual(res["supply_gap_mw"], expected_gap, places=2)
        self.assertFalse(res["is_deficit"])
        
        # Test deficit case
        deficit_res = calculate_reserve_adequacy_metrics(14000.0, 15000.0)
        self.assertEqual(deficit_res["operating_reserve_mw"], -1000.0)
        self.assertEqual(deficit_res["supply_gap_mw"], 1000.0)
        self.assertTrue(deficit_res["is_deficit"])

    # 8. Forecast horizon limitations
    def test_forecast_horizon_limitations(self):
        """Checks horizon compatibility assessment and structural limitation documentation."""
        h24 = assess_forecasting_horizon_support("Next 24 Hours")
        self.assertFalse(h24["is_temporally_comparable"])
        self.assertEqual(h24["support_classification"], "Supported with Structural Limitation")
        self.assertIn("hourly", h24["notes"].lower())
        
        h7 = assess_forecasting_horizon_support("Next 7 Days")
        self.assertTrue(h7["is_temporally_comparable"])
        self.assertEqual(h7["support_classification"], "Fully Supported")
        
        h14 = assess_forecasting_horizon_support("Next 14 Days")
        self.assertTrue(h14["is_temporally_comparable"])
        
        h30 = assess_forecasting_horizon_support("Next 30 Days")
        self.assertTrue(h30["is_temporally_comparable"])
        
        h_bad = assess_forecasting_horizon_support("Next 100 Years")
        self.assertEqual(h_bad["support_classification"], "Unsupported Horizon")

    # 9. Luzon-only geographic filtering
    def test_luzon_only_geographic_filtering(self):
        """Ensures that geographic validation retains Luzon and strictly drops Visayas and Mindanao records."""
        sample_data = pd.DataFrame({
            "Grid": ["Luzon", "Visayas", "Mindanao", "LUZON", "Luzon"],
            "Region": ["NCR", "Region VII", "Region XI", "Region III", "Cebu"],
            "Available MW": [16000, 3000, 2500, 17000, 16500]
        })
        cleaned = validate_luzon_geographic_scope(sample_data, location_col="Grid")
        self.assertEqual(len(cleaned), 2, "Failed to drop Visayas, Mindanao, or rogue Cebu row.")
        self.assertTrue((cleaned["Grid"].str.upper() == "LUZON").all())
        self.assertNotIn("Region VII", cleaned["Region"].values)
        self.assertNotIn("Region XI", cleaned["Region"].values)
        self.assertNotIn("Cebu", cleaned["Region"].values)

    # 10. MIMAROPA off-grid distinction
    def test_mimaropa_off_grid_distinction(self):
        """Verifies that MIMAROPA off-grid dependable capacity is kept distinct from interconnected grid reserves."""
        bench = load_dependable_capacity_benchmarks()
        
        on_grid_2024 = bench["benchmarks_by_year"][2024]["on_grid_dependable_mw"]
        off_grid_2024 = bench["benchmarks_by_year"][2024]["off_grid_dependable_mw"]
        self.assertEqual(on_grid_2024, 18770.0)
        self.assertEqual(off_grid_2024, 476.0)
        self.assertNotEqual(on_grid_2024, on_grid_2024 + off_grid_2024)
        
        on_grid_2025 = bench["benchmarks_by_year"][2025]["on_grid_dependable_mw"]
        off_grid_2025 = bench["benchmarks_by_year"][2025]["off_grid_dependable_mw"]
        self.assertEqual(on_grid_2025, 20340.0)
        self.assertEqual(off_grid_2025, 544.0)

    # 11. Alert classification
    def test_alert_classification(self):
        """Tests Normal, Yellow Risk, Red Risk, and Supply Deficit alert thresholds and disclaimer flags."""
        demand = 14000.0  # Regulating reserve = 4% = 560 MW. Total spinning req = 668 + 560 = 1,228 MW
        
        # Normal: Operating reserve >= 1,228 MW
        normal_alert = classify_future_reserve_alert(operating_reserve_mw=1500.0, forecasted_demand_mw=demand)
        self.assertEqual(normal_alert["risk_classification"], "NORMAL")
        self.assertEqual(normal_alert["status_color"], "#38a169")
        self.assertFalse(normal_alert["is_official_ngcp_alert"])
        self.assertTrue(normal_alert["is_analytical_projection"])
        
        # Yellow Risk: 668 MW <= Operating reserve < 1,228 MW
        yellow_alert = classify_future_reserve_alert(operating_reserve_mw=800.0, forecasted_demand_mw=demand)
        self.assertEqual(yellow_alert["risk_classification"], "YELLOW RISK")
        self.assertEqual(yellow_alert["status_color"], "#d69e2e")
        
        # Red Risk: 0 MW <= Operating reserve < 668 MW
        red_alert = classify_future_reserve_alert(operating_reserve_mw=400.0, forecasted_demand_mw=demand)
        self.assertEqual(red_alert["risk_classification"], "RED RISK")
        self.assertEqual(red_alert["status_color"], "#dd6b20")
        
        # Supply Deficit: Operating reserve < 0 MW
        deficit_alert = classify_future_reserve_alert(operating_reserve_mw=-250.0, forecasted_demand_mw=demand)
        self.assertEqual(deficit_alert["risk_classification"], "SUPPLY DEFICIT")
        self.assertEqual(deficit_alert["status_color"], "#e53e3e")

    # 12. No fabricated data behavior
    def test_no_fabricated_data_behavior(self):
        """Verifies that unstated data is marked NaN and scenario allowances are flagged as hypothetical."""
        df = load_weekly_supply_outlook()
        # Explicit Planned Outage MW was not in the PDF table, so it must be NaN
        self.assertTrue(df["Planned Outage MW"].isna().all(), "Planned Outage MW should be NaN (unreported in table).")
        
        # Scenario configs must have is_hypothetical_parameter == True
        for sc_name, sc_cfg in self.default_scenarios.items():
            self.assertTrue(sc_cfg.is_hypothetical_parameter)
            calc = calculate_scenario_available_supply(17000.0, sc_cfg)
            self.assertTrue(calc["is_hypothetical_parameter"])


if __name__ == "__main__":
    unittest.main()
