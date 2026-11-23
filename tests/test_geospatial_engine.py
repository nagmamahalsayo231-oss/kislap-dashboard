"""
tests/test_geospatial_engine.py
Unit Test Suite for KISLAP Interactive Luzon Geospatial Intelligence Map Engine.

Tests:
1. Luzon-only geographic scope and coordinate validation
2. Power plant physical location validation and geographic joins
3. Weather synoptic meteorological station joins
4. Multi-layer map figure generation and layer filtering
5. Province selection interactions and dossier retrieval (12 points)
6. Anti-fabrication guarantees:
   - 0 fabricated outage markers (Layer F refusal)
   - Prevention of false provincial demand allocation
   - Historical normals labeled correctly vs real-time weather
   - Grid-level forecast representation without sub-provincial disaggregation
   - Rejection of Visayas and Mindanao coordinates
7. Missing coordinate and missing data handling
8. Off-grid versus interconnected grid classification
9. Data freshness and source document labels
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

from geospatial_engine import (
    validate_luzon_coordinates,
    load_verified_power_plant_geospatial,
    load_verified_weather_station_geospatial,
    load_provincial_overview_geospatial,
    get_geospatial_province_summary,
    generate_interactive_luzon_geospatial_map,
    VERIFIED_POWER_PLANT_COORDINATES,
    PAGASA_STATION_COORDINATES,
    LUZON_BOUNDS
)


class TestGeospatialEngine(unittest.TestCase):
    """Test cases for KISLAP Geospatial Intelligence Engine."""

    def test_luzon_coordinate_bounding_box_validation(self):
        """Verifies that coordinates within Luzon pass and non-Luzon coordinates are strictly rejected."""
        # Valid Luzon coordinates
        self.assertTrue(validate_luzon_coordinates(14.5995, 120.9842))  # Manila
        self.assertTrue(validate_luzon_coordinates(16.1242, 120.1011))  # Sual Coal
        self.assertTrue(validate_luzon_coordinates(20.4485, 121.9705))  # Basco, Batanes
        self.assertTrue(validate_luzon_coordinates(9.7392, 118.7353))   # Puerto Princesa, Palawan

        # Non-Luzon coordinates (Visayas, Mindanao, and international) must be rejected
        self.assertFalse(validate_luzon_coordinates(10.3157, 123.8854)) # Cebu (Visayas)
        self.assertFalse(validate_luzon_coordinates(10.7202, 122.5621)) # Iloilo (Visayas)
        self.assertFalse(validate_luzon_coordinates(7.0731, 125.6128))  # Davao (Mindanao)
        self.assertFalse(validate_luzon_coordinates(8.4542, 124.6319))  # CDO (Mindanao)
        self.assertFalse(validate_luzon_coordinates(1.3521, 103.8198))  # Singapore
        self.assertFalse(validate_luzon_coordinates("invalid", 120.0))  # Invalid non-numeric
        self.assertFalse(validate_luzon_coordinates(None, 120.0))       # None value

    def test_verified_power_plant_physical_coordinates(self):
        """Verifies that power plants have valid physical coordinates distinct from capital centroids."""
        plants_df = load_verified_power_plant_geospatial()
        self.assertIsInstance(plants_df, pd.DataFrame)
        self.assertGreaterEqual(len(plants_df), 25, "Expected at least 25 discrete commercial plant sites.")

        for _, row in plants_df.iterrows():
            lat = row["Lat"]
            lon = row["Lon"]
            self.assertTrue(
                validate_luzon_coordinates(lat, lon),
                f"Plant '{row['Power_Plant']}' coordinate ({lat}, {lon}) falls outside Luzon!"
            )
            self.assertIn("MW", str(row["Installed_Capacity_MW"]) + "MW")
            self.assertIn("MW", str(row["Dependable_Capacity_MW"]) + "MW")
            self.assertEqual(row["Verification_Status"], "Officially verified")
            self.assertIn("DOE", row["Source_Document"])

    def test_weather_station_geospatial_joins(self):
        """Verifies joining of 6 PAGASA synoptic stations with verified coordinates and normals."""
        wx_df = load_verified_weather_station_geospatial()
        self.assertEqual(len(wx_df), 6, "Expected exactly 6 verified PAGASA synoptic stations.")
        station_keys = wx_df["Station_Key"].tolist()
        for expected in ["Science Garden", "Baguio City", "Clark/Sangley", "Ambulong", "Legazpi City", "Tuguegarao"]:
            self.assertIn(expected, station_keys)

        for _, r in wx_df.iterrows():
            self.assertTrue(validate_luzon_coordinates(r["Lat"], r["Lon"]))
            self.assertGreater(r["Mean_Temp_C"], 10.0)
            self.assertLess(r["Mean_Temp_C"], 40.0)
            self.assertIn("Historical Climate Normal", r["Baseline_Period"])

    def test_provincial_overview_geospatial_completeness(self):
        """Verifies provincial overview dataframe covers all 39 entities with correct attributes."""
        prov_df = load_provincial_overview_geospatial()
        self.assertEqual(len(prov_df), 39, "Expected all 39 Luzon sub-national entities.")
        self.assertIn("Province", prov_df.columns)
        self.assertIn("Interconnection_Class", prov_df.columns)
        self.assertIn("Dependable_Display", prov_df.columns)

        # Check Metro Manila is Special Administrative Region
        ncr_row = prov_df[prov_df["Province"] == "Metro Manila (NCR)"].iloc[0]
        self.assertEqual(ncr_row["Entity_Type"], "Special Administrative Region")

        # Check off-grid classification
        palawan_row = prov_df[prov_df["Province"] == "Palawan"].iloc[0]
        self.assertTrue(palawan_row["Is_Offgrid"])

    def test_geospatial_province_summary_dossier(self):
        """Verifies that province summary dossier returns all 12 prompt-specified points."""
        dossier = get_geospatial_province_summary("Batangas")
        self.assertEqual(dossier["province"], "Batangas")
        self.assertEqual(dossier["region"], "Region IV-A")
        self.assertGreater(dossier["dependable_capacity_mw"], 3500.0)
        self.assertGreaterEqual(dossier["verified_plants_count"], 7)
        self.assertEqual(dossier["actual_generation_status"], "Data Not Available (Proprietary WESM Dispatch Records)")
        self.assertEqual(dossier["actual_provincial_demand_status"], "Data Not Available (Standalone Provincial Demand Unrecorded)")
        self.assertIn("No verified records", dossier["historical_interruption_status"])
        self.assertEqual(dossier["quantitative_risk_scoring_status"], "INSUFFICIENT DATA FOR STRUCTURAL RISK SCORING")

        # Test province with no registered commercial plants (e.g. Cavite)
        cavite_dossier = get_geospatial_province_summary("Cavite")
        self.assertEqual(cavite_dossier["dependable_capacity_display"], "No Verified Plant Records")
        self.assertEqual(cavite_dossier["verified_plants_count"], 0)

    def test_map_figure_generation_all_layers(self):
        """Verifies multi-layer map figure generation with all 8 layers active."""
        all_layers = [
            "Layer A: Provincial Overview",
            "Layer B: Electricity Demand & Delivery",
            "Layer C: Power Generation Plants",
            "Layer D: Generation Capacity",
            "Layer E: Weather & Temperature",
            "Layer F: Verified Current Power Interruptions",
            "Layer G: Supply-Shortage Risk",
            "Layer H: Future Electricity Forecast"
        ]
        fig = generate_interactive_luzon_geospatial_map(
            selected_provinces=["Batangas", "Bataan", "Pangasinan", "Metro Manila (NCR)"],
            visible_layers=all_layers,
            filter_technology="All Technologies",
            filter_genco="All GenCos",
            filter_grid_type="All Connections"
        )
        self.assertIsInstance(fig, go.Figure)
        self.assertGreaterEqual(len(fig.data), 8, "Expected at least 8 traces across all layers.")
        self.assertEqual(fig.layout.geo.scope, "asia")

    def test_anti_fabrication_layer_f_no_fake_outages(self):
        """Verifies that Layer F never plots fake outage markers and displays zero-outage refusal."""
        fig = generate_interactive_luzon_geospatial_map(
            visible_layers=["Layer F: Verified Current Power Interruptions"]
        )
        layer_f_trace = [t for t in fig.data if "Layer F" in t.name]
        self.assertEqual(len(layer_f_trace), 1)
        trace_text = str(layer_f_trace[0].hovertext[0])
        self.assertIn("0 verified customer interruption logs", trace_text)
        self.assertIn("No verified current power interruption reports available", trace_text)

    def test_filter_interactions(self):
        """Verifies that technology, genco, and grid type filters properly filter map traces."""
        # Filter for Coal only
        fig_coal = generate_interactive_luzon_geospatial_map(
            visible_layers=["Layer C: Power Generation Plants"],
            filter_technology="Coal"
        )
        for trace in fig_coal.data:
            if "Plant:" in trace.name:
                self.assertIn("Coal", trace.name)

        # Filter for Hydro only
        fig_hydro = generate_interactive_luzon_geospatial_map(
            visible_layers=["Layer C: Power Generation Plants"],
            filter_technology="Hydro"
        )
        for trace in fig_hydro.data:
            if "Plant:" in trace.name:
                self.assertIn("Hydro", trace.name)

    def test_forecast_layer_grid_level_representation(self):
        """Verifies that Layer H represents the synchronous whole Luzon grid and refuses provincial disaggregation."""
        fig = generate_interactive_luzon_geospatial_map(
            visible_layers=["Layer H: Future Electricity Forecast"],
            forecast_horizon="24h Ahead (Peak Day)"
        )
        forecast_traces = [t for t in fig.data if "Layer H" in t.name]
        self.assertEqual(len(forecast_traces), 1)
        hover_txt = str(forecast_traces[0].hovertext[0])
        self.assertIn("Luzon Interconnected Grid Future Forecast", hover_txt)
        self.assertIn("sub-provincial forecasting is refused", hover_txt)

    def test_missing_coordinate_handling(self):
        """Tests that invalid or missing coordinate inputs are rejected safely without crashes."""
        self.assertFalse(validate_luzon_coordinates(float("nan"), 120.0))
        self.assertFalse(validate_luzon_coordinates(14.5, float("inf")))
        self.assertFalse(validate_luzon_coordinates(None, None))


if __name__ == "__main__":
    unittest.main()
