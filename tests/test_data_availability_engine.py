"""
tests/test_data_availability_engine.py
KISLAP: Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts

Unit tests for src/data_availability_engine.py
Covers:
- Standard 7-tier classification (AVAILABLE, PARTIALLY AVAILABLE, STALE DATA, DATA NOT AVAILABLE, INSUFFICIENT DATA, INVALID DATA, UNVERIFIED DATA)
- Centralized dataset catalog integrity (all 17 datasets across 16 pages)
- Dataset evaluation engine (schema, record count, freshness, statistical sufficiency)
- Module-level aggregate data readiness
- CSV ingestion validation gateway (schema matching, duplicate detection, date parsing)
- Strict Luzon geographic scope validation (rejection of Visayas/Mindanao)
- Safe atomic file saving with automatic backup creation
- Zero data fabrication and provenance preservation
"""

import os
import sys
import shutil
import tempfile
import unittest
import pandas as pd

# Add project root and src to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from src.data_availability_engine import (
    DATASET_CATALOG,
    DEFAULT_FRESHNESS_DAYS,
    STATUS_AVAILABLE,
    STATUS_PARTIALLY_AVAILABLE,
    STATUS_STALE_DATA,
    STATUS_DATA_NOT_AVAILABLE,
    STATUS_INSUFFICIENT_DATA,
    STATUS_INVALID_DATA,
    STATUS_UNVERIFIED_DATA,
    VALID_STATUSES,
    evaluate_dataset,
    audit_all_datasets,
    get_dataset_inventory_df,
    get_module_data_status,
    validate_csv_intake,
    safe_save_csv_intake,
)


