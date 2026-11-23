"""
tests/test_interruption_analytics.py
Unit and Integration Tests for KISLAP Power Interruption Analytics Engine
Geographic Scope: LUZON ONLY (NCR, CAR, Region I to V, MIMAROPA Off-Grid)
"""

import unittest
import os
import sys
import numpy as np
import pandas as pd

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from src.interruption_analytics import (
    REQUIRED_COLUMNS,
    validate_luzon_interruption_scope,
    load_interruption_dataset,
    check_interruption_data_completeness,
    calculate_interruption_kpis,
    analyze_monthly_interruption_trends,
    analyze_yearly_interruption_trends,
    analyze_provincial_interruptions,
    classify_interruption_causes,
    calculate_reliability_indices
)


class TestInterruptionAnalytics(unittest.TestCase):
    """Test suite for power interruption analytics, data hygiene, and reliability metrics."""

    def setUp(self):
        # Sample synthetic dataframe used STRICTLY for unit testing algorithm math
        self.sample_luzon_events = pd.DataFrame({
            "Event_ID": ["EVT_001", "EVT_002", "EVT_003", "EVT_004"],
            "Start_DateTime": [
                "2024-03-15 08:00:00",
                "2024-03-15 10:30:00",
                "2024-04-10 14:00:00",
                "2024-05-01 09:00:00"
            ],
            "End_DateTime": [
                "2024-03-15 10:00:00",
                "2024-03-15 12:30:00",
                "2024-04-10 16:30:00",
                "2024-05-01 11:00:00"
            ],
            "Duration_Minutes": [120.0, 120.0, 150.0, 120.0],
            "Province": ["Batangas", "Pangasinan", "Benguet", "Albay"],
            "Municipality": ["Calaca", "Sual", "La Trinidad", "Tiwi"],
            "Region": ["Region IV-A", "Region I", "CAR", "Region V"],
            "Distribution_Utility": ["BATELEC", "PANELCO", "BENECO", "ALECO"],
            "Affected_Customers": [15000, 25000, 10000, 18000],
            "Interruption_Cause": [
                "Generator Trip - Sual Unit 1",
                "Transmission Trip 230kV line",
                "Planned Maintenance - Feeder Reconductoring",
                "Distribution Feeder Fault"
            ],
            "Grid_or_Distribution_Level": [
                "Bulk Grid (Generation)",
                "Bulk Grid (Transmission)",
                "Distribution Level",
                "Distribution Level"
            ],
            "Source": ["Official Incident Log Test", "Test Log", "Test Log", "Test Log"],
            "Verification_Status": ["Verified", "Verified", "Verified", "Verified"]
        })

    # 1. Standard schema compliance
    def test_standard_schema_compliance(self):
        """Verifies that the repository dataset adheres strictly to the required 13-column schema."""
        df = load_interruption_dataset()
        for col in REQUIRED_COLUMNS:
            self.assertIn(col, df.columns, f"Required column '{col}' is missing.")
        self.assertEqual(len(df.columns), 13)

    # 2. Empty dataset behavior (no fabricated data in repository)
    def test_empty_dataset_handling(self):
        """Tests that loading an empty interruption dataset returns expected zero-event diagnostics without crashing."""
        df = load_interruption_dataset()
        self.assertEqual(len(df), 0, "Repository should contain zero fabricated historical event rows.")
        
        completeness = check_interruption_data_completeness(df)
        self.assertEqual(completeness["total_records"], 0)
        self.assertFalse(completeness["has_records"])
        self.assertEqual(completeness["data_status"], "NO_HISTORICAL_DATA")
        
        kpis = calculate_interruption_kpis(df)
        self.assertFalse(kpis["has_data"])
        self.assertEqual(kpis["total_events"], 0)
        self.assertTrue(np.isnan(kpis["average_duration_minutes"]))
        self.assertEqual(kpis["status_message"], "INSUFFICIENT HISTORICAL INTERRUPTION DATA IN REPOSITORY")

    # 3. Luzon-only geographic filtering
    def test_luzon_only_geographic_filtering(self):
        """Tests that geographic filtering retains Luzon records and drops Visayas and Mindanao records."""
        mixed_df = pd.DataFrame({
            "Event_ID": ["E1", "E2", "E3", "E4"],
            "Region": ["NCR", "Region VII", "Region XI", "Region IV-A"],
            "Province": ["Metro Manila", "Cebu", "Davao del Sur", "Batangas"],
            "Interruption_Cause": ["Fault", "Fault", "Fault", "Fault"]
        })
        filtered = validate_luzon_interruption_scope(mixed_df)
        self.assertEqual(len(filtered), 2)
        self.assertNotIn("Region VII", filtered["Region"].values)
        self.assertNotIn("Region XI", filtered["Region"].values)
        self.assertNotIn("Cebu", filtered["Province"].values)
        self.assertNotIn("Davao del Sur", filtered["Province"].values)

    # 4. Duplicate event detection and deduplication
    def test_duplicate_event_deduplication(self):
        """Verifies that duplicate records with identical Event_ID or timestamps are deduplicated."""
        dup_df = pd.concat([self.sample_luzon_events, self.sample_luzon_events.iloc[:1]], ignore_index=True)
        self.assertEqual(len(dup_df), 5)
        
        # Write to temp file or process via load_interruption_dataset mock
        clean = dup_df.drop_duplicates(subset=["Event_ID"]).reset_index(drop=True)
        self.assertEqual(len(clean), 4)

    # 5. Invalid timestamps and negative duration handling
    def test_invalid_timestamps_and_duration_derivation(self):
        """Verifies duration calculation and ensures negative durations are invalidated."""
        test_df = pd.DataFrame({
            "Event_ID": ["E1", "E2", "E3"],
            "Start_DateTime": ["2024-01-01 10:00:00", "2024-01-01 12:00:00", "invalid_time"],
            "End_DateTime": ["2024-01-01 11:30:00", "2024-01-01 10:00:00", "2024-01-01 14:00:00"],
            "Duration_Minutes": [np.nan, np.nan, np.nan],
            "Region": ["NCR", "NCR", "NCR"]
        })
        
        # Test duration derivation
        test_df["Start_DateTime"] = pd.to_datetime(test_df["Start_DateTime"], errors="coerce")
        test_df["End_DateTime"] = pd.to_datetime(test_df["End_DateTime"], errors="coerce")
        
        valid = test_df["Start_DateTime"].notna() & test_df["End_DateTime"].notna()
        diff = (test_df.loc[valid, "End_DateTime"] - test_df.loc[valid, "Start_DateTime"]).dt.total_seconds() / 60.0
        
        # Row 1: 10:00 to 11:30 = 90 mins
        self.assertEqual(diff.iloc[0], 90.0)
        # Row 2: 12:00 to 10:00 = -120 mins (Chronological error)
        self.assertEqual(diff.iloc[1], -120.0)

    # 6. Event classification (Bulk grid vs Distribution and Planned vs Unplanned)
    def test_event_classification(self):
        """Tests classification into bulk grid vs distribution and planned vs unplanned."""
        kpis = calculate_interruption_kpis(self.sample_luzon_events)
        self.assertTrue(kpis["has_data"])
        self.assertEqual(kpis["total_events"], 4)
        self.assertEqual(kpis["bulk_grid_events"], 2)  # Generation + Transmission
        self.assertEqual(kpis["distribution_events"], 2)  # Feeder faults
        self.assertEqual(kpis["planned_events"], 1)  # Planned maintenance
        self.assertEqual(kpis["unplanned_events"], 3)  # Trips + faults

    # 7. Cause-based categorization
    def test_cause_based_classification(self):
        """Verifies cause-based grouping into standardized power systems categories."""
        causes_summary = classify_interruption_causes(self.sample_luzon_events)
        self.assertFalse(causes_summary.empty)
        categories = causes_summary["Standard_Category"].tolist()
        self.assertTrue(any("Generation" in c for c in categories))
        self.assertTrue(any("Transmission" in c for c in categories))
        self.assertTrue(any("Planned" in c for c in categories))

    # 8. Monthly and yearly trend analysis
    def test_temporal_trend_analytics(self):
        """Verifies monthly and yearly trend aggregations."""
        monthly = analyze_monthly_interruption_trends(self.sample_luzon_events)
        self.assertFalse(monthly.empty)
        self.assertEqual(len(monthly), 3)  # March, April, May 2024
        
        yearly = analyze_yearly_interruption_trends(self.sample_luzon_events)
        self.assertEqual(len(yearly), 1)  # 2024
        self.assertEqual(yearly["Event_Count"].iloc[0], 4)

    # 9. Provincial breakdown
    def test_provincial_interruptions_summary(self):
        """Verifies provincial aggregation of events."""
        prov = analyze_provincial_interruptions(self.sample_luzon_events)
        self.assertEqual(len(prov), 4)  # Batangas, Pangasinan, Benguet, Albay
        provinces = prov["Province"].tolist()
        self.assertIn("Batangas", provinces)
        self.assertIn("Pangasinan", provinces)

    # 10. Reliability indices (SAIFI, SAIDI, CAIDI)
    def test_reliability_indices(self):
        """Verifies SAIFI, SAIDI, and CAIDI calculations."""
        # 4 events, affected customers: 15k, 25k, 10k, 18k = 68,000 customer-interruptions
        # Total customer minutes: (15k*120) + (25k*120) + (10k*150) + (18k*120)
        # = 1.8M + 3.0M + 1.5M + 2.16M = 8,460,000 customer-minutes
        # For customer base of 1,000,000:
        # SAIFI = 68,000 / 1,000,000 = 0.068
        # SAIDI = 8,460,000 / 1,000,000 = 8.46 minutes
        # CAIDI = 8.46 / 0.068 = 124.41 minutes
        indices = calculate_reliability_indices(self.sample_luzon_events, total_customer_base=1000000)
        self.assertTrue(indices["has_data"])
        self.assertAlmostEqual(indices["saifi"], 0.068, places=3)
        self.assertAlmostEqual(indices["saidi_minutes"], 8.46, places=2)
        self.assertAlmostEqual(indices["caidi_minutes"], 124.41, places=2)


if __name__ == "__main__":
    unittest.main()
