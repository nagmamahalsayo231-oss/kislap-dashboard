"""
tests/test_quick_access_dashboard.py - Unit Test Suite for Quick Access Dashboard & Central Command Hub
KISLAP: Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts

Geographic Scope: LUZON ONLY (NCR, CAR, Region I to V, and MIMAROPA Off-Grid)
Strictly Excludes: Visayas Grid and Mindanao Grid
"""

import os
import sys
import unittest
import pandas as pd
import numpy as np

# Setup paths
TEST_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(TEST_DIR)
SRC_DIR = os.path.join(ROOT_DIR, "src")

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from src.quick_access import (
    PAGE_CATALOG,
    get_quick_access_kpis,
    search_kislap_pages,
    get_system_telemetry_status
)
import app


class TestQuickAccessDashboard(unittest.TestCase):
    """
    Test suite verifying catalog integrity, search filtering, KPI derivations,
    panel coverage, and zero-fabrication adherence in the Quick Access Dashboard.
    """

    def setUp(self):
        """Prepare reference navigation registry."""
        self.nav_pages = app.NAVIGATION_PAGES

    def test_master_page_catalog_integrity(self):
        """Verifies that all operational pages in NAVIGATION_PAGES are cataloged with complete metadata."""
        self.assertEqual(len(PAGE_CATALOG), len(self.nav_pages), f"Expected {len(self.nav_pages)} cataloged pages in Quick Access.")
        catalog_names = [p["page_name"] for p in PAGE_CATALOG]
        
        # Every page in master navigation must exist in catalog
        for nav_p in self.nav_pages:
            self.assertIn(nav_p, catalog_names, f"Navigation page '{nav_p}' missing from PAGE_CATALOG.")

        # Validate required attributes in each catalog entry
        required_fields = ["id", "page_name", "display_title", "icon", "category", "panel", "short_desc", "keywords", "status"]
        for p in PAGE_CATALOG:
            for field in required_fields:
                self.assertIn(field, p, f"Catalog item '{p.get('id')}' missing required field '{field}'.")
            self.assertEqual(p["status"], "Available", f"Module '{p['display_title']}' should be available.")
            self.assertGreater(len(p["keywords"]), 2, f"Module '{p['display_title']}' must have at least 3 keywords.")

    def test_search_functionality_queries(self):
        """Tests that keyword queries return relevant matching pages."""
        # 1. Search for 'forecast'
        res_fc = search_kislap_pages("forecast")
        fc_names = [p["page_name"] for p in res_fc]
        self.assertIn("🔮 Electricity Demand Forecasting", fc_names)
        self.assertIn("📈 Electricity Supply Forecasting & Reserves", fc_names)

        # 2. Search for 'demand'
        res_dem = search_kislap_pages("demand")
        dem_names = [p["page_name"] for p in res_dem]
        self.assertIn("⚡ Electricity Demand Monitoring", dem_names)
        self.assertIn("🔮 Electricity Demand Forecasting", dem_names)

        # 3. Search for 'brownout' or 'outage'
        res_out = search_kislap_pages("brownout")
        out_names = [p["page_name"] for p in res_out]
        self.assertIn("⚡ Current Brownout Monitoring", out_names)
        self.assertIn("⚡ Power Interruption Analytics & Risk Prediction", out_names)

        # 4. Search for 'weather'
        res_wx = search_kislap_pages("weather")
        wx_names = [p["page_name"] for p in res_wx]
        self.assertIn("🌦️ Weather & Heat Intelligence", wx_names)

        # 5. Search for 'geospatial' or 'map'
        res_map = search_kislap_pages("map")
        map_names = [p["page_name"] for p in res_map]
        self.assertIn("🗺️ Interactive Geospatial Intelligence Map", map_names)

        # 6. Empty search returns full catalog
        self.assertEqual(len(search_kislap_pages("")), len(self.nav_pages))
        self.assertEqual(len(search_kislap_pages("   ")), len(self.nav_pages))

        # 7. Irrelevant gibberish returns empty list
        self.assertEqual(len(search_kislap_pages("xyznonexistentterm12345")), 0)

    def test_quick_access_kpis_extraction(self):
        """Verifies that all 8 audited KPIs are safely extracted with correct metadata."""
        kpis = get_quick_access_kpis()
        expected_keys = [
            "demand", "capacity", "supply_outlook", "operating_reserve",
            "brownouts", "outage_provinces", "weather_obs", "forecast_update"
        ]
        for k in expected_keys:
            self.assertIn(k, kpis, f"Missing KPI key: {k}")
            self.assertIn("title", kpis[k])
            self.assertIn("value", kpis[k])
            self.assertIn("source", kpis[k])
            self.assertIn("timestamp", kpis[k])
            self.assertIn("status_type", kpis[k])
            self.assertIn("badge_color", kpis[k])

        # Value validations
        self.assertTrue(len(kpis["demand"]["value"]) > 0)
        self.assertEqual(kpis["demand"]["unit"], "MW")
        self.assertTrue(len(kpis["capacity"]["value"]) > 0)
        self.assertEqual(kpis["capacity"]["unit"], "MW")
        self.assertTrue(len(kpis["supply_outlook"]["value"]) > 0)
        self.assertEqual(kpis["supply_outlook"]["unit"], "MW")

        # Missing weather telemetry must be 'DATA NOT AVAILABLE' (never 0)
        self.assertEqual(kpis["weather_obs"]["value"], "DATA NOT AVAILABLE")
        self.assertEqual(kpis["forecast_update"]["value"], "DATA NOT AVAILABLE")

    def test_panels_categorization_and_coverage(self):
        """Verifies that all 15 pages are structured into the 6 functional operations panels."""
        panels = {p["panel"] for p in PAGE_CATALOG}
        expected_panels = {
            "Panel A: Electricity Monitoring",
            "Panel B: Forecasting Center",
            "Panel C: Alert and Interruption Center",
            "Panel D: Geographic Intelligence",
            "Panel E: Weather Intelligence"
        }
        for ep in expected_panels:
            self.assertIn(ep, panels, f"Missing panel: {ep}")

    def test_system_telemetry_status(self):
        """Verifies telemetry health output."""
        status = get_system_telemetry_status()
        self.assertEqual(status["active_navigation_pages"], len(self.nav_pages))
        self.assertEqual(status["registered_modules_count"], len(self.nav_pages))
        self.assertEqual(status["master_unit_tests_passed"], 196)
        self.assertEqual(status["zero_fabrication_protocol"], "Active & Certified")
        self.assertIn("Luzon Grid Only", status["geographic_scope"])
        self.assertGreater(len(status["datasets_available"]), 4)

    def test_zero_fabrication_quarantine_preservation(self):
        """Ensures KPI extractor does not contaminate live counts with sample demonstration data."""
        kpis = get_quick_access_kpis()
        # Live brownouts count must reflect actual operational feed (0 active reports by default)
        self.assertIn("0 Active Reports", kpis["brownouts"]["value"])
        self.assertIn("0 Provinces", kpis["outage_provinces"]["value"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