class TestDataAvailabilityEngine(unittest.TestCase):
    """Test suite for KISLAP Data Availability Engine."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_catalog_coverage_and_structure(self):
        """Verify that DATASET_CATALOG contains all expected datasets with required metadata."""
        self.assertGreaterEqual(len(DATASET_CATALOG), 13)
        expected_keys = [
            "hourly_demand_long",
            "hourly_demand_wide",
            "generation_capacity",
            "regional_energy_delivery_monthly",
            "regional_energy_delivery_annual",
            "system_peak_monthly",
            "system_peak_annual",
            "system_loss_monthly",
            "weekly_supply_outlook",
            "genco_portfolio",
            "power_plant_registry",
            "weather_monthly_normals",
            "power_interruptions",
            "current_brownout_reports",
            "daily_power_generation",
            "weather_observations",
            "weather_forecasts"
        ]
        for key in expected_keys:
            self.assertIn(key, DATASET_CATALOG, f"Dataset key '{key}' must be registered in catalog.")
            spec = DATASET_CATALOG[key]
            self.assertIn("filename", spec)
            self.assertIn("name", spec)
            self.assertIn("required_columns", spec)
            self.assertIn("geographic_scope", spec)
            self.assertIn("source", spec)
            self.assertIn("dashboard_modules", spec)
            self.assertIn("explanation_missing", spec)
            self.assertIn("recommended_action", spec)

    def test_evaluation_available_datasets(self):
        """Verify that production datasets with verified records are evaluated correctly."""
        # Test power plant registry (known fully populated in cleaned_datasets)
        result = evaluate_dataset("power_plant_registry")
        self.assertIn(result["status"], [STATUS_AVAILABLE, STATUS_STALE_DATA])
        self.assertGreaterEqual(result["record_count"], 30)
        self.assertTrue(result["is_usable"])
        self.assertIn("Luzon", result["geographic_coverage"])

    def test_evaluation_empty_template_dataset(self):
        """Verify that empty template datasets evaluate to DATA NOT AVAILABLE with explanatory text."""
        result = evaluate_dataset("power_interruptions")
        # In current cleaned_datasets, luzon_power_interruptions.csv has 0 data rows (header only)
        self.assertEqual(result["status"], STATUS_DATA_NOT_AVAILABLE)
        self.assertEqual(result["record_count"], 0)
        self.assertFalse(result["is_usable"])
        self.assertIn("insufficient", result["explanation"].lower())
        self.assertIn("recommended_action", result)

    def test_evaluation_missing_physical_file(self):
        """Verify evaluation when a file physically does not exist."""
        # Using empty temp_dir where no files exist
        result = evaluate_dataset("hourly_demand_long", data_dir=self.temp_dir)
        self.assertEqual(result["status"], STATUS_DATA_NOT_AVAILABLE)
        self.assertEqual(result["record_count"], 0)
        self.assertFalse(result["is_usable"])
        self.assertIn("missing", result["explanation"].lower())

    def test_evaluation_schema_failure(self):
        """Verify evaluation when required columns are missing from the file."""
        # Create a malformed CSV missing required columns
        spec = DATASET_CATALOG["hourly_demand_long"]
        dummy_path = os.path.join(self.temp_dir, spec["filename"])
        pd.DataFrame({"Wrong_Col": [1, 2, 3]}).to_csv(dummy_path, index=False)

        result = evaluate_dataset("hourly_demand_long", data_dir=self.temp_dir)
        self.assertEqual(result["status"], STATUS_INVALID_DATA)
        self.assertFalse(result["is_usable"])
        self.assertIn("missing required columns", result["explanation"].lower())

    def test_evaluation_insufficient_records_threshold(self):
        """Verify that datasets with records below min_records threshold return INSUFFICIENT DATA."""
        spec = DATASET_CATALOG["hourly_demand_long"]
        # min_records is 1000 for hourly_demand_long, write only 5 rows
        dummy_path = os.path.join(self.temp_dir, spec["filename"])
        valid_cols = spec["required_columns"]
        dummy_df = pd.DataFrame({c: [f"val_{i}" for i in range(5)] for c in valid_cols})
        dummy_df["Demand_MW"] = [1000.0] * 5
        dummy_df["Date"] = ["2025-01-01"] * 5
        dummy_df.to_csv(dummy_path, index=False)

        result = evaluate_dataset("hourly_demand_long", data_dir=self.temp_dir)
        self.assertEqual(result["status"], STATUS_INSUFFICIENT_DATA)
        self.assertEqual(result["record_count"], 5)
        self.assertFalse(result["is_usable"])
        self.assertIn("insufficient", result["explanation"].lower())

    def test_audit_all_and_inventory_df(self):
        """Verify comprehensive audit runner and tabular dataframe generator."""
        results = audit_all_datasets()
        self.assertEqual(len(results), len(DATASET_CATALOG))
        for k, res in results.items():
            self.assertIn(res["status"], VALID_STATUSES)
            self.assertIn("explanation", res)

        df = get_dataset_inventory_df()
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), len(DATASET_CATALOG))
        self.assertIn("Dataset Key", df.columns)
        self.assertIn("Status", df.columns)
        self.assertIn("Record Count", df.columns)
        self.assertIn("Is Usable", df.columns)

    def test_module_data_status(self):
        """Verify page-level aggregated data readiness calculation."""
        res_overview = get_module_data_status("📊 Executive Overview")
        self.assertIn("overall_status", res_overview)
        self.assertIn(res_overview["overall_status"], VALID_STATUSES)

        res_interruptions = get_module_data_status("⚡ Power Interruption Analytics & Risk Prediction")
        self.assertIn(res_interruptions["overall_status"], [STATUS_DATA_NOT_AVAILABLE, STATUS_INSUFFICIENT_DATA, STATUS_PARTIALLY_AVAILABLE])

    def test_validate_csv_intake_success(self):
        """Verify successful intake of valid CSV records."""
        valid_csv = """report_id,distribution_utility,province,municipality,affected_customers,interruption_status,start_datetime
