"""
scripts/test_page12_direct_scenarios.py
Directly tests Page 12 execution across 3 distinct selection scenarios:
1. Single Province Selected (Batangas)
2. Multiple Provinces Selected (Batangas, Benguet, Palawan, Metro Manila)
3. All 39 Provinces Selected
Verifies zero runtime exceptions and full data fidelity.
"""

import os
import sys
import traceback

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(workspace_dir, "src"))

import app
from province_monitoring import (
    get_all_entities,
    get_province_metadata,
    calculate_province_capacity_summary,
    get_province_regional_energy_delivery,
    get_province_weather_profile,
    evaluate_province_supply_shortage_risk,
    evaluate_province_interruption_probability,
    calculate_province_data_completeness,
    build_multi_province_comparison,
    get_province_data_availability_matrix,
    generate_province_map_figure
)

def test_page12_scenarios():
    print("=" * 80)
    print("KISLAP STEP 12.5: DIRECT PAGE 12 MANUAL QA & SCENARIO TESTING")
    print("=" * 80)

    scenarios = [
        ("Scenario 1: Single Province Focus (Batangas)", ["Batangas"]),
        ("Scenario 2: Multi-Province Cross-Section (Batangas, Benguet, Palawan, Metro Manila)",
         ["Batangas", "Benguet", "Palawan", "Metro Manila (NCR)"]),
        ("Scenario 3: All 39 Sub-National Jurisdictions Selected", get_all_entities())
    ]

    all_passed = True

    for name, selected in scenarios:
        print(f"\nTesting {name} ({len(selected)} entities)...", flush=True)
        try:
            # 1. Test Tab 1 analytics for first entity in selection
            focus_p = selected[0]
            meta = get_province_metadata(focus_p)
            cap = calculate_province_capacity_summary(focus_p)
            deliv = get_province_regional_energy_delivery(focus_p)
            wx = get_province_weather_profile(focus_p)
            risk = evaluate_province_supply_shortage_risk(focus_p)
            prob = evaluate_province_interruption_probability(focus_p)
            comp = calculate_province_data_completeness(focus_p)

            assert cap["dependable_capacity_mw"] >= 0.0
            assert comp["completeness_pct"] >= 0.0
            assert prob["is_refused"] is True
            print(f"  [Tab 1 OK] Focus: {focus_p} | Dependable: {cap['dependable_capacity_mw']} MW | Completeness: {comp['completeness_pct']}% | Refusal: Verified")

            # 2. Test Tab 2 comparison deck
            comp_df = build_multi_province_comparison(selected)
            assert len(comp_df) == len(selected)
            required_cols = [
                "Province", "Region", "Grid Type", "Peak Demand", "Actual Generation",
                "Installed Capacity (MW)", "Dependable Capacity (MW)", "Verified Interruptions",
                "Average Interruption Duration", "Temperature (°C)", "Data Completeness (%)",
                "Supply Shortage Risk", "Heuristic Risk Score", "Distribution Utility"
            ]
            for col in required_cols:
                assert col in comp_df.columns, f"Missing column {col} in comparison table"
            print(f"  [Tab 2 OK] Comparison table built: {len(comp_df)} rows x {len(comp_df.columns)} columns")

            # 3. Test Tab 3 availability matrix
            matrix_df = get_province_data_availability_matrix()
            assert len(matrix_df) == 39
            print(f"  [Tab 3 OK] Data Availability Matrix built: {len(matrix_df)} entities audited")

            # 4. Test Tab 4 Plotly Scattergeo Map
            fig_map = generate_province_map_figure(selected)
            assert len(fig_map.data) > 0
            print(f"  [Tab 4 OK] Interactive Geographic Scattergeo Map generated ({len(fig_map.data)} risk traces)")

            print(f"  🎉 {name}: PASSED with 0 exceptions.")
        except Exception as e:
            print(f"  ❌ {name} FAILED: {e}")
            traceback.print_exc()
            all_passed = False

    print("\n" + "=" * 80)
    if all_passed:
        print("ALL 3 PAGE 12 SELECTION SCENARIOS VALIDATED WITH ZERO RUNTIME EXCEPTIONS!")
    else:
        print("PAGE 12 TESTING HAD ERRORS!")
    print("=" * 80)
    return all_passed

if __name__ == "__main__":
    success = test_page12_scenarios()
    sys.exit(0 if success else 1)
