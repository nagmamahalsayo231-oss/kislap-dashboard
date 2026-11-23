"""
tests/test_page_insights_engine.py
KISLAP: Step 19 Page-by-Page Analytical Insights Engine Tests

Tests:
1. Retrieval of analytical insights across all 16 operational pages.
2. Verification of standardized 7-attribute insight schema:
   - title
   - finding
   - observation
   - interpretation
   - source
   - timestamp
   - status
3. Verification of severity categorization (info, warning, danger, success).
4. Validation of geographic scope (strictly Luzon; zero Visayas/Mindanao inclusion).
5. Validation of scientific integrity (transparent data limits, no provincial demand disaggregation).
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

from page_insights_engine import (
    get_insights_for_page,
    INSIGHT_SEVERITY_STYLES
)

ALL_16_PAGES = [
    "📊 Executive Overview",
    "⚡ Electricity Demand Monitoring",
    "🌱 Power Generation and Supply",
    "🗺️ Regional Electricity Analytics",
    "🚨 Grid Alert Center",
    "🛠️ Power Shortage Simulator",
    "🔮 Electricity Demand Forecasting",
    "📈 Electricity Supply Forecasting & Reserves",
    "⚡ Power Interruption Analytics & Risk Prediction",
    "🌡️ External Factors & Supply Constraints",
    "🏛️ Provincial Electricity Monitoring",
    "🗺️ Interactive Geospatial Intelligence Map",
    "⚡ Current Brownout Monitoring",
    "🏭 Daily GenCo & Power Plant Monitoring",
    "🌦️ Weather & Heat Intelligence",
    "🔮 Integrated Shortage & Interruption Prediction",
]

REQUIRED_KEYS = [
    "title",
    "finding",
    "observation",
    "interpretation",
    "source",
    "timestamp",
    "status"
]


class TestPageInsightsEngine(unittest.TestCase):

    def test_all_16_pages_return_insights(self):
        """Verify each of the 16 active pages produces at least 2 analytical insights."""
        for page_name in ALL_16_PAGES:
            insights = get_insights_for_page(page_name)
            self.assertIsInstance(insights, list, f"Insights for {page_name} must be a list")
            self.assertGreaterEqual(
                len(insights), 2,
                f"Page '{page_name}' must return at least 2 analytical insights (got {len(insights)})"
            )

    def test_schema_conformance(self):
        """Verify all insights adhere to the 7-attribute standard schema."""
        for page_name in ALL_16_PAGES:
            insights = get_insights_for_page(page_name)
            for idx, insight in enumerate(insights):
                for key in REQUIRED_KEYS:
                    self.assertIn(
                        key, insight,
                        f"Page '{page_name}', insight #{idx} missing required key '{key}'"
                    )
                    self.assertIsInstance(
                        insight[key], str,
                        f"Page '{page_name}', insight #{idx} key '{key}' must be a string"
                    )
                    self.assertTrue(
                        len(insight[key].strip()) > 0,
                        f"Page '{page_name}', insight #{idx} key '{key}' cannot be empty"
                    )

    def test_severity_levels(self):
        """Verify severity levels match defined severity styles."""
        valid_severities = set(INSIGHT_SEVERITY_STYLES.keys())
        for page_name in ALL_16_PAGES:
            insights = get_insights_for_page(page_name)
            for idx, insight in enumerate(insights):
                severity = insight.get("severity", "info")
                self.assertIn(
                    severity, valid_severities,
                    f"Page '{page_name}', insight #{idx} has invalid severity '{severity}'"
                )

    def test_luzon_geographic_integrity(self):
        """Verify that insights affirm Luzon scope and do not treat Visayas or Mindanao as monitored grids."""
        # Check that where Visayas/Mindanao are mentioned, it is in an exclusion/scope context
        for page_name in ALL_16_PAGES:
            insights = get_insights_for_page(page_name)
            for idx, insight in enumerate(insights):
                full_text = (
                    f"{insight['title']} {insight['finding']} {insight['observation']} "
                    f"{insight['interpretation']}"
                ).lower()
                if "visayas" in full_text or "mindanao" in full_text:
                    # Must contain exclusion terms
                    has_exclusion = any(word in full_text for word in ["exclude", "excluded", "strictly", "outside", "scope", "interconnection"])
                    self.assertTrue(
                        has_exclusion,
                        f"Page '{page_name}', insight #{idx} mentions Visayas/Mindanao without explicit exclusion statement"
                    )

    def test_provincial_demand_anti_fabrication(self):
        """Verify provincial page insight explicitly states demand telemetry limitation."""
        insights = get_insights_for_page("🏛️ Provincial Electricity Monitoring")
        found_refusal_or_limitation = False
        for insight in insights:
            full_text = f"{insight['title']} {insight['finding']} {insight['interpretation']}".lower()
            if "provincial" in full_text and ("not available" in full_text or "refuses" in full_text or "bulk" in full_text):
                found_refusal_or_limitation = True
                break
        self.assertTrue(
            found_refusal_or_limitation,
            "Provincial page insights must clearly document that provincial demand is not available at bulk grid level"
        )

    def test_unknown_page_fallback(self):
        """Verify unknown page name returns graceful fallback insights without crashing."""
        insights = get_insights_for_page("Nonexistent Test Page 123")
        self.assertIsInstance(insights, list)
        self.assertGreaterEqual(len(insights), 1)
        self.assertIn("title", insights[0])


if __name__ == "__main__":
    unittest.main()
