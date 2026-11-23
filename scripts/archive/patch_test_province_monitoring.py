"""
scripts/patch_test_province_monitoring.py
Adds new comprehensive unit tests to tests/test_province_monitoring.py to satisfy KISLAP Step 12 Task 6:
- Province filtering and search
- Multiple province selection
- Missing provincial data handling
- Data source classification
- Interruption calculations & refusal protocol
- Capacity summaries (installed vs dependable)
- Data completeness scoring & matrix
- Prevention of false provincial disaggregation
"""

import os

test_file = os.path.join("tests", "test_province_monitoring.py")

with open(test_file, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Update imports
old_import_target = "generate_province_map_figure"
new_imports = "generate_province_map_figure,\n    search_provinces,\n    calculate_province_data_completeness,\n    get_province_data_availability_matrix"

if "search_provinces" not in content and old_import_target in content:
    content = content.replace(old_import_target, new_imports, 1)

# 2. Add new test methods before if __name__ == "__main__":
new_tests = '''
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
            self.assertIn("Parent Regional", deliv["disclosure"])
'''

if "def test_province_filtering_and_search(" not in content:
    target = 'if __name__ == "__main__":'
    content = content.replace(target, new_tests.strip() + "\n\n\n" + target, 1)
    print("Added new unit tests to tests/test_province_monitoring.py.")

with open(test_file, "w", encoding="utf-8") as f:
    f.write(content)

print("Saved tests/test_province_monitoring.py.")
