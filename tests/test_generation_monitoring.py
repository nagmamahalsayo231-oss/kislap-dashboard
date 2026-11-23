"""
tests/test_generation_monitoring.py - Test Suite for Daily GenCo and Power Plant Monitoring Engine
KISLAP: Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts

Geographic Scope: LUZON ONLY (NCR, CAR, Region I to V, and MIMAROPA Off-Grid)
Strictly Excludes: Visayas Grid and Mindanao Grid
"""

import os
import sys
import unittest
import numpy as np
import pandas as pd

# Setup paths
TEST_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(TEST_DIR)
SRC_DIR = os.path.join(ROOT_DIR, "src")
DATA_DIR = os.path.join(ROOT_DIR, "cleaned_datasets")

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from src.generation_monitoring import (
    PLANT_REGISTRY_COLUMNS,
    DAILY_GENERATION_COLUMNS,
    DATA_AVAILABILITY_CLASSIFICATIONS,
    load_power_plant_registry,
    load_daily_generation_reports,
    load_sample_daily_generation_reports,
    validate_plant_record,
    validate_generation_record,
    calculate_generation_overview_kpis,
    summarize_generation_by_company,
    summarize_plants,
    summarize_capacity_by_technology,
    build_generation_availability_matrix,
    generate_power_plant_map,
    import_generation_csv
)
from src.geospatial_engine import validate_luzon_coordinates
from src.province_monitoring import get_all_entities


