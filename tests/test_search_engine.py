"""
tests/test_search_engine.py
Unit Test Suite for KISLAP Centralized Multi-Corpus Search Engine
"""

import unittest
import sys
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from search_engine import (
    SearchResult,
    normalize_query_text,
    expand_query_synonyms,
    highlight_search_terms,
    search_kislap_central,
    get_search_categories,
    get_search_regions,
    get_sample_search_queries,
    MODULE_INDEX,
    POWER_PLANTS_CATALOG,
    PROVINCES_INDEX,
    DATASET_METADATA_CATALOG
)


class TestSearchEngine(unittest.TestCase):
    """Test suite verifying KISLAP centralized search engine functionality."""

    def test_normalize_query_text(self):
        """Verifies text normalization, lowercasing, and punctuation stripping."""
        query = "  Electricity-Demand, & Hourly Load?!  "
        tokens = normalize_query_text(query)
        self.assertIn("electricity-demand", tokens)
        self.assertIn("hourly", tokens)
        self.assertIn("load", tokens)
        self.assertEqual(normalize_query_text(""), [])
        self.assertEqual(normalize_query_text("   "), [])

    def test_expand_query_synonyms(self):
        """Verifies synonym expansion across domain terms."""
        tokens = ["demand", "brownout"]
        expanded = expand_query_synonyms(tokens)
        self.assertIn("load", expanded)
        self.assertIn("outage", expanded)
        self.assertIn("interruption", expanded)

    def test_highlight_search_terms(self):
        """Verifies search term highlighting with styled HTML tags."""
        text = "Hourly demand monitoring in Luzon Grid"
        highlighted = highlight_search_terms(text, "demand")
        self.assertIn('<span style="background: rgba(54, 197, 232, 0.25)', highlighted)
        self.assertIn("demand", highlighted)

        # Empty handling
        self.assertEqual(highlight_search_terms("", "demand"), "")
        self.assertEqual(highlight_search_terms("Hello", ""), "Hello")

    def test_search_kislap_central_empty_or_whitespace(self):
        """Verifies empty or whitespace queries return empty results gracefully."""
        self.assertEqual(search_kislap_central(""), [])
        self.assertEqual(search_kislap_central("   "), [])

    def test_search_kislap_central_modules(self):
        """Verifies module indexing and retrieval by keyword."""
        results = search_kislap_central("executive overview", category_filter="Modules")
        self.assertGreater(len(results), 0)
        top = results[0]
        self.assertEqual(top.category, "Module")
        self.assertIn("Executive Overview", top.title)
        self.assertEqual(top.target_page, "📊 Executive Overview")

    def test_search_kislap_central_power_plants(self):
        """Verifies power plant registry searching."""
        results = search_kislap_central("Sual Coal", category_filter="Power Plants")
        self.assertGreater(len(results), 0)
        sual = results[0]
        self.assertEqual(sual.category, "Power Plant")
        self.assertIn("Sual", sual.title)
        self.assertEqual(sual.target_page, "🏭 Daily GenCo & Power Plant Monitoring")
        self.assertIn("Pangasinan", sual.geographic_scope)

    def test_search_kislap_central_provinces(self):
        """Verifies provincial and DU registry searching."""
        results = search_kislap_central("Batangas Meralco", category_filter="Provinces & Utilities")
        self.assertGreater(len(results), 0)
        batangas = results[0]
        self.assertEqual(batangas.category, "Province")
        self.assertIn("Batangas", batangas.title)
        self.assertEqual(batangas.target_page, "🏛️ Provincial Electricity Monitoring")

    def test_search_kislap_central_datasets(self):
        """Verifies master dataset inventory searching."""
        results = search_kislap_central("luzon_hourly_demand", category_filter="Datasets & Governance")
        self.assertGreater(len(results), 0)
        ds = results[0]
        self.assertEqual(ds.category, "Dataset")
        self.assertIn("luzon_hourly_demand_long_2013_2025.csv", ds.title)
        self.assertIn("113,952", ds.snippet)

    def test_search_kislap_central_category_filter(self):
        """Verifies strict category filtering."""
        # Query that could match plants and modules
        plant_results = search_kislap_central("Coal", category_filter="Power Plants")
        for r in plant_results:
            self.assertEqual(r.category, "Power Plant")

        module_results = search_kislap_central("Power Generation", category_filter="Modules")
        for r in module_results:
            self.assertEqual(r.category, "Module")

    def test_search_kislap_central_region_filter(self):
        """Verifies geographic regional filtering."""
        results = search_kislap_central("Coal", category_filter="Power Plants", region_filter="Region I")
        self.assertGreater(len(results), 0)
        for r in results:
            self.assertTrue("Region I" in r.geographic_scope or "Pangasinan" in r.geographic_scope)

    def test_search_kislap_central_synonyms_shortage(self):
        """Verifies synonym search for blackouts and shortage alerts."""
        results = search_kislap_central("blackout", category_filter="All Categories")
        self.assertGreater(len(results), 0)
        matched_pages = [r.target_page for r in results]
        self.assertTrue(any("Brownout" in p or "Alert" in p or "Interruption" in p for p in matched_pages))

    def test_get_search_categories_and_regions(self):
        """Verifies categories, regions, and quick sample queries are available."""
        cats = get_search_categories()
        self.assertIn("All Categories", cats)
        self.assertIn("Modules", cats)
        self.assertIn("Power Plants", cats)

        regs = get_search_regions()
        self.assertIn("All Regions", regs)
        self.assertIn("National Capital Region (NCR)", regs)

        queries = get_sample_search_queries()
        self.assertGreater(len(queries), 5)
        self.assertIn("Electricity Demand", queries)


if __name__ == "__main__":
    unittest.main()
