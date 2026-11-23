"""
tests/test_kislap_chatbot.py
KISLAP: Step 19 KISLAP AI Chatbot Unit Tests

Tests:
1. Suggested questions coverage for all 16 operational pages.
2. Refusal of Visayas and Mindanao out-of-scope inquiries.
3. Refusal of provincial demand disaggregation.
4. Handling of unverified / empty outage telemetry (anti-fabrication).
5. Accurate retrieval of peak demand, generation capacity, alert thresholds, and heat sensitivity.
6. Structured response dictionary formatting and markdown generation.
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

from kislap_chatbot import (
    answer_query,
    format_assistant_response,
    PAGE_SUGGESTED_QUESTIONS,
    KNOWLEDGE_BASE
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


class TestKislapChatbot(unittest.TestCase):

    def test_suggested_questions_all_16_pages(self):
        """Verify each of the 16 pages has at least 3 pre-populated suggested questions."""
        for page_name in ALL_16_PAGES:
            self.assertIn(
                page_name, PAGE_SUGGESTED_QUESTIONS,
                f"Missing suggested questions for page: {page_name}"
            )
            questions = PAGE_SUGGESTED_QUESTIONS[page_name]
            self.assertGreaterEqual(
                len(questions), 3,
                f"Page '{page_name}' must have at least 3 suggested questions (has {len(questions)})"
            )
            for q in questions:
                self.assertIsInstance(q, str)
                self.assertTrue(len(q.strip()) > 10, f"Question '{q}' is too short")

    def test_visayas_mindanao_refusal(self):
        """Verify queries asking about Visayas or Mindanao grids are strictly refused."""
        test_queries = [
            "What is the power demand in Cebu and Bohol?",
            "Can you show me the Mindanao grid status?",
            "Are there brownouts in Davao City?",
            "Tell me about Leyte geothermal power generation."
        ]
        for query in test_queries:
            resp = answer_query(query)
            self.assertEqual(
                resp.get("status"), "refusal",
                f"Query '{query}' should be refused with status 'refusal'"
            )
            self.assertIn("Luzon", resp.get("direct_answer", ""))
            self.assertIn("strictly monitors the Luzon Grid only", resp.get("direct_answer", ""))

    def test_provincial_demand_refusal(self):
        """Verify queries requesting provincial demand disaggregation are refused."""
        test_queries = [
            "What is the provincial demand for Pampanga?",
            "Can you disaggregate demand for Batangas province?",
            "Show me the demand per province in Luzon."
        ]
        for query in test_queries:
            resp = answer_query(query)
            self.assertEqual(
                resp.get("status"), "refusal",
                f"Provincial demand disaggregation query '{query}' must be refused"
            )
            self.assertIn("refuses to disaggregate bulk Luzon Grid electricity demand", resp.get("direct_answer", ""))

    def test_peak_demand_retrieval(self):
        """Verify all-time peak demand query returns 14,016 MW (April 24, 2024)."""
        resp = answer_query("What is the all-time peak demand for Luzon?")
        self.assertEqual(resp.get("status"), "success")
        self.assertIn("14,016 MW", resp.get("direct_answer", ""))
        self.assertIn("April 24, 2024", resp.get("direct_answer", ""))

    def test_alert_thresholds_retrieval(self):
        """Verify alert threshold query returns regulated contingency reserve (668 MW) and 0 MW."""
        resp = answer_query("What are the thresholds for Yellow and Red alerts?")
        self.assertEqual(resp.get("status"), "success")
        answer_text = resp.get("direct_answer", "")
        self.assertIn("668 MW", answer_text)
        self.assertIn("0 MW", answer_text)

    def test_weather_heat_sensitivity_retrieval(self):
        """Verify heat sensitivity query returns ~115-135 MW per degree Celsius."""
        resp = answer_query("How does temperature and heat index affect electricity demand?")
        self.assertEqual(resp.get("status"), "success")
        answer_text = resp.get("direct_answer", "")
        self.assertIn("115 MW", answer_text)
        self.assertIn("135 MW", answer_text)

    def test_ml_interruption_prediction_sufficiency(self):
        """Verify machine learning outage prediction explains minimum sample size (N >= 30) policy."""
        resp = answer_query("How does the machine learning outage model predict brownouts?")
        self.assertEqual(resp.get("status"), "success")
        answer_text = resp.get("direct_answer", "")
        self.assertIn("refused", answer_text.lower())
        self.assertIn("n < 30", answer_text.lower())

    def test_structured_response_fields(self):
        """Verify answer_query returns all required structured fields."""
        resp = answer_query("What is KISLAP?")
        required_fields = [
            "direct_answer",
            "supporting_data",
            "analytical_explanation",
            "official_source",
            "limitations",
            "status"
        ]
        for field in required_fields:
            self.assertIn(field, resp, f"Response missing field '{field}'")
            self.assertTrue(resp[field], f"Field '{field}' should not be empty")

    def test_format_assistant_response(self):
        """Verify response formatter outputs properly styled markdown."""
        resp = answer_query("What is the generation capacity in Luzon?")
        formatted_md = format_assistant_response(resp)
        self.assertIsInstance(formatted_md, str)
        self.assertIn("### 💡 Direct Answer", formatted_md)
        self.assertIn("#### 📊 Key Supporting Data", formatted_md)
        self.assertIn("#### 🔍 Analytical Context", formatted_md)
        self.assertIn("#### 📜 Official Source", formatted_md)
        self.assertIn("Scientific Caveats & Scope Boundaries", formatted_md)


if __name__ == "__main__":
    unittest.main()
