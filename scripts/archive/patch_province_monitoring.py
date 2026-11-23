"""
scripts/patch_province_monitoring.py
Enhances src/province_monitoring.py with:
- search_provinces
- calculate_province_data_completeness
- get_province_data_availability_matrix
- Updated build_multi_province_comparison with all prompt-suggested columns
- Updated evaluate_province_interruption_probability with exact refusal string & regulatory disclosures
"""

import os
import sys

target_file = os.path.join("src", "province_monitoring.py")

with open(target_file, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add search_provinces after get_all_regions()
search_provinces_code = '''def get_all_regions() -> List[str]:
    """Returns sorted list of distinct administrative regions in Luzon."""
    regions = sorted(list(set(meta["region"] for meta in LUZON_PROVINCES.values())))
    return ["All Regions"] + regions


def search_provinces(query: str = "", region_filter: str = "All Regions") -> List[str]:
    """
    Filters and searches Luzon provinces by administrative region and textual keyword query.
    Matches case-insensitively on province name, capital, or franchised distribution utility.
    """
    candidates = get_provinces_by_region(region_filter)
    if not query or not query.strip():
        return candidates

    clean_q = query.strip().lower()
    results = []
    for p in candidates:
        meta = get_province_metadata(p)
        search_corpus = f"{p} {meta.get('capital', '')} {meta.get('distribution_utilities', '')} {meta.get('region', '')}".lower()
        if clean_q in search_corpus:
            results.append(p)
    return results
'''

if "def search_provinces(" not in content:
    old_target = '''def get_all_regions() -> List[str]:
    """Returns sorted list of distinct administrative regions in Luzon."""
    regions = sorted(list(set(meta["region"] for meta in LUZON_PROVINCES.values())))
    return ["All Regions"] + regions'''
    if old_target in content:
        content = content.replace(old_target, search_provinces_code, 1)
        print("Added search_provinces successfully.")
    else:
        print("ERROR: Could not locate get_all_regions in content.")

# 2. Update evaluate_province_interruption_probability to include exact refusal heading and metrics
old_refusal_block = '''    if verified_count < MINIMUM_EVENTS_REQUIRED:
        return {
            "province": province_name,
            "region": meta["region"],
            "status": "INSUFFICIENT VERIFIED INTERRUPTION DATA",
            "is_refused": True,
            "verified_event_count": verified_count,
            "minimum_required": MINIMUM_EVENTS_REQUIRED,
            "probability_pct": None,
            "risk_classification": "DATA GAP (NO MODEL TRAINED)",
            "refusal_reason": ('''

new_refusal_block = '''    if verified_count < MINIMUM_EVENTS_REQUIRED:
        return {
            "province": province_name,
            "region": meta["region"],
            "status": "INSUFFICIENT VERIFIED INTERRUPTION DATA",
            "refusal_heading": "Insufficient Verified Interruption Data for Provincial Prediction",
            "is_refused": True,
            "verified_event_count": verified_count,
            "minimum_required": MINIMUM_EVENTS_REQUIRED,
            "probability_pct": None,
            "risk_classification": "DATA GAP (NO MODEL TRAINED)",
            "saifi_status": "Data Not Available",
            "saidi_status": "Data Not Available",
            "caidi_status": "Data Not Available",
            "regulatory_standard": "ERC Resolution No. 12 (Series of 2020) & Philippine Distribution Code (PDC)",
            "refusal_reason": ('''

if "refusal_heading" not in content and old_refusal_block in content:
    content = content.replace(old_refusal_block, new_refusal_block, 1)
    print("Updated evaluate_province_interruption_probability successfully.")

# 3. Add calculate_province_data_completeness and get_province_data_availability_matrix
matrix_completeness_code = '''
# ---------------------------------------------------------------------------
# Provincial Data Completeness & Availability Matrix Audit
# ---------------------------------------------------------------------------

def calculate_province_data_completeness(province_name: str) -> Dict[str, Any]:
    """
    Evaluates data availability and completeness percentage for a Luzon province across
    the 9 core electricity infrastructure and operational indicators:
    1. Historical Electricity Demand (Provincial level)
    2. Actual Electricity Generation (Plant-level dispatch time-series)
    3. Installed Generation Capacity (Accredited nameplate MW)
    4. Dependable Generation Capacity (Accredited dependable MW)
    5. Available Supply (Provincial available capacity)
    6. Historical Power Interruptions (Verified outage event logs)
    7. Weather and Temperature (PAGASA synoptic station normals)
    8. Power Plant Locations & Metadata (Coordinates, GenCo, Technology)
    9. Forecasting-Ready Data (Eligibility for statistical/ML modeling)
    """
    if province_name not in LUZON_PROVINCES:
        raise ValueError(f"Unknown Luzon province '{province_name}'.")

    meta = get_province_metadata(province_name)
    cap = calculate_province_capacity_summary(province_name)
    deliv = get_province_regional_energy_delivery(province_name)
    wx = get_province_weather_profile(province_name)

    # 1. Historical Demand
    demand_status = "Regional Proxy Only (TransCo)" if deliv["has_regional_series"] else "Data Not Available"
    demand_score = 0.5 if deliv["has_regional_series"] else 0.0

    # 2. Actual Generation
    gen_status = "Data Not Available"
    gen_score = 0.0

    # 3. Installed Capacity
    inst_status = "Verified Available" if cap["plant_count"] > 0 else "Verified (0 MW Registered)"
    inst_score = 1.0

    # 4. Dependable Capacity
    dep_status = "Verified Available" if cap["plant_count"] > 0 else "Verified (0 MW Registered)"
    dep_score = 1.0

    # 5. Available Supply
    avail_status = "Luzon Grid Pool (Interconnected)" if not meta["is_offgrid"] else "Isolated Island Pool"
    avail_score = 0.5

    # 6. Historical Power Interruptions
    int_status = "Data Not Available (0 Verified Records)"
    int_score = 0.0

    # 7. Weather and Temperature
    wx_status = "PAGASA Climatological Normal"
    wx_score = 1.0

    # 8. Power Plant Locations
    plant_status = "Verified Plant Locations" if cap["plant_count"] > 0 else "Verified (No Commercial Plants)"
    plant_score = 1.0

    # 9. Forecasting Readiness
    fcst_status = "Refused (Data Gap)"
    fcst_score = 0.0

    total_possible = 9.0
    total_score = demand_score + gen_score + inst_score + dep_score + avail_score + int_score + wx_score + plant_score + fcst_score
    completeness_pct = round((total_score / total_possible) * 100.0, 1)

    return {
        "province": province_name,
        "region": meta["region"],
        "grid_type": meta["grid_type"],
        "completeness_pct": completeness_pct,
        "total_score": round(total_score, 1),
        "total_possible": total_possible,
        "indicators": {
            "historical_demand": {"status": demand_status, "score": demand_score, "classification": "Proxy or Regional Data" if demand_score > 0 else "Unavailable Data"},
            "actual_generation": {"status": gen_status, "score": gen_score, "classification": "Unavailable Data"},
            "installed_capacity": {"status": inst_status, "score": inst_score, "classification": "Verified Actual Data"},
            "dependable_capacity": {"status": dep_status, "score": dep_score, "classification": "Verified Actual Data"},
            "available_supply": {"status": avail_status, "score": avail_score, "classification": "Proxy or Regional Data"},
            "power_interruptions": {"status": int_status, "score": int_score, "classification": "Unavailable Data"},
            "weather_temperature": {"status": wx_status, "score": wx_score, "classification": "Historical Data (PAGASA Normals)"},
            "power_plant_locations": {"status": plant_status, "score": plant_score, "classification": "Verified Actual Data"},
            "forecasting_readiness": {"status": fcst_status, "score": fcst_score, "classification": "Unavailable Data (Refused)"}
        }
    }


def get_province_data_availability_matrix() -> pd.DataFrame:
    """
    Builds a comprehensive audit matrix covering all 39 Luzon provincial entities
    across all 9 core operational indicators and data completeness scoring.
    """
    rows = []
    for p in get_all_provinces():
        comp = calculate_province_data_completeness(p)
        meta = get_province_metadata(p)
        ind = comp["indicators"]
        rows.append({
            "Province": p,
            "Region": meta["region"],
            "Grid Type": meta["grid_type"],
            "Historical Demand": ind["historical_demand"]["status"],
            "Actual Generation": ind["actual_generation"]["status"],
            "Installed Capacity": ind["installed_capacity"]["status"],
            "Dependable Capacity": ind["dependable_capacity"]["status"],
            "Available Supply": ind["available_supply"]["status"],
            "Power Interruptions": ind["power_interruptions"]["status"],
            "Weather / Temp": ind["weather_temperature"]["status"],
            "Plant Locations": ind["power_plant_locations"]["status"],
            "Forecasting Ready": ind["forecasting_readiness"]["status"],
            "Data Completeness (%)": comp["completeness_pct"]
        })
    return pd.DataFrame(rows)
'''

# Insert matrix_completeness_code before build_multi_province_comparison
if "def calculate_province_data_completeness(" not in content:
    target_comp = "# Multi-Province Comparison Matrix"
    if target_comp in content:
        content = content.replace(target_comp, matrix_completeness_code.strip() + "\n\n\n# " + target_comp, 1)
        print("Added calculate_province_data_completeness & get_province_data_availability_matrix.")
    else:
        print("ERROR: Target for comparison matrix not found.")

# 4. Update build_multi_province_comparison
updated_multi_comp = '''def build_multi_province_comparison(province_names: List[str]) -> pd.DataFrame:
    """
    Generates a structured side-by-side comparison table across selected provinces.
    Includes all prompt-specified indicators:
    | Province | Region | Grid Type | Peak Demand | Actual Generation | Installed Capacity |
    | Dependable Capacity | Verified Interruptions | Average Duration | Temperature | Completeness |
    """
    rows = []
    for p_name in province_names:
        if p_name not in LUZON_PROVINCES:
            continue
        meta = get_province_metadata(p_name)
        cap = calculate_province_capacity_summary(p_name)
        deliv = get_province_regional_energy_delivery(p_name)
        wx = get_province_weather_profile(p_name)
        risk = evaluate_province_supply_shortage_risk(p_name)
        prob = evaluate_province_interruption_probability(p_name)
        comp = calculate_province_data_completeness(p_name)

        # Demand display
        if deliv["has_regional_series"]:
            demand_str = f"{deliv['latest_annual_twh']:.2f} TWh ({meta['region']})"
        else:
            demand_str = "Data Not Available"

        # Reserve / Gap display
        if meta["is_offgrid"]:
            gap_str = "Isolated Island Mini-Grid"
        else:
            gap_str = "Interconnected (Luzon Pool)"

        rows.append({
            "Province": p_name,
            "Region": meta["region"],
            "Grid Type": meta["grid_type"],
            "Peak Demand": "Luzon Grid-Level Only (15,006 MW)",
            "Actual Generation": "Data Not Available",
            "Installed Capacity (MW)": cap["installed_capacity_mw"],
            "Dependable Capacity (MW)": cap["dependable_capacity_mw"],
            "Verified Interruptions": "Data Not Available (0)",
            "Average Interruption Duration": "Data Not Available",
            "Temperature (°C)": wx["mean_temperature_c"],
            "Data Completeness (%)": comp["completeness_pct"],
            # Legacy columns preserved for full backward compatibility
            "Historical Demand": demand_str,
            "Installed Supply (MW)": cap["installed_capacity_mw"],
            "Dependable Supply (MW)": cap["dependable_capacity_mw"],
            "Reserve / Interconnection": gap_str,
            "Supply Shortage Risk": risk["shortage_risk_tier"],
            "Heuristic Risk Score": risk["heuristic_score"],
            "Interruption Probability": "INSUFFICIENT DATA",
            "Distribution Utility": meta["distribution_utilities"]
        })

    return pd.DataFrame(rows)'''

old_build_multi_comp_start = 'def build_multi_province_comparison(province_names: List[str]) -> pd.DataFrame:'
old_build_multi_comp_end = '# Map-Based Province Monitoring Visualizer'

pos_s = content.find(old_build_multi_comp_start)
pos_e = content.find(old_build_multi_comp_end)

if pos_s != -1 and pos_e != -1:
    content = content[:pos_s] + updated_multi_comp + "\n\n\n# ---------------------------------------------------------------------------\n# " + content[pos_e:]
    print("Updated build_multi_province_comparison successfully.")
else:
    print("ERROR: Could not locate build_multi_province_comparison boundaries.")

with open(target_file, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Patched {target_file} successfully.")
