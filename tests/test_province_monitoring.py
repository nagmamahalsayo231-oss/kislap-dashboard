"""
tests/test_province_monitoring.py
Unit Test Suite for KISLAP Province-Level Electricity Monitoring System.

Geographic Scope: LUZON ONLY (NCR, CAR, Regions I-V, and MIMAROPA Off-Grid)
Strictly excludes Visayas and Mindanao.
"""

import os
import sys
import unittest
import pandas as pd
import plotly.graph_objects as go

# Add src to path
SRC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from province_monitoring import (
    LUZON_PROVINCES,
    validate_luzon_province_scope,
    get_all_provinces,
    get_all_regions,
    get_provinces_by_region,
    get_province_metadata,
    get_province_power_plants,
    calculate_province_capacity_summary,
    get_province_regional_energy_delivery,
    get_province_weather_profile,
    evaluate_province_supply_shortage_risk,
    evaluate_province_interruption_probability,
    build_multi_province_comparison,
    generate_province_map_figure,
    search_provinces,
    calculate_province_data_completeness,
    get_province_data_availability_matrix,
    is_province,
    get_actual_provinces,
    get_all_entities
)


class TestProvinceMonitoring(unittest.TestCase):
    """Comprehensive test cases for Province-Level Monitoring and Analytics."""

    def test_registry_completeness_and_provinces_count(self):
        """Verifies that all 38 official Luzon provinces and 1 special administrative region (NCR) are registered."""
        all_entities = get_all_entities()
        self.assertEqual(len(all_entities), 39, "Expected exactly 39 Luzon sub-national entities (38 provinces + 1 NCR).")
        self.assertIn("Metro Manila (NCR)", all_entities)

        actual_provinces = get_actual_provinces()
        self.assertEqual(len(actual_provinces), 38, "Expected exactly 38 actual Luzon provinces.")
        self.assertNotIn("Metro Manila (NCR)", actual_provinces, "Metro Manila must NOT be counted as a province.")
        self.assertFalse(is_province("Metro Manila (NCR)"), "Metro Manila must have entity_type != Province.")
        self.assertTrue(is_province("Batangas"), "Batangas must have entity_type == Province.")
        self.assertTrue(is_province("Pangasinan"))
        self.assertTrue(is_province("Palawan"))
        self.assertTrue(is_province("Batanes"))

    def test_geographic_scope_strict_rejection_visayas_mindanao(self):
        """Ensures that non-Luzon locations (Visayas and Mindanao) are strictly rejected."""
        non_luzon_entities = [
            "Cebu", "Iloilo", "Bohol", "Leyte", "Negros Occidental", "Negros Oriental",
            "Davao del Sur", "Misamis Oriental", "Zamboanga del Sur", "South Cotabato"
        ]
        for place in non_luzon_entities:
            self.assertFalse(
                validate_luzon_province_scope(place),
                f"Security breach: Non-Luzon entity '{place}' passed geographic validation!"
            )

    def test_region_filtering(self):
        """Tests that regional filtering returns correct province subsets."""
        car_provinces = get_provinces_by_region("CAR")
        self.assertEqual(len(car_provinces), 6)
        self.assertIn("Benguet", car_provinces)
        self.assertIn("Abra", car_provinces)

        reg1_provinces = get_provinces_by_region("Region I")
        self.assertEqual(len(reg1_provinces), 4)
        self.assertIn("Pangasinan", reg1_provinces)
        self.assertIn("Ilocos Norte", reg1_provinces)

        all_regions = get_all_regions()
        self.assertIn("All Regions", all_regions)
        self.assertIn("NCR", all_regions)
        self.assertIn("CAR", all_regions)
        self.assertIn("Region IV-B", all_regions)

    def test_province_capacity_aggregation_with_plants(self):
        """Verifies capacity calculations for major generation hub provinces."""
        # Batangas has major CCGT and coal fleet
        batangas_cap = calculate_province_capacity_summary("Batangas")
        self.assertEqual(batangas_cap["data_status"], "VERIFIED DATA AVAILABLE")
        self.assertGreater(batangas_cap["dependable_capacity_mw"], 3500.0)
        self.assertGreaterEqual(batangas_cap["plant_count"], 7)
        self.assertTrue(batangas_cap["installed_capacity_mw"] >= batangas_cap["dependable_capacity_mw"])

        # Pangasinan has Sual Coal and San Roque Hydro
        pang_cap = calculate_province_capacity_summary("Pangasinan")
        self.assertGreater(pang_cap["dependable_capacity_mw"], 1500.0)
        self.assertEqual(pang_cap["plant_count"], 2)

    def test_province_capacity_aggregation_without_plants(self):
        """Verifies that provinces without commercial generating assets are marked correctly."""
        abra_cap = calculate_province_capacity_summary("Abra")
        self.assertEqual(abra_cap["data_status"], "NO VERIFIED PLANT DATA")
        self.assertEqual(abra_cap["dependable_capacity_mw"], 0.0)
        self.assertEqual(abra_cap["plant_count"], 0)

    def test_mimaropa_and_batanes_offgrid_isolation(self):
        """Verifies that island missionary jurisdictions are explicitly flagged as off-grid."""
        offgrid_provinces = ["Palawan", "Oriental Mindoro", "Occidental Mindoro", "Marinduque", "Romblon", "Batanes"]
        for p in offgrid_provinces:
            meta = get_province_metadata(p)
            self.assertTrue(meta["is_offgrid"], f"Expected {p} to be identified as off-grid system.")
            self.assertTrue(meta["is_island"], f"Expected {p} to be flagged as island.")

    def test_regional_delivery_data_mapping(self):
        """Verifies mapping of provinces to regional energy delivery time-series."""
        # Pampanga is in Region III
        pampanga_del = get_province_regional_energy_delivery("Pampanga")
        self.assertTrue(pampanga_del["has_regional_series"])
        self.assertEqual(pampanga_del["parent_region"], "Region III")
        self.assertGreater(pampanga_del["latest_annual_twh"], 10.0)
        self.assertIn("REGIONAL DATA ONLY", pampanga_del["disclosure"])

        # Metro Manila is in NCR
        ncr_del = get_province_regional_energy_delivery("Metro Manila (NCR)")
        self.assertTrue(ncr_del["has_regional_series"])
        self.assertGreater(ncr_del["latest_annual_twh"], 45.0)

    def test_weather_profile_normals_and_heat_index(self):
        """Tests retrieval of PAGASA climatological normals and heat index indicators."""
        benguet_wx = get_province_weather_profile("Benguet")
        # Baguio is cool mountain climate
        self.assertLess(benguet_wx["mean_temperature_c"], 22.0)

        ncr_wx = get_province_weather_profile("Metro Manila (NCR)")
        # Science Garden has high summer temperatures
        self.assertGreater(ncr_wx["max_temperature_c"], 33.0)
        self.assertIn(ncr_wx["heat_index_tier"], ["DANGER", "EXTREME CAUTION", "CAUTION", "EXTREME DANGER"])

    def test_shortage_risk_decoupling_from_interruption_probability(self):
        """Verifies that shortage risk is explicitly decoupled from interruption probability."""
        risk = evaluate_province_supply_shortage_risk("Cavite")
        self.assertFalse(risk["is_empirical_probability"])
        self.assertIn("HEURISTIC RISK SCORE", risk["score_label"])
        self.assertIn("PHYSICAL GRID WHEELING NOTICE", risk["disclaimer"])
        # Cavite has minimal local generation, but interconnected grid provides power
        self.assertNotEqual(risk["shortage_risk_tier"], "CRITICAL DEFICIT")

    def test_interruption_data_sufficiency_refusal(self):
        """Verifies formal refusal to predict blackout probabilities on zero events."""
        prob_eval = evaluate_province_interruption_probability("Pangasinan")
        self.assertTrue(prob_eval["is_refused"])
        self.assertIsNone(prob_eval["probability_pct"])
        self.assertEqual(prob_eval["status"], "INSUFFICIENT VERIFIED INTERRUPTION DATA")
        self.assertIn("Anti-Fabrication", prob_eval["policy"])

    def test_multi_province_comparison_table(self):
        """Verifies that multi-province comparison DataFrame has required columns and correct shape."""
        selected = ["Metro Manila (NCR)", "Batangas", "Palawan", "Benguet"]
        comp_df = build_multi_province_comparison(selected)
        self.assertEqual(len(comp_df), 4)
        required_cols = [
            "Province", "Region", "Grid Type", "Historical Demand",
            "Dependable Supply (MW)", "Installed Supply (MW)",
            "Supply Shortage Risk", "Interruption Probability"
        ]
        for col in required_cols:
            self.assertIn(col, comp_df.columns)

    def test_map_figure_generation(self):
        """Verifies that Plotly Scattergeo map generates successfully with Luzon coordinates."""
        fig = generate_province_map_figure(["Batangas", "Pangasinan", "Metro Manila (NCR)"])
        self.assertIsInstance(fig, go.Figure)
        self.assertGreater(len(fig.data), 0)
        self.assertEqual(fig.layout.geo.scope, "asia")


    def test_province_filtering_and_search(self):
        """Verifies searching and filtering provinces by name, capital, DU, and region."""
        # Search by franchise DU
        meralco_provs = search_provinces("Meralco", "All Regions")
        self.assertIn("Metro Manila (NCR)", meralco_provs)
        self.assertIn("Batangas", meralco_provs)
        self.assertIn("Bulacan", meralco_provs)

        # Search by capital city
        baguio_provs = search_provinces("Baguio", "CAR")
        self.assertIn("Benguet", baguio_provs)

        # Search with regional filter
        reg1_search = search_provinces("Pangasinan", "Region I")
        self.assertEqual(reg1_search, ["Pangasinan"])

        # Non-matching search in region
        empty_search = search_provinces("Palawan", "CAR")
        self.assertEqual(empty_search, [])

    def test_multiple_province_selection(self):
        """Verifies multi-province selection across 1, 5, and all 39 provinces."""
        # Single selection
        single_df = build_multi_province_comparison(["Batangas"])
        self.assertEqual(len(single_df), 1)

        # 5 provinces selection
        subset = ["Metro Manila (NCR)", "Batangas", "Pangasinan", "Bataan", "Palawan"]
        subset_df = build_multi_province_comparison(subset)
        self.assertEqual(len(subset_df), 5)

        # All 39 provinces
        all_provs = get_all_provinces()
        all_df = build_multi_province_comparison(all_provs)
        self.assertEqual(len(all_df), 39)

    def test_missing_provincial_data_handling(self):
        """Verifies that missing provincial indicators display 'Data Not Available' and never substitute zero."""
        comp_df = build_multi_province_comparison(["Cavite", "Pampanga", "Metro Manila (NCR)"])
        for idx, row in comp_df.iterrows():
            # Actual generation must show Data Not Available, not 0
            self.assertEqual(row["Actual Generation"], "Data Not Available")
            # Verified interruptions must show Data Not Available, not arbitrary 0 without label
            self.assertIn("Data Not Available", row["Verified Interruptions"])
            # Average duration must show Data Not Available
            self.assertEqual(row["Average Interruption Duration"], "Data Not Available")

    def test_data_source_classification(self):
        """Verifies correct taxonomy classification of audited datasets."""
        comp = calculate_province_data_completeness("Batangas")
        indicators = comp["indicators"]

        valid_classes = [
            "Verified Actual Data",
            "Historical Data",
            "Historical Data (PAGASA Normals)",
            "Proxy or Regional Data",
            "Unavailable Data",
            "Unavailable Data (Refused)"
        ]

        for ind_name, data in indicators.items():
            classification = data["classification"]
            self.assertIn(
                classification,
                valid_classes,
                f"Indicator '{ind_name}' has unrecognized classification '{classification}'"
            )

        # Demand must be Proxy or Regional Data
        self.assertEqual(indicators["historical_demand"]["classification"], "Proxy or Regional Data")
        # Actual generation must be Unavailable Data
        self.assertEqual(indicators["actual_generation"]["classification"], "Unavailable Data")
        # Installed & Dependable capacity must be Verified Actual Data
        self.assertEqual(indicators["installed_capacity"]["classification"], "Verified Actual Data")
        self.assertEqual(indicators["dependable_capacity"]["classification"], "Verified Actual Data")

    def test_interruption_calculations_and_refusal(self):
        """Verifies formal refusal string and refusal on 0 events."""
        prob = evaluate_province_interruption_probability("Batangas")
        self.assertTrue(prob["is_refused"])
        self.assertEqual(prob["refusal_heading"], "Insufficient Verified Interruption Data for Provincial Prediction")
        self.assertEqual(prob["saifi_status"], "Data Not Available")
        self.assertEqual(prob["saidi_status"], "Data Not Available")
        self.assertIn("ERC Resolution No. 12", prob["regulatory_standard"])

    def test_capacity_summaries_installed_vs_dependable(self):
        """Verifies that installed capacity >= dependable capacity and derated MW is mathematically consistent."""
        major_hubs = ["Batangas", "Bataan", "Pangasinan", "Zambales", "Quezon", "Ilocos Norte"]
        for p in major_hubs:
            cap = calculate_province_capacity_summary(p)
            self.assertGreater(cap["installed_capacity_mw"], 0.0)
            self.assertGreater(cap["dependable_capacity_mw"], 0.0)
            self.assertGreaterEqual(
                cap["installed_capacity_mw"],
                cap["dependable_capacity_mw"],
                f"Installed capacity must be >= dependable capacity for {p}"
            )
            expected_derated = round(cap["installed_capacity_mw"] - cap["dependable_capacity_mw"], 1)
            self.assertAlmostEqual(cap["derated_capacity_mw"], expected_derated, places=1)

    def test_data_completeness_scoring(self):
        """Verifies completeness scoring across all 39 provinces and matrix generation."""
        matrix_df = get_province_data_availability_matrix()
        self.assertEqual(len(matrix_df), 39)
        self.assertIn("Data Completeness (%)", matrix_df.columns)

        for idx, row in matrix_df.iterrows():
            pct = row["Data Completeness (%)"]
            self.assertGreaterEqual(pct, 0.0)
            self.assertLessEqual(pct, 100.0)

        # Batangas (host of major generation fleet) should have completeness >= 44.4%
        batangas_comp = calculate_province_data_completeness("Batangas")
        self.assertGreaterEqual(batangas_comp["completeness_pct"], 44.0)

    def test_prevention_of_false_provincial_disaggregation(self):
        """Asserts that Luzon grid-level demand (15,006 MW peak) is NEVER divided equally among provinces."""
        for p in ["Cavite", "Rizal", "Bulacan", "Laguna"]:
            deliv = get_province_regional_energy_delivery(p)
            # Must NOT claim provincial demand
            self.assertIn("REGIONAL DATA ONLY", deliv["disclosure"])
            self.assertIn("parent administrative region", deliv["disclosure"])


if __name__ == "__main__":
    unittest.main()
