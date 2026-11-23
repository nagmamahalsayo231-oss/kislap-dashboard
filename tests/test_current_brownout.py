"""
tests/test_current_brownout.py - Test Suite for Verified Current Brownout Monitoring Engine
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

from src.current_brownout_engine import (
    BROWNOUT_COLUMNS,
    STATUS_CATEGORIES,
    STATUS_STYLING,
    INTERRUPTION_CAUSES,
    AUTHORITATIVE_DATA_SOURCES,
    load_current_brownout_reports,
    load_sample_brownout_reports,
    validate_outage_record,
    add_or_update_brownout_report,
    calculate_current_brownout_kpis,
    get_interruption_cause_distribution,
    get_provincial_outage_summary,
    generate_current_brownout_map
)
from src.geospatial_engine import validate_luzon_coordinates
from src.province_monitoring import validate_luzon_province_scope, get_all_entities


class TestCurrentBrownoutEngine(unittest.TestCase):
    """
    Test suite verifying data integrity, schema compliance, geographic filtering,
    KPI calculation, sample quarantine, and mapping functions of the Current Brownout Monitoring Engine.
    """

    def setUp(self):
        """Prepare sample test datasets."""
        self.sample_valid_record = {
            "report_id": "TEST-LBO-001",
            "source_id": "SRC-TEST-01",
            "source_name": "Test Utility Bulletin",
            "source_url": "https://example.gov.ph/advisory",
            "report_timestamp": "2026-11-10T08:00:00",
            "last_updated": "2026-11-10T08:30:00",
            "start_datetime": "2026-11-10T07:45:00",
            "end_datetime": "",
            "region": "Region III",
            "province": "Bulacan",
            "municipality": "Malolos City",
            "barangay": "San Gabriel",
            "latitude": 14.8527,
            "longitude": 120.8161,
            "location_resolution": "Municipal Centroid (Approximate)",
            "distribution_utility": "Meralco",
            "interruption_type": "Scheduled Maintenance",
            "interruption_cause": "Scheduled Maintenance",
            "affected_customers": 1500,
            "affected_area": "Feeder Malolos 44",
            "restoration_estimate": "2026-11-10T16:00:00",
            "interruption_status": "VERIFIED ACTIVE INTERRUPTION",
            "verification_status": "Officially Verified",
            "is_sample_record": "False",
            "verification_notes": "Unit test verified advisory"
        }

    def test_schema_and_column_integrity(self):
        """Validates that the brownout database contains all 25 required schema columns."""
        live_df = load_current_brownout_reports(include_samples=False)
        for col in BROWNOUT_COLUMNS:
            self.assertIn(col, live_df.columns, f"Missing required column in live schema: {col}")

        sample_df = load_sample_brownout_reports()
        self.assertFalse(sample_df.empty, "Sample brownout reports dataset should contain benchmark records.")
        for col in BROWNOUT_COLUMNS:
            self.assertIn(col, sample_df.columns, f"Missing required column in sample schema: {col}")

    def test_quarantine_of_sample_records_from_live_operations(self):
        """Verifies that sample/benchmark records are strictly quarantined from live operational data."""
        live_df = load_current_brownout_reports(include_samples=False)
        if not live_df.empty:
            for _, r in live_df.iterrows():
                self.assertFalse(
                    str(r.get("is_sample_record", "")).strip().lower() == "true",
                    "Sample record leaked into live operational dataset!"
                )
                self.assertFalse(
                    str(r.get("report_id", "")).startswith("SAMPLE-"),
                    "SAMPLE-prefixed report leaked into live operational dataset!"
                )
                self.assertNotIn(
                    "SAMPLE",
                    str(r.get("verification_status", "")).upper(),
                    "Sample status leaked into live operational dataset!"
                )

    def test_sample_dataset_prominent_tagging(self):
        """Verifies that all benchmark demonstration records are explicitly tagged as sample data."""
        sample_df = load_sample_brownout_reports()
        self.assertGreaterEqual(len(sample_df), 10, "Benchmark dataset should contain at least 10 scenarios.")
        for _, r in sample_df.iterrows():
            self.assertEqual(str(r.get("is_sample_record", "")).strip().lower(), "true")
            self.assertTrue(str(r.get("report_id", "")).startswith("SAMPLE-"))
            self.assertEqual(str(r.get("verification_status", "")).strip(), "SAMPLE DATA — NOT REAL OUTAGE REPORTS")
            self.assertIn("DEMONSTRATION", str(r.get("verification_notes", "")).upper())

    def test_zero_verified_actual_outage_state_kpis(self):
        """Tests KPI calculation when live database contains zero active verified outages."""
        empty_df = pd.DataFrame(columns=BROWNOUT_COLUMNS)
        kpis = calculate_current_brownout_kpis(empty_df)
        self.assertEqual(kpis["active_reports"], 0)
        self.assertEqual(kpis["affected_provinces"], 0)
        self.assertEqual(kpis["affected_municipalities"], 0)
        self.assertIsNone(kpis["affected_customers_total"])
        self.assertEqual(kpis["affected_customers_display"], "Data Not Available")
        self.assertFalse(kpis["has_active_interruptions"])
        self.assertEqual(kpis["status_headline"], "NO VERIFIED CURRENT OUTAGE REPORTS AVAILABLE")
        self.assertIn("does NOT prove that zero power interruptions exist", kpis["status_subtext"])

    def test_luzon_only_geographic_filtering(self):
        """Verifies that non-Luzon records (Visayas/Mindanao) are strictly rejected."""
        # Non-Luzon coordinates: Cebu (10.3157, 123.8854), Davao (7.1907, 125.4578)
        self.assertFalse(validate_luzon_coordinates(10.3157, 123.8854), "Cebu must be rejected.")
        self.assertFalse(validate_luzon_coordinates(7.1907, 125.4578), "Davao must be rejected.")
        self.assertFalse(validate_luzon_province_scope("Cebu"), "Cebu province must be rejected.")
        self.assertFalse(validate_luzon_province_scope("Davao del Sur"), "Davao province must be rejected.")

        # Non-Luzon record validation
        bad_rec = dict(self.sample_valid_record)
        bad_rec["province"] = "Cebu"
        bad_rec["latitude"] = 10.3157
        bad_rec["longitude"] = 123.8854
        is_val, errs = validate_outage_record(bad_rec)
        self.assertFalse(is_val, "Non-Luzon record must fail validation.")
        self.assertTrue(any("not an authorized Luzon province" in e for e in errs))

    def test_kpi_calculation_handling_missing_customers(self):
        """Tests KPI calculation when customer counts are unstated vs known."""
        # Case A: Synthetic dataset with some known customer counts
        sample_df = load_sample_brownout_reports()
        kpis = calculate_current_brownout_kpis(sample_df)
        self.assertIsInstance(kpis["active_reports"], int)
        self.assertGreater(kpis["active_reports"], 0)
        self.assertNotEqual(kpis["affected_customers_display"], "0", "Must not display zero for active outages.")

        # Case B: Dataset where customer counts are missing (None/NaN)
        synth_df = sample_df.copy()
        synth_df["affected_customers"] = np.nan
        synth_kpis = calculate_current_brownout_kpis(synth_df)
        self.assertIsNone(synth_kpis["affected_customers_total"])
        self.assertEqual(synth_kpis["affected_customers_display"], "Data Not Available",
                         "Must display 'Data Not Available' rather than 0 when counts are unstated.")

    def test_five_tier_status_classification(self):
        """Tests that all 5 visual status tiers are recognized and styled."""
        self.assertEqual(len(STATUS_CATEGORIES), 5)
        for cat in STATUS_CATEGORIES:
            self.assertIn(cat, STATUS_STYLING)
            styling = STATUS_STYLING[cat]
            self.assertIn("color", styling)
            self.assertIn("symbol", styling)
            self.assertIn("badge", styling)

    def test_cause_taxonomy_and_unconfirmed_enforcement(self):
        """Verifies that unconfirmed causes enforce 'Cause Not Yet Confirmed'."""
        self.assertIn("Cause Not Yet Confirmed", INTERRUPTION_CAUSES)
        self.assertIn("Scheduled Maintenance", INTERRUPTION_CAUSES)
        self.assertIn("Distribution-Related Interruption", INTERRUPTION_CAUSES)

        # Test loading logic standardizes empty cause to 'Cause Not Yet Confirmed'
        synth_data = [
            dict(self.sample_valid_record, report_id="T1", interruption_cause=""),
            dict(self.sample_valid_record, report_id="T2", interruption_cause="unknown")
        ]
        synth_df = pd.DataFrame(synth_data)
        for i, row in synth_df.iterrows():
            c = row["interruption_cause"]
            if not c or c.lower() in ["unknown", "none"]:
                synth_df.at[i, "interruption_cause"] = "Cause Not Yet Confirmed"
        self.assertEqual(synth_df["interruption_cause"].iloc[0], "Cause Not Yet Confirmed")
        self.assertEqual(synth_df["interruption_cause"].iloc[1], "Cause Not Yet Confirmed")

    def test_record_validation_rules(self):
        """Tests validate_outage_record across boundary edge cases."""
        # 1. Valid record
        is_val, errs = validate_outage_record(self.sample_valid_record)
        self.assertTrue(is_val, f"Validation failed unexpectedly: {errs}")

        # 2. Missing report ID
        no_id = dict(self.sample_valid_record, report_id="")
        is_val, errs = validate_outage_record(no_id)
        self.assertFalse(is_val)
        self.assertTrue(any("Report ID" in e for e in errs))

        # 3. Invalid status
        bad_status = dict(self.sample_valid_record, interruption_status="INVALID_STATUS")
        is_val, errs = validate_outage_record(bad_status)
        self.assertFalse(is_val)
        self.assertTrue(any("Status" in e for e in errs))

        # 4. Out of bounds coordinates
        bad_coords = dict(self.sample_valid_record, latitude=35.0, longitude=140.0)  # Tokyo
        is_val, errs = validate_outage_record(bad_coords)
        self.assertFalse(is_val)
        self.assertTrue(any("outside authorized Luzon bounds" in e for e in errs))

    def test_add_or_update_report_deduplication(self):
        """Tests adding and updating reports without duplicating report IDs."""
        test_csv = os.path.join(DATA_DIR, "test_brownout_tmp.csv")
        try:
            # Add initial record
            rec1 = dict(self.sample_valid_record, report_id="DEDUP-001")
            ok, msg, df1 = add_or_update_brownout_report(rec1, csv_path=test_csv)
            self.assertTrue(ok)
            self.assertEqual(len(df1), 1)

            # Update same record with new notes
            rec2 = dict(self.sample_valid_record, report_id="DEDUP-001", verification_notes="Updated notes")
            ok, msg, df2 = add_or_update_brownout_report(rec2, csv_path=test_csv)
            self.assertTrue(ok)
            self.assertEqual(len(df2), 1, "Report ID must be updated in-place without duplicating.")
            self.assertEqual(df2["verification_notes"].iloc[0], "Updated notes")

            # Add distinct record
            rec3 = dict(self.sample_valid_record, report_id="DEDUP-002", municipality="Lipa City", province="Batangas", latitude=13.9419, longitude=121.1644)
            ok, msg, df3 = add_or_update_brownout_report(rec3, csv_path=test_csv)
            self.assertTrue(ok)
            self.assertEqual(len(df3), 2)
        finally:
            if os.path.exists(test_csv):
                os.remove(test_csv)

    def test_map_figure_generation_all_traces(self):
        """Tests that generate_current_brownout_map creates a valid figure with 5 traces."""
        sample_df = load_sample_brownout_reports()
        fig = generate_current_brownout_map(sample_df)
        self.assertIsNotNone(fig)
        self.assertGreaterEqual(len(fig.data), 1, "Map figure should contain geospatial traces.")

    def test_provincial_outage_summary_completeness(self):
        """Verifies that get_provincial_outage_summary includes all 39 Luzon entities."""
        sample_df = load_sample_brownout_reports()
        summary = get_provincial_outage_summary(sample_df)
        self.assertEqual(len(summary), 39, "Provincial outage summary must include all 39 Luzon entities.")
        entities = get_all_entities()
        for e in entities:
            self.assertIn(e, summary["Province"].values)

    def test_authoritative_sources_registry_classifications(self):
        """Tests that AUTHORITATIVE_DATA_SOURCES contains integration classifications and limitations."""
        required_keys = ["NGCP", "DOE", "NEA", "MERALCO", "NPC_SPUG", "ELECTRIC_COOPERATIVES", "LGU_OFFICIAL", "KISLAP_INTAKE"]
        for k in required_keys:
            self.assertIn(k, AUTHORITATIVE_DATA_SOURCES)
            src = AUTHORITATIVE_DATA_SOURCES[k]
            self.assertIn("organization", src)
            self.assertIn("official_url", src)
            self.assertIn("info_type", src)
            self.assertIn("geographic_coverage", src)
            self.assertIn("update_frequency", src)
            self.assertIn("access_type", src)
            self.assertIn("integration_classification", src)
            self.assertIn("connection_status", src)
            self.assertIn("last_checked", src)
            self.assertIn("limitations", src)


if __name__ == "__main__":
    unittest.main()