class TestGenerationMonitoring(unittest.TestCase):
    """
    Test suite verifying schema integrity, geographic bounding, capacity math,
    sample data isolation, duplicate detection, and CSV ingestion in the Generation Monitoring engine.
    """

    def setUp(self):
        """Load baseline datasets."""
        self.plants_df = load_power_plant_registry()
        self.live_gen_df = load_daily_generation_reports(include_samples=False)
        self.sample_gen_df = load_sample_daily_generation_reports()

    def test_power_plant_registry_schema(self):
        """Verifies that all 22 required columns exist in the plant registry and it has 38 plants."""
        self.assertFalse(self.plants_df.empty, "Plant registry must not be empty.")
        self.assertEqual(len(self.plants_df), 38, "Luzon Power Plant Registry must contain exactly 38 verified plants.")
        for col in PLANT_REGISTRY_COLUMNS:
            self.assertIn(col, self.plants_df.columns, f"Missing required column '{col}' in plant registry.")

    def test_daily_generation_schema(self):
        """Verifies that all 17 required columns exist in the daily generation schema."""
        for col in DAILY_GENERATION_COLUMNS:
            self.assertIn(col, self.live_gen_df.columns, f"Missing required column '{col}' in daily generation dataset.")
            self.assertIn(col, self.sample_gen_df.columns, f"Missing required column '{col}' in sample generation dataset.")

    def test_duplicate_plant_detection(self):
        """Verifies that the plant registry contains zero duplicate plant IDs or plant names."""
        dup_ids = self.plants_df[self.plants_df.duplicated(subset=["plant_id"], keep=False)]
        self.assertTrue(dup_ids.empty, f"Found duplicate plant_id in registry: {dup_ids['plant_id'].tolist()}")

        dup_names = self.plants_df[self.plants_df.duplicated(subset=["plant_name"], keep=False)]
        self.assertTrue(dup_names.empty, f"Found duplicate plant_name in registry: {dup_names['plant_name'].tolist()}")

    def test_luzon_geographic_filtering(self):
        """Verifies that all plants strictly reside in Luzon and non-Luzon locations are rejected."""
        valid_entities = set(get_all_entities()) | {"Various (Luzon)", "Metro Manila", "NCR", "Metro Manila (NCR)"}
        for _, r in self.plants_df.iterrows():
            prov = r["province"]
            self.assertIn(prov, valid_entities, f"Plant '{r['plant_name']}' has unauthorized province: {prov}")

        # Non-Luzon rejection check
        bad_record = {
            "plant_id": "TEST-CEBU-01",
            "plant_name": "Toledo Coal Plant",
            "generation_company": "Test GenCo",
            "province": "Cebu",  # Visayas
            "technology": "Coal",
            "installed_capacity_mw": 300.0,
            "dependable_capacity_mw": 280.0
        }
        is_valid, errors = validate_plant_record(bad_record)
        self.assertFalse(is_valid, "Plant in Cebu (Visayas) must be rejected.")
        self.assertTrue(any("not an authorized Luzon" in e for e in errors))

    def test_coordinate_validation(self):
        """Verifies that all plant coordinates fall strictly within Luzon bounding coordinates."""
        for _, r in self.plants_df.iterrows():
            lat = float(r["latitude"])
            lon = float(r["longitude"])
            self.assertTrue(
                validate_luzon_coordinates(lat, lon),
                f"Coordinates ({lat}, {lon}) for '{r['plant_name']}' failed Luzon bounding validation."
            )

    def test_missing_data_handling(self):
        """Verifies that missing daily generation records return None or 'Data Not Available', never zero."""
        kpis = calculate_generation_overview_kpis(df_gen=self.live_gen_df, df_plants=self.plants_df)
        self.assertIsNone(kpis["actual_generation_mwh"], "Empty live dataset must yield None for actual generation.")
        self.assertEqual(kpis["plants_with_verified_generation"], 0)
        self.assertEqual(kpis["status_headline"], "ACTUAL DAILY GENERATION DATA NOT AVAILABLE")

        # Plant summary missing generation test
        summary = summarize_plants(self.plants_df, self.live_gen_df)
        for _, r in summary.iterrows():
            self.assertEqual(r["actual_generation_mwh"], "Data Not Available")

    def test_mw_and_mwh_unit_handling(self):
        """Verifies mathematical consistency: average_generation_mw = actual_generation_mwh / 24."""
        valid_plant_ids = set(self.plants_df["plant_id"].unique())
        test_rec = {
            "record_id": "TEST-REC-01",
            "date": "2026-11-11",
            "plant_id": "PLANT-001",
            "actual_generation_mwh": 24000.0,
            "average_generation_mw": 1000.0,
            "peak_generation_mw": 1100.0,
            "dependable_capacity_mw": 1218.0
        }
        is_valid, errors = validate_generation_record(test_rec, valid_plant_ids=valid_plant_ids)
        self.assertTrue(is_valid, f"Validation failed unexpectedly: {errors}")

        # Inconsistent math: 24,000 MWh over 24h is 1,000 MW, not 500 MW
        bad_math_rec = test_rec.copy()
        bad_math_rec["average_generation_mw"] = 500.0
        is_valid_bad, errors_bad = validate_generation_record(bad_math_rec, valid_plant_ids=valid_plant_ids)
        self.assertFalse(is_valid_bad, "Inconsistent MW and MWh relationship must fail validation.")

    def test_capacity_calculations_and_deratings(self):
        """Verifies that dependable capacity is <= installed capacity for every plant."""
        for _, r in self.plants_df.iterrows():
            inst = float(r["installed_capacity_mw"])
            dep = float(r["dependable_capacity_mw"])
            self.assertGreaterEqual(inst, 0, f"Installed capacity must be non-negative: {inst}")
            self.assertGreaterEqual(dep, 0, f"Dependable capacity must be non-negative: {dep}")
            self.assertLessEqual(dep, inst * 1.05, f"Dependable ({dep} MW) exceeds installed ({inst} MW) for {r['plant_name']}")

    def test_off_grid_and_interconnected_grid_separation(self):
        """Verifies that off-grid island mini-grids (SPUG) are kept distinct from on-grid totals."""
        kpis = calculate_generation_overview_kpis(df_gen=self.live_gen_df, df_plants=self.plants_df)
        self.assertGreater(kpis["on_grid_dependable_mw"], 13000.0, "On-grid dependable capacity must exceed 13,000 MW.")
        self.assertGreater(kpis["off_grid_dependable_mw"], 400.0, "Off-grid dependable capacity must exceed 400 MW.")
        self.assertAlmostEqual(
            kpis["total_dependable_capacity_mw"],
            kpis["on_grid_dependable_mw"] + kpis["off_grid_dependable_mw"],
            places=1
        )

    def test_sample_data_quarantine_isolation(self):
        """Verifies that load_daily_generation_reports strictly excludes sample records."""
        live_data = load_daily_generation_reports(include_samples=False)
        self.assertEqual(len(live_data), 0, "Live operational generation dataset must have 0 records.")

        sample_data = load_sample_daily_generation_reports()
        self.assertGreater(len(sample_data), 0, "Sample dataset must contain demonstration records.")
        self.assertTrue(sample_data["is_sample_record"].all(), "All sample records must have is_sample_record=True.")
        self.assertTrue(sample_data["record_id"].str.startswith("SAMPLE-").all(), "All sample records must have 'SAMPLE-' ID prefix.")

    def test_generation_company_summaries(self):
        """Verifies that GenCo summaries calculate plant counts and capacity sums correctly."""
        summary = summarize_generation_by_company(self.plants_df, self.sample_gen_df)
        self.assertFalse(summary.empty)
        self.assertEqual(summary["Registered Plants"].sum(), 38)
        self.assertAlmostEqual(summary["Dependable Capacity (MW)"].sum(), self.plants_df["dependable_capacity_mw"].sum(), places=1)

    def test_csv_import_validation(self):
        """Tests the CSV ingestion pipeline: valid import, invalid plant rejection, and duplicate detection."""
        csv_valid_content = (
            "record_id,date,plant_id,plant_name,generation_company,province,technology,actual_generation_mwh,average_generation_mw,peak_generation_mw,available_capacity_mw,dependable_capacity_mw,data_source,source_url,retrieval_timestamp,verification_status,is_sample_record\n"
            "GEN-TEST-001,2026-11-15,PLANT-001,Sual Coal-Fired Thermal Power Station,San Miguel Global Power,Pangasinan,Coal,24000.0,1000.0,1100.0,1218.0,1218.0,Official Test Feed,https://example.gov.ph,2026-11-11T10:00:00,Officially verified,False\n"
        )
        empty_gen = pd.DataFrame(columns=DAILY_GENERATION_COLUMNS)
        ok, msg, updated_df, report = import_generation_csv(
            csv_valid_content,
            df_plants=self.plants_df,
            current_df_gen=empty_gen,
            overwrite_existing=False,
            persist_to_csv=False
        )
        self.assertTrue(ok, f"Import failed: {msg}")
        self.assertEqual(report["valid_rows_accepted"], 1)

        # Duplicate detection
        ok_dup, msg_dup, _, rep_dup = import_generation_csv(
            csv_valid_content,
            df_plants=self.plants_df,
            current_df_gen=updated_df,
            overwrite_existing=False,
            persist_to_csv=False
        )
        self.assertFalse(ok_dup, "Duplicate (date, plant_id) must be skipped when overwrite=False.")
        self.assertEqual(rep_dup["duplicate_rows_skipped"], 1)

    def test_availability_matrix_classifications(self):
        """Verifies that the data availability matrix assigns valid standardized classifications."""
        matrix = build_generation_availability_matrix(self.plants_df, self.live_gen_df)
        self.assertFalse(matrix.empty)
        for _, r in matrix.iterrows():
            self.assertIn(r["Classification"], DATA_AVAILABILITY_CLASSIFICATIONS)

    def test_generation_trend_chart_creation(self):
        """Verifies that time-series generation trend charts build successfully."""
        from src.generation_monitoring import generate_daily_generation_trend_chart, generate_company_generation_chart, generate_plant_generation_chart
        fig_tech = generate_daily_generation_trend_chart(self.sample_gen_df, group_by="technology")
        self.assertIsNotNone(fig_tech)
        self.assertGreater(len(fig_tech.data), 0)

        fig_comp = generate_company_generation_chart(self.sample_gen_df, "2026-11-14")
        self.assertIsNotNone(fig_comp)

        fig_plant = generate_plant_generation_chart(self.sample_gen_df, "2026-11-14")
        self.assertIsNotNone(fig_plant)

    def test_plant_map_generation(self):
        """Verifies that the power plant geospatial map builds with and without filters."""
        fig_all = generate_power_plant_map(self.plants_df)
        self.assertIsNotNone(fig_all)
        self.assertGreater(len(fig_all.data), 0)

        fig_filt = generate_power_plant_map(self.plants_df, selected_genco="San Miguel Global Power", selected_tech="Coal")
        self.assertIsNotNone(fig_filt)

    def test_theoretical_capacity_exceedance_rejected(self):
        """Verifies that actual generation exceeding theoretical physics cap is rejected."""
        valid_plant_ids = set(self.plants_df["plant_id"].unique())
        excessive_rec = {
            "record_id": "TEST-SURGE-01",
            "date": "2026-11-11",
            "plant_id": "PLANT-001",
            "actual_generation_mwh": 50000.0,  # Dependable is 1218 MW -> 24h max is ~29,232 MWh
            "dependable_capacity_mw": 1218.0
        }
        is_valid, errors = validate_generation_record(excessive_rec, valid_plant_ids=valid_plant_ids)
        self.assertFalse(is_valid)
        self.assertTrue(any("exceeds maximum theoretical" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
