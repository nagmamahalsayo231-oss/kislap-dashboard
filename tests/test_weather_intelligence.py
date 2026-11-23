"""
tests/test_weather_intelligence.py - Test Suite for Weather & Heat Intelligence Engine
KISLAP: Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts

Geographic Scope: LUZON ONLY (NCR, CAR, Region I to V, and MIMAROPA Off-Grid)
Strictly Excludes: Visayas Grid and Mindanao Grid
"""

import os
import sys
import unittest
import numpy as np
import pandas as pd
import plotly.graph_objects as go

# Setup paths
TEST_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(TEST_DIR)
SRC_DIR = os.path.join(ROOT_DIR, "src")
DATA_DIR = os.path.join(ROOT_DIR, "cleaned_datasets")

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from src.weather_intelligence import (
    WEATHER_OBSERVATION_COLUMNS,
    WEATHER_FORECAST_COLUMNS,
    PAGASA_HEAT_INDEX_TIERS,
    VERIFIED_PAGASA_STATIONS,
    calculate_heat_index,
    classify_heat_index,
    calculate_cooling_degree_days,
    load_weather_observations,
    load_sample_weather_observations,
    load_weather_forecasts,
    load_sample_weather_forecasts,
    load_pagasa_climate_normals,
    validate_weather_observation_record,
    validate_weather_forecast_record,
    calculate_weather_situation_kpis,
    generate_weather_monitoring_map,
    align_weather_and_demand,
    calculate_weather_demand_correlations,
    evaluate_weather_electricity_risks,
    summarize_weather_by_station,
    import_weather_csv
)
from src.geospatial_engine import validate_luzon_coordinates
from src.province_monitoring import get_all_entities