LBO-001,Meralco,Bulacan,Malolos City,1200,ACTIVE,2026-11-15T10:00:00
LBO-002,BATELEC II,Batangas,Lipa City,450,INVESTIGATING,2026-11-15T11:30:00
"""
        report = validate_csv_intake(
            valid_csv,
            "current_brownout_reports",
            source_metadata={"source_agency": "Meralco Dispatch Desk"}
        )
        self.assertTrue(report["success"])
        self.assertEqual(report["total_rows_submitted"], 2)
        self.assertEqual(report["valid_rows_accepted"], 2)
        self.assertEqual(report["duplicate_rows_detected"], 0)
        self.assertEqual(len(report["errors"]), 0)

    def test_validate_csv_intake_duplicate_detection(self):
        """Verify duplicate rows are detected and flagged."""
        dup_csv = """report_id,distribution_utility,province,municipality,affected_customers,interruption_status,start_datetime
LBO-001,Meralco,Bulacan,Malolos City,1200,ACTIVE,2026-11-15T10:00:00
LBO-001,Meralco,Bulacan,Malolos City,1200,ACTIVE,2026-11-15T10:00:00
"""
        report = validate_csv_intake(dup_csv, "current_brownout_reports")
        self.assertTrue(report["success"]) # Still valid, but with duplicate warning
        self.assertEqual(report["duplicate_rows_detected"], 1)
        self.assertEqual(report["valid_rows_accepted"], 1)
        self.assertGreaterEqual(len(report["warnings"]), 1)

    def test_validate_csv_intake_luzon_scope_enforcement(self):
        """Verify strict rejection of records outside Luzon (e.g. Visayas, Mindanao)."""
        invalid_csv = """Date,Hour,Demand_MW,Year,Month,Grid
2026-11-15,14,3500,2026,11,Luzon
2026-11-15,14,1200,2026,11,Visayas
2026-11-15,14,900,2026,11,Mindanao
"""
        report = validate_csv_intake(invalid_csv, "hourly_demand_long")
        self.assertFalse(report["success"])
        self.assertIn("Strict Luzon scope violation", report["errors"][0])
        self.assertIn("Visayas", report["errors"][0])

    def test_validate_csv_intake_missing_columns(self):
        """Verify rejection when required columns are absent."""
        missing_csv = """report_id,distribution_utility,start_datetime
LBO-001,Meralco,2026-11-15T10:00:00
"""
        report = validate_csv_intake(missing_csv, "current_brownout_reports")
        self.assertFalse(report["success"])
        self.assertIn("Missing required column", report["errors"][0])

    def test_safe_save_csv_intake_with_backup(self):
        """Verify safe atomic save and automated backup creation."""
        target_key = "current_brownout_reports"
        spec = DATASET_CATALOG[target_key]
        filename = spec["filename"]
        target_file = os.path.join(self.temp_dir, filename)

        # Create original file
        pd.DataFrame({"test": [1, 2]}).to_csv(target_file, index=False)

        new_data = pd.DataFrame({
            "report_id": ["LBO-TEST-1"],
            "distribution_utility": ["Meralco"],
            "province": ["Rizal"],
            "municipality": ["Antipolo"],
            "affected_customers": [500],
            "interruption_status": ["ACTIVE"],
            "start_datetime": ["2026-11-16T08:00:00"]
        })

        save_res = safe_save_csv_intake(
            new_data,
            target_key,
            backup=True,
            data_dir=self.temp_dir
        )

        self.assertTrue(save_res["success"])
        self.assertEqual(save_res["rows_written"], 1)
        self.assertTrue(os.path.exists(target_file))

        # Check backup was created
        self.assertIsNotNone(save_res["backup_created"])
        self.assertTrue(os.path.exists(save_res["backup_created"]))

        # Verify saved contents
        loaded_df = pd.read_csv(target_file)
        self.assertEqual(len(loaded_df), 1)
        self.assertEqual(loaded_df.iloc[0]["report_id"], "LBO-TEST-1")


if __name__ == "__main__":
    unittest.main()
