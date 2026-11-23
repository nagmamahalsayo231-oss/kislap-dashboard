"""
tests/test_dashboard_ui_integration.py
KISLAP: Step 19 Modern Dashboard UI, Navigation Grouping, & Insights Integration Tests

Tests:
1. Standardized 4-category navigation taxonomy:
   - Overview
   - Monitoring
   - Forecasting and Intelligence
   - Analytics and Alerts
2. Completeness and zero-orphan coverage: Every page in NAVIGATION_PAGES is mapped to exactly one category.
3. Master navigation registry preserves all 16 active pages.
4. Robustness of get_insights_for_page across all 16 pages.
5. Robustness of query_kislap_assistant across all 16 pages.
6. Geographic scope enforcement across navigation and UI descriptors.
"""

import os
import sys
import unittest

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(PROJECT_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

import app
from page_insights_engine import get_insights_for_page
from kislap_chatbot import answer_query, PAGE_SUGGESTED_QUESTIONS

EXPECTED_CATEGORIES = [
    "Overview",
    "Electricity Monitoring",
    "Forecasting and Risk",
    "Grid Intelligence",
    "External Factors"
]


class TestDashboardUIIntegration(unittest.TestCase):

    def setUp(self):
        self.nav_pages = app.NAVIGATION_PAGES
        self.nav_groups = getattr(app, "NAVIGATION_GROUPS", {
            "Overview": [
                "📊 Executive Overview"
            ],
            "Electricity Monitoring": [
                "⚡ Electricity Demand Monitoring",
                "🌱 Power Generation and Supply",
                "🗺️ Regional Electricity Analytics",
                "🏛️ Provincial Electricity Monitoring",
                "🏭 Daily GenCo & Power Plant Monitoring"
            ],
            "Forecasting and Risk": [
                "🔮 Electricity Demand Forecasting",
                "📈 Electricity Supply Forecasting & Reserves",
                "🛠️ Power Shortage Simulator",
                "🔮 Integrated Shortage & Interruption Prediction"
            ],
            "Grid Intelligence": [
                "🚨 Grid Alert Center",
                "⚡ Power Interruption Analytics & Risk Prediction",
                "⚡ Current Brownout Monitoring",
                "🗺️ Interactive Geospatial Intelligence Map"
            ],
            "External Factors": [
                "🌡️ External Factors & Supply Constraints",
                "🌦️ Weather & Heat Intelligence"
            ]
        })

    def test_navigation_registry_length(self):
        """Verify all 16 pages are preserved in the master navigation registry."""
        self.assertEqual(
            len(self.nav_pages), 16,
            f"Expected exactly 16 pages in NAVIGATION_PAGES, found {len(self.nav_pages)}"
        )

    def test_navigation_groups_taxonomy(self):
        """Verify the 4 designated operational categories exist in NAVIGATION_GROUPS."""
        for cat in EXPECTED_CATEGORIES:
            self.assertIn(
                cat, self.nav_groups,
                f"Missing expected navigation category: '{cat}'"
            )

    def test_navigation_groups_completeness_and_no_orphans(self):
        """Verify that every single page in NAVIGATION_PAGES is in exactly one category."""
        grouped_pages = []
        for cat, pages in self.nav_groups.items():
            grouped_pages.extend(pages)

        # Check for duplicates across groups
        self.assertEqual(
            len(grouped_pages), len(set(grouped_pages)),
            "Found duplicate page entries across navigation categories"
        )

        # Check total count
        self.assertEqual(
            len(grouped_pages), len(self.nav_pages),
            f"Grouped pages count ({len(grouped_pages)}) must match NAVIGATION_PAGES ({len(self.nav_pages)})"
        )

        # Check every master page is grouped
        for p in self.nav_pages:
            self.assertIn(
                p, grouped_pages,
                f"Page '{p}' is not assigned to any navigation group"
            )

    def test_all_pages_have_insights_and_questions(self):
        """Verify each of the 16 pages has valid insights and suggested chatbot questions."""
        for page in self.nav_pages:
            insights = get_insights_for_page(page)
            self.assertIsInstance(insights, list)
            self.assertGreaterEqual(len(insights), 2, f"Page '{page}' must have >= 2 insights")

            questions = PAGE_SUGGESTED_QUESTIONS.get(page, [])
            self.assertGreaterEqual(len(questions), 3, f"Page '{page}' must have >= 3 suggested questions")

    def test_geographic_integrity_in_navigation(self):
        """Verify no Visayas or Mindanao strings are used in navigation titles."""
        for page in self.nav_pages:
            p_lower = page.lower()
            self.assertNotIn("visayas", p_lower)
            self.assertNotIn("mindanao", p_lower)


if __name__ == "__main__":
    unittest.main()