class TestWeatherIntelligence(unittest.TestCase):
    """
    Unit test suite verifying schema integrity, geographic bounding, meteorological math,
    sample data quarantine, correlation algorithms, and CSV intake for Step 16 Weather Intelligence.
    """

    def setUp(self):
        """Load datasets for testing."""
        self.live_obs_df = load_weather_observations(include_samples=False)
        self.sample_obs_df = load_sample_weather_observations()
        self.live_fcst_df = load_weather_forecasts(include_samples=False)
        self.sample_fcst_df = load_sample_weather_forecasts()
        self.normals_df = load_pagasa_climate_normals()

    def test_observation_schema_and_columns(self):
        """Verifies observation schema has all required columns and live observations are empty by default."""
        self.assertEqual(len(WEATHER_OBSERVATION_COLUMNS), 20)
        for col in WEATHER_OBSERVATION_COLUMNS:
            self.assertIn(col, self.live_obs_df.columns, f"Missing column: {col}")
        # Live observations must be empty (0 rows) to honor zero-data-fabrication
        self.assertEqual(len(self.live_obs_df), 0, "Live observation dataset must have 0 rows until connected to live feed")

    def test_forecast_schema_and_columns(self):
        """Verifies forecast schema has all required columns and live forecasts are empty by default."""
        self.assertEqual(len(WEATHER_FORECAST_COLUMNS), 19)
        for col in WEATHER_FORECAST_COLUMNS:
            self.assertIn(col, self.live_fcst_df.columns, f"Missing column: {col}")
        # Live forecasts must be empty (0 rows)
        self.assertEqual(len(self.live_fcst_df), 0, "Live forecast dataset must have 0 rows until connected to live feed")

    def test_sample_observations_quarantine(self):
        """Verifies sample observations are strictly flagged as sample records with correct IDs."""
        self.assertEqual(len(self.sample_obs_df), 42, "Should contain exactly 42 benchmark observation records")
        self.assertTrue(
            (self.sample_obs_df["is_sample_record"] == True).all(),
            "All sample observation records must have is_sample_record == True"
        )
        self.assertTrue(
            self.sample_obs_df["observation_id"].str.startswith("SAMPLE-OBS-").all(),
            "All sample observation IDs must begin with 'SAMPLE-OBS-'"
        )

    def test_sample_forecasts_quarantine(self):
        """Verifies sample forecasts are strictly flagged as sample records with correct IDs."""
        self.assertEqual(len(self.sample_fcst_df), 18, "Should contain exactly 18 benchmark forecast records")
        self.assertTrue(
            (self.sample_fcst_df["is_sample_record"] == True).all(),
            "All sample forecast records must have is_sample_record == True"
        )
        self.assertTrue(
            self.sample_fcst_df["forecast_id"].str.startswith("SAMPLE-FCST-").all(),
            "All sample forecast IDs must begin with 'SAMPLE-FCST-'"
        )

    def test_pagasa_climatological_normals_integrity(self):
        """Verifies PAGASA 1991-2020 normals dataset contains 72 records (6 stations x 12 months)."""
        self.assertEqual(len(self.normals_df), 72, "Normals should have 72 rows (6 stations x 12 months)")
        required_cols = ["Station", "Province", "Region", "Month", "Month_Name", "Mean_Temp_C", "Rainfall_mm"]
        for col in required_cols:
            self.assertIn(col, self.normals_df.columns, f"Normals missing column: {col}")
            self.assertFalse(self.normals_df[col].isna().any(), f"Column {col} has null values in normals")
        # Months must span 1 to 12
        self.assertEqual(sorted(self.normals_df["Month"].unique().tolist()), list(range(1, 13)))

    def test_rothfusz_heat_index_calculation(self):
        """Verifies Rothfusz apparent temperature equations against standard meteorological benchmarks."""
        # Test 1: Tropical hot condition: 32°C and 75% RH -> Expect ~42.3°C (Danger tier)
        hi1 = calculate_heat_index(32.0, 75.0)
        self.assertAlmostEqual(hi1, 42.3, delta=1.5, msg="32C at 75% RH should yield heat index ~42C")

        # Test 2: Extreme hot condition: 38°C and 60% RH -> Expect > 51°C (Extreme Danger tier)
        hi2 = calculate_heat_index(38.0, 60.0)
        self.assertGreater(hi2, 51.0, "38C at 60% RH should enter Extreme Danger (>51.0C)")

        # Test 3: Mild condition (< 80F / 26.67C): 24°C and 50% RH -> Steadman formula
        hi3 = calculate_heat_index(24.0, 50.0)
        self.assertAlmostEqual(hi3, 24.0, delta=1.5, msg="24C at 50% RH should yield heat index ~24C")

        # Test 4: Missing or invalid inputs yield NaN
        self.assertTrue(np.isnan(calculate_heat_index(np.nan, 70.0)))
        self.assertTrue(np.isnan(calculate_heat_index(30.0, None)))

    def test_heat_index_classification_tiers(self):
        """Verifies PAGASA heat index risk tier categorization and dictionary lookup."""
        self.assertEqual(classify_heat_index(25.0), "Normal")
        self.assertEqual(classify_heat_index(30.0), "Caution")
        self.assertEqual(classify_heat_index(37.5), "Extreme Caution")
        self.assertEqual(classify_heat_index(44.0), "Danger")
        self.assertEqual(classify_heat_index(54.0), "Extreme Danger")
        self.assertEqual(classify_heat_index(np.nan), "Unknown")

        # Check that tiers match the dictionary metadata
        for tier_name in ["Normal", "Caution", "Extreme Caution", "Danger", "Extreme Danger"]:
            self.assertIn(tier_name, PAGASA_HEAT_INDEX_TIERS)
            self.assertIn("color", PAGASA_HEAT_INDEX_TIERS[tier_name])
            self.assertIn("desc", PAGASA_HEAT_INDEX_TIERS[tier_name])

    def test_cooling_degree_days_tropical_base(self):
        """Verifies tropical Cooling Degree Days (CDD) with base 24.0°C."""
        # Mean temp 29.5°C -> CDD = 5.5
        cdd1 = calculate_cooling_degree_days(29.5, base_c=24.0)
        self.assertAlmostEqual(cdd1, 5.5, places=2)

        # Mean temp 22.0°C (below base) -> CDD = 0.0 (no cooling needed)
        cdd2 = calculate_cooling_degree_days(22.0, base_c=24.0)
        self.assertEqual(cdd2, 0.0)

        # Missing input -> NaN
        cdd3 = calculate_cooling_degree_days(np.nan)
        self.assertTrue(np.isnan(cdd3))

    def test_validate_weather_observation_record(self):
        """Verifies validation logic for observation records including coordinates and bounds."""
        valid_rec = {
            "observation_id": "OBS-TEST-001",
            "observation_datetime": "2026-05-10T14:00:00",
            "station_id": "PAGASA-QC-01",
            "station_name": "PAGASA Science Garden",
            "province": "Metro Manila (NCR)",
            "municipality": "Quezon City",
            "latitude": 14.6467,
            "longitude": 121.0433,
            "temperature_c": 33.5,
            "relative_humidity_percent": 65.0,
            "rainfall_mm": 0.0,
            "wind_speed_kph": 12.0,
            "wind_direction": "ENE",
            "heat_index_c": 41.2,
            "weather_condition": "Partly Cloudy",
            "source_name": "PAGASA",
            "source_url": "https://www.pagasa.dost.gov.ph",
            "retrieval_timestamp": "2026-05-10 14:15:00",
            "verification_status": "Officially Verified",
            "is_sample_record": False
        }
        is_val, errs = validate_weather_observation_record(valid_rec)
        self.assertTrue(is_val, f"Valid record failed: {errs}")
        self.assertEqual(len(errs), 0)

        # Invalid: latitude outside Luzon (e.g., Cebu in Visayas, lat 10.3)
        invalid_rec = dict(valid_rec)
        invalid_rec["latitude"] = 10.3157
        invalid_rec["province"] = "Cebu"
        is_val, errs = validate_weather_observation_record(invalid_rec)
        self.assertFalse(is_val, "Visayas coordinate/province must be rejected")
        self.assertTrue(any("outside valid Luzon bounds" in e or "not in Luzon" in e or "not an authorized Luzon" in e for e in errs))

    def test_validate_weather_forecast_record(self):
        """Verifies validation logic for forecast records."""
        valid_fcst = {
            "forecast_id": "FCST-TEST-001",
            "forecast_issue_datetime": "2026-05-10 06:00:00",
            "forecast_datetime": "2026-05-11 14:00:00",
            "station_id": "PAGASA-AMB-01",
            "station_name": "PAGASA Ambulong",
            "province": "Batangas",
            "municipality": "Tanauan City",
            "latitude": 14.0833,
            "longitude": 121.0500,
            "forecast_temperature_c": 34.0,
            "forecast_heat_index_c": 43.5,
            "forecast_rainfall_mm": 5.0,
            "forecast_wind_speed_kph": 15.0,
            "forecast_condition": "Isolated Rain Showers",
            "source_name": "PAGASA",
            "source_url": "https://www.pagasa.dost.gov.ph",
            "retrieval_timestamp": "2026-05-10 06:30:00",
            "verification_status": "Officially Verified",
            "is_sample_record": False
        }
        is_val, errs = validate_weather_forecast_record(valid_fcst)
        self.assertTrue(is_val, f"Valid forecast failed: {errs}")

    def test_overview_kpis_empty_live_handling(self):
        """Verifies that empty live dataset cleanly outputs has_current_data=False and zero-data notice."""
        kpis = calculate_weather_situation_kpis(self.live_obs_df)
        self.assertFalse(kpis["has_current_data"])
        self.assertEqual(kpis["status_headline"], "CURRENT WEATHER DATA NOT AVAILABLE")
        self.assertEqual(kpis["monitored_locations"], 0)
        self.assertIsNone(kpis["highest_temperature_c"])

    def test_overview_kpis_with_sample_observations(self):
        """Verifies KPI computation when observations are provided."""
        kpis = calculate_weather_situation_kpis(self.sample_obs_df)
        self.assertTrue(kpis["has_current_data"])
        self.assertEqual(kpis["monitored_locations"], 6)
        self.assertGreater(kpis["highest_temperature_c"], 30.0)
        self.assertGreater(kpis["highest_heat_index_c"], 35.0)

    def test_weather_demand_alignment_and_correlation(self):
        """Verifies alignment of weather observations with electricity demand and correlation calculation."""
        # Create a synthetic 100-hour demand series
        hours = list(range(24)) * 5
        months = [5] * len(hours)
        base_demand = [8000 + h * 120 + np.random.normal(0, 50) for h in hours]
        dummy_demand_df = pd.DataFrame({
            "Demand_MW": base_demand,
            "Hour": hours,
            "Month": months
        })

        aligned_df = align_weather_and_demand(dummy_demand_df, self.normals_df, station_name="Science Garden")
        self.assertFalse(aligned_df.empty, "Aligned dataframe should not be empty")
        self.assertIn("Synthesized_Temp_C", aligned_df.columns)
        self.assertIn("Cooling_Degree_Days", aligned_df.columns)
        self.assertIn("Synthesized_Heat_Index_C", aligned_df.columns)

        corr = calculate_weather_demand_correlations(aligned_df)
        self.assertIn("pearson_temp_r", corr)
        self.assertIn("spearman_temp_rho", corr)
        self.assertIn("sensitivity_mw_per_deg_c", corr)
        self.assertIn("sample_size", corr)
        self.assertGreater(corr["sample_size"], 50)
        # Pearson r should be positive between synthesized temperature and demand
        self.assertGreater(corr["pearson_temp_r"], 0.2)

    def test_weather_electricity_risk_evaluation(self):
        """Verifies identification of heat index pressure, heavy rainfall, and thermal derating risks."""
        risks = evaluate_weather_electricity_risks(self.sample_obs_df, self.sample_fcst_df)
        expected_indicators = [
            "High-Temperature Demand Pressure",
            "Heavy-Rainfall Exposure",
            "Strong-Wind Exposure",
            "Infrastructure Thermal Derating Risk"
        ]
        for ind in expected_indicators:
            self.assertIn(ind, risks)
            self.assertIn("level", risks[ind])
            self.assertIn("color", risks[ind])
            self.assertIn("basis", risks[ind])
            self.assertIn(risks[ind]["level"], ["Normal", "Elevated", "High", "Data Insufficient"])

    def test_weather_csv_import_validation_and_quarantine(self):
        """Verifies CSV intake pipeline enforces schema and detects invalid records without mutating disk."""
        # Create a small valid test dataframe
        valid_df = pd.DataFrame([{
            "observation_id": "TEST-IMP-001",
            "observation_datetime": "2026-05-15T12:00:00",
            "station_id": "PAGASA-QC-01",
            "station_name": "PAGASA Science Garden",
            "province": "Metro Manila (NCR)",
            "municipality": "Quezon City",
            "latitude": 14.6467,
            "longitude": 121.0433,
            "temperature_c": 34.2,
            "relative_humidity_percent": 68.0,
            "rainfall_mm": 0.0,
            "wind_speed_kph": 10.0,
            "wind_direction": "E",
            "heat_index_c": 44.5,
            "weather_condition": "Partly Cloudy",
            "source_name": "PAGASA Station Bulletin",
            "source_url": "https://www.pagasa.dost.gov.ph",
            "retrieval_timestamp": "2026-05-15 12:15:00",
            "verification_status": "Officially Verified",
            "is_sample_record": False
        }])

        ok, msg, updated_df, rep = import_weather_csv(
            valid_df,
            current_df=self.live_obs_df,
            kind="observation",
            persist_to_csv=False
        )
        self.assertTrue(ok)
        self.assertEqual(rep["valid_rows_accepted"], 1)
        self.assertEqual(rep["rejected_rows"], 0)

        # Test header validation failure (missing required columns)
        bad_header_df = pd.DataFrame([{
            "observation_id": "TEST-IMP-BAD",
            "province": "Iloilo"
        }])
        ok_h, msg_h, _, rep_h = import_weather_csv(
            bad_header_df,
            current_df=self.live_obs_df,
            kind="observation",
            persist_to_csv=False
        )
        self.assertFalse(ok_h)
        self.assertIn("missing required mandatory column", msg_h)

        # Test row-level validation failure (valid columns but Visayas province outside Luzon)
        bad_row_df = valid_df.copy()
        bad_row_df["observation_id"] = "TEST-IMP-002"
        bad_row_df["province"] = "Iloilo"
        bad_row_df["latitude"] = 10.7
        bad_row_df["longitude"] = 122.5
        ok_r, msg_r, _, rep_r = import_weather_csv(
            bad_row_df,
            current_df=self.live_obs_df,
            kind="observation",
            persist_to_csv=False
        )
        self.assertEqual(rep_r["rejected_rows"], 1)
        self.assertGreater(len(rep_r["error_details"]), 0)

    def test_weather_monitoring_map_generation(self):
        """Verifies Plotly dark-navy geospatial map generation for both active data and empty fallback."""
        # 1. Map with observations
        fig1 = generate_weather_monitoring_map(self.sample_obs_df, self.sample_fcst_df, self.normals_df, variable="temperature")
        self.assertIsInstance(fig1, go.Figure)
        self.assertIn("layout", fig1.to_dict())

        # 2. Fallback map with empty live observations (maps 6 PAGASA stations from normals)
        fig2 = generate_weather_monitoring_map(self.live_obs_df, self.live_fcst_df, self.normals_df, variable="temperature")
        self.assertIsInstance(fig2, go.Figure)
        self.assertIn("layout", fig2.to_dict())

    def test_synoptic_stations_luzon_bounding(self):
        """Verifies all verified PAGASA synoptic stations fall strictly within Luzon coordinates and entities."""
        valid_entities = set(get_all_entities()) | {"Metro Manila (NCR)", "Metro Manila", "NCR"}
        for name, data in VERIFIED_PAGASA_STATIONS.items():
            lat = data["latitude"]
            lon = data["longitude"]
            prov = data["province"]
            self.assertTrue(validate_luzon_coordinates(lat, lon), f"Station {name} at ({lat}, {lon}) is outside Luzon bounds")
            self.assertIn(prov, valid_entities, f"Station {name} province '{prov}' not recognized in Luzon registry")


if __name__ == "__main__":
    unittest.main(verbosity=2)
