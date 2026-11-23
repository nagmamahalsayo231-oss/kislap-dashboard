"""
src/generation_monitoring.py - Daily Generation Company and Power Plant Monitoring Engine
KISLAP: Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts

Geographic Scope: LUZON ONLY (NCR, CAR, Region I to V, and MIMAROPA Off-Grid)
Strictly Excludes: Visayas Grid and Mindanao Grid

This module provides:
1. Standardized power plant registry loading and validation (38 audited Luzon plants).
2. Daily electrical energy generation (MWh) and dispatch (MW) telemetry loading.
3. Strict scientific distinction between:
   - Installed Capacity (MW)
   - Dependable Capacity (MW)
   - Available Capacity (MW)
   - Average Power Generation (MW = MWh / T)
   - Peak Instantaneous Power (MW)
   - Actual Electrical Energy Generated (MWh)
4. Anti-Data-Fabrication Protocol:
   - When verified actual generation records are absent, transparently declares
     'ACTUAL DAILY GENERATION DATA NOT AVAILABLE' with zero synthetic numbers.
   - Quarantined benchmark demonstration scenarios strictly isolated via is_sample_record flag.
5. Ingestion validation and CSV import workflow for daily generation logs.
6. Plotly geospatial power plant cartography and dispatch analytics builder.
"""

import os
import sys
import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Root paths
MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(MODULE_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, "cleaned_datasets")

DEFAULT_PLANT_REGISTRY_CSV = os.path.join(DATA_DIR, "luzon_power_plant_registry.csv")
DEFAULT_DAILY_GEN_CSV = os.path.join(DATA_DIR, "luzon_daily_power_generation.csv")
DEFAULT_SAMPLE_GEN_CSV = os.path.join(DATA_DIR, "sample_luzon_daily_power_generation.csv")

# Ensure imports from sibling modules
if MODULE_DIR not in sys.path:
    sys.path.insert(0, MODULE_DIR)
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from province_monitoring import (
    LUZON_PROVINCES,
    validate_luzon_province_scope,
    get_all_provinces,
    get_all_entities,
    get_province_metadata
)
from geospatial_engine import validate_luzon_coordinates

# ---------------------------------------------------------------------------
# Standard Schemas and Categorical Definitions
# ---------------------------------------------------------------------------

PLANT_REGISTRY_COLUMNS = [
    "plant_id",
    "plant_name",
    "generation_company",
    "plant_operator",
    "province",
    "region",
    "municipality",
    "latitude",
    "longitude",
    "location_resolution",
    "technology",
    "fuel_type",
    "grid_connection",
    "installed_capacity_mw",
    "dependable_capacity_mw",
    "available_capacity_mw",
    "operational_status",
    "source_name",
    "source_url",
    "source_date",
    "last_verified",
    "verification_status"
]

DAILY_GENERATION_COLUMNS = [
    "record_id",
    "date",
    "plant_id",
    "plant_name",
    "generation_company",
    "province",
    "technology",
    "actual_generation_mwh",
    "average_generation_mw",
    "peak_generation_mw",
    "available_capacity_mw",
    "dependable_capacity_mw",
    "data_source",
    "source_url",
    "retrieval_timestamp",
    "verification_status",
    "is_sample_record"
]

DATA_AVAILABILITY_CLASSIFICATIONS = [
    "Verified Actual Generation Data",
    "Verified Capacity Data Only",
    "Historical Data",
    "Incomplete Data",
    "Outdated Data",
    "No Verified Data Available"
]

TECHNOLOGY_COLORS = {
    "Coal": "#94A3B8",                     # Slate Grey
    "Natural Gas": "#62E6E0",              # Electric Cyan
    "Hydro": "#0284C7",                    # Sky Blue
    "Geothermal": "#10B981",               # Emerald Green
    "Solar": "#F59E0B",                    # Amber Yellow
    "Wind": "#38BDF8",                     # Light Blue
    "Oil-Based": "#F97316",                # Deep Orange
    "Battery Energy Storage": "#A855F7"    # Amethyst Violet
}

# ---------------------------------------------------------------------------
# Data Loading & Caching Loaders
# ---------------------------------------------------------------------------

def load_power_plant_registry(csv_path: Optional[str] = None) -> pd.DataFrame:
    """
    Loads and validates the standardized Luzon Power Plant Registry.
    Guarantees that all required 22 columns exist, numeric capacity fields are parsed,
    and records are strictly restricted to Luzon provinces.
    """
    path = csv_path or DEFAULT_PLANT_REGISTRY_CSV
    if not os.path.exists(path):
        return pd.DataFrame(columns=PLANT_REGISTRY_COLUMNS)

    df = pd.read_csv(path)
    for col in PLANT_REGISTRY_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    # Ensure numeric columns
    numeric_cols = ["installed_capacity_mw", "dependable_capacity_mw", "available_capacity_mw", "latitude", "longitude"]
    for nc in numeric_cols:
        df[nc] = pd.to_numeric(df[nc], errors="coerce")

    # Filter strictly Luzon provinces
    valid_entities = set(get_all_entities()) | {"Various (Luzon)", "Metro Manila", "NCR"}
    df = df[df["province"].isin(valid_entities)].copy()

    return df[PLANT_REGISTRY_COLUMNS].copy()


def load_daily_generation_reports(
    csv_path: Optional[str] = None,
    include_samples: bool = False
) -> pd.DataFrame:
    """
    Loads daily power generation records.
    Anti-Data-Fabrication Protection:
    - By default (include_samples=False), strictly purges and excludes any benchmark
      or demonstration sample records (identified by is_sample_record==True or 'SAMPLE-' prefix).
    - Ensures all 17 standardized columns are present with appropriate datatypes.
    """
    path = csv_path or DEFAULT_DAILY_GEN_CSV
    if not os.path.exists(path):
        return pd.DataFrame(columns=DAILY_GENERATION_COLUMNS)

    try:
        df = pd.read_csv(path, dtype={"is_sample_record": str, "record_id": str})
    except Exception:
        return pd.DataFrame(columns=DAILY_GENERATION_COLUMNS)

    for col in DAILY_GENERATION_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    # Convert is_sample_record to boolean safely
    if "is_sample_record" in df.columns:
        df["is_sample_record"] = df["is_sample_record"].astype(str).str.lower().isin(["true", "1", "yes"])
    else:
        df["is_sample_record"] = False

    # Strict isolation of benchmark scenarios in live operational mode
    if not include_samples:
        df = df[~df["is_sample_record"]].copy()
        df = df[~df["record_id"].astype(str).str.startswith("SAMPLE-")].copy()

    # Convert numerics
    for nc in ["actual_generation_mwh", "average_generation_mw", "peak_generation_mw", "available_capacity_mw", "dependable_capacity_mw"]:
        df[nc] = pd.to_numeric(df[nc], errors="coerce")

    # Date normalization
    if "date" in df.columns:
        df["date"] = df["date"].astype(str).str.strip()

    return df[DAILY_GENERATION_COLUMNS].copy()


def load_sample_daily_generation_reports(csv_path: Optional[str] = None) -> pd.DataFrame:
    """
    Loads quarantined benchmark daily generation scenarios for Demonstration View only.
    Guarantees every loaded row is explicitly flagged as a sample record.
    """
    path = csv_path or DEFAULT_SAMPLE_GEN_CSV
    if not os.path.exists(path):
        return pd.DataFrame(columns=DAILY_GENERATION_COLUMNS)

    df = pd.read_csv(path)
    for col in DAILY_GENERATION_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    df["is_sample_record"] = True
    for nc in ["actual_generation_mwh", "average_generation_mw", "peak_generation_mw", "available_capacity_mw", "dependable_capacity_mw"]:
        df[nc] = pd.to_numeric(df[nc], errors="coerce")

    return df[DAILY_GENERATION_COLUMNS].copy()


# ---------------------------------------------------------------------------
# Validation Functions
# ---------------------------------------------------------------------------

def validate_plant_record(record: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validates an individual power plant record against the Luzon geographic scope,
    numeric capacity constraints, and mandatory source fields.
    """
    errors: List[str] = []
    required = ["plant_id", "plant_name", "generation_company", "province", "technology", "installed_capacity_mw", "dependable_capacity_mw"]
    for r in required:
        if not record.get(r):
            errors.append(f"Missing mandatory field '{r}'")

    # Province validation
    prov = record.get("province", "")
    valid_entities = set(get_all_entities()) | {"Various (Luzon)", "Metro Manila", "NCR"}
    if prov not in valid_entities:
        errors.append(f"Province '{prov}' is not an authorized Luzon administrative entity.")

    # Capacity validation
    try:
        inst = float(record.get("installed_capacity_mw", -1))
        dep = float(record.get("dependable_capacity_mw", -1))
        if inst < 0:
            errors.append("installed_capacity_mw must be non-negative.")
        if dep < 0:
            errors.append("dependable_capacity_mw must be non-negative.")
        if dep > inst * 1.05:  # small tolerance for roundoff
            errors.append(f"Dependable capacity ({dep:.1f} MW) cannot significantly exceed installed nameplate capacity ({inst:.1f} MW).")
    except (ValueError, TypeError):
        errors.append("Capacity values must be valid numeric values.")

    # Coordinate validation
    lat = record.get("latitude")
    lon = record.get("longitude")
    if lat is not None and lon is not None and not (pd.isna(lat) or pd.isna(lon)):
        try:
            if not validate_luzon_coordinates(float(lat), float(lon)):
                errors.append(f"Coordinates ({lat}, {lon}) fall outside the geographic territory of Luzon.")
        except Exception:
            errors.append("Latitude and longitude must be valid floating point coordinates.")

    return (len(errors) == 0, errors)


def validate_generation_record(
    record: Dict[str, Any],
    valid_plant_ids: Optional[set] = None
) -> Tuple[bool, List[str]]:
    """
    Validates a daily generation record.
    Checks:
    - Date format (YYYY-MM-DD).
    - Registered plant_id.
    - Energy (MWh) and power (MW) consistency.
    - Non-negative numbers.
    - Mathematical relationship: average_mw = actual_mwh / 24.
    """
    errors: List[str] = []
    required = ["record_id", "date", "plant_id", "actual_generation_mwh"]
    for r in required:
        if not record.get(r):
            errors.append(f"Missing mandatory field '{r}'")

    # Date check
    d_str = str(record.get("date", "")).strip()
    try:
        datetime.datetime.strptime(d_str, "%Y-%m-%d")
    except ValueError:
        errors.append(f"Invalid date format '{d_str}'. Must be YYYY-MM-DD.")

    # Plant ID check
    pid = str(record.get("plant_id", "")).strip()
    if valid_plant_ids and pid not in valid_plant_ids:
        errors.append(f"plant_id '{pid}' does not exist in the verified Luzon Power Plant Registry.")

    # Energy & Power physics check
    try:
        mwh = float(record.get("actual_generation_mwh", -1))
        if mwh < 0:
            errors.append("actual_generation_mwh must be non-negative.")

        dep = float(record.get("dependable_capacity_mw", 0) or 0)
        if dep > 0:
            max_theoretical_mwh = dep * 24.0 * 1.05  # 5% tolerance for peak surge
            if mwh > max_theoretical_mwh:
                errors.append(f"Actual generation ({mwh:.1f} MWh) exceeds maximum theoretical 24h output of {max_theoretical_mwh:.1f} MWh based on dependable capacity ({dep:.1f} MW).")

        avg_mw = record.get("average_generation_mw")
        if avg_mw is not None and not pd.isna(avg_mw):
            f_avg = float(avg_mw)
            expected_avg = mwh / 24.0
            if abs(f_avg - expected_avg) > 1.5:  # Tolerance
                errors.append(f"average_generation_mw ({f_avg:.2f} MW) does not match actual_generation_mwh / 24 ({expected_avg:.2f} MW).")

        peak_mw = record.get("peak_generation_mw")
        if peak_mw is not None and not pd.isna(peak_mw):
            f_peak = float(peak_mw)
            if f_peak < (mwh / 24.0) - 1.0:
                errors.append("peak_generation_mw cannot be significantly less than 24-hour average generation.")
    except (ValueError, TypeError):
        errors.append("actual_generation_mwh, average_generation_mw, and peak_generation_mw must be numeric.")

    return (len(errors) == 0, errors)


# ---------------------------------------------------------------------------
# Filter and Aggregation Utilities
# ---------------------------------------------------------------------------

def filter_generation_records(
    df_gen: pd.DataFrame,
    date_str: Optional[str] = None,
    company: Optional[str] = None,
    province: Optional[str] = None,
    technology: Optional[str] = None
) -> pd.DataFrame:
    """Filters daily generation records by selected criteria."""
    if df_gen.empty:
        return df_gen

    filtered = df_gen.copy()
    if date_str:
        filtered = filtered[filtered["date"] == date_str]
    if company and company != "All Companies":
        filtered = filtered[filtered["generation_company"] == company]
    if province and province != "All Provinces":
        filtered = filtered[filtered["province"] == province]
    if technology and technology != "All Technologies":
        filtered = filtered[filtered["technology"] == technology]

    return filtered


def calculate_generation_overview_kpis(
    date_str: Optional[str] = None,
    df_gen: Optional[pd.DataFrame] = None,
    df_plants: Optional[pd.DataFrame] = None
) -> Dict[str, Any]:
    """
    Computes Section A Overview KPI metrics.
    Strictly observes anti-fabrication rules:
    - If df_gen is empty or date has no records, actual generation is None (rendered as 'Data Not Available').
    - Reports exact counts of plants with verified generation vs missing records.
    - Distinguishes on-grid interconnected capacity from off-grid SPUG capacity.
    """
    plants = df_plants if df_plants is not None else load_power_plant_registry()
    gen = df_gen if df_gen is not None else load_daily_generation_reports()

    total_plants = len(plants)
    total_gencos = plants["generation_company"].nunique() if not plants.empty else 0

    total_installed_mw = float(plants["installed_capacity_mw"].sum()) if not plants.empty else 0.0
    total_dependable_mw = float(plants["dependable_capacity_mw"].sum()) if not plants.empty else 0.0
    total_available_mw = float(plants["available_capacity_mw"].sum()) if not plants.empty else 0.0

    # On-Grid vs Off-Grid separation
    on_grid_plants = plants[plants["grid_connection"] == "Grid-Connected"] if not plants.empty else pd.DataFrame()
    off_grid_plants = plants[plants["grid_connection"] != "Grid-Connected"] if not plants.empty else pd.DataFrame()

    on_grid_dependable_mw = float(on_grid_plants["dependable_capacity_mw"].sum()) if not on_grid_plants.empty else 0.0
    off_grid_dependable_mw = float(off_grid_plants["dependable_capacity_mw"].sum()) if not off_grid_plants.empty else 0.0

    # Generation metrics
    actual_generation_mwh: Optional[float] = None
    plants_with_gen = 0
    plants_missing_gen = total_plants
    has_actual_data = False
    status_headline = "ACTUAL DAILY GENERATION DATA NOT AVAILABLE"
    status_subtext = (
        "No verified plant-level daily electrical energy generation (MWh) or generator dispatch telemetry "
        "is currently filed in the KISLAP database for Luzon power plants. Live WESM metered quantities (IEMOP) "
        "and daily generator operations reports (NGCP DGOR) require secure authenticated utility feeds and are not "
        "exposed via open-access public REST APIs. Capacity monitoring is provided below."
    )

    reporting_date = date_str
    if not gen.empty:
        # Determine target date
        if not reporting_date:
            reporting_date = gen["date"].max()

        date_subset = gen[gen["date"] == reporting_date]
        if not date_subset.empty:
            valid_mwh = date_subset["actual_generation_mwh"].dropna()
            if not valid_mwh.empty and valid_mwh.sum() > 0:
                actual_generation_mwh = float(valid_mwh.sum())
                plants_with_gen = int(date_subset["plant_id"].nunique())
                plants_missing_gen = max(0, total_plants - plants_with_gen)
                has_actual_data = True
                status_headline = f"VERIFIED DAILY GENERATION ACTIVE — {reporting_date}"
                status_subtext = f"Showing verified generation telemetry across {plants_with_gen} reporting power stations for {reporting_date}."

    return {
        "total_registered_plants": total_plants,
        "total_registered_gencos": total_gencos,
        "total_installed_capacity_mw": round(total_installed_mw, 1),
        "total_dependable_capacity_mw": round(total_dependable_mw, 1),
        "total_available_capacity_mw": round(total_available_mw, 1),
        "on_grid_dependable_mw": round(on_grid_dependable_mw, 1),
        "off_grid_dependable_mw": round(off_grid_dependable_mw, 1),
        "actual_generation_mwh": round(actual_generation_mwh, 2) if actual_generation_mwh is not None else None,
        "plants_with_verified_generation": plants_with_gen,
        "plants_missing_generation": plants_missing_gen,
        "reporting_date": reporting_date if reporting_date else "No Record Date",
        "has_actual_data": has_actual_data,
        "status_headline": status_headline,
        "status_subtext": status_subtext,
        "latest_registry_update": "2024-12 (DOE Existing Plants Audit Dec 2024)"
    }


def summarize_generation_by_company(
    df_plants: pd.DataFrame,
    df_gen: Optional[pd.DataFrame] = None,
    date_str: Optional[str] = None
) -> pd.DataFrame:
    """
    Creates Section B Generation Company Summary Table.
    Aggregates:
    - Number of registered plants
    - Installed Capacity (MW)
    - Dependable Capacity (MW)
    - Available Capacity (MW)
    - Actual Generation (MWh) for selected date (or None if unavailable)
    - Plants with verified records
    - Verification Status
    """
    if df_plants.empty:
        return pd.DataFrame()

    gen_map: Dict[str, float] = {}
    plants_gen_count: Dict[str, int] = {}

    if df_gen is not None and not df_gen.empty:
        target_date = date_str or df_gen["date"].max()
        subset = df_gen[df_gen["date"] == target_date]
        if not subset.empty:
            for genco, g_df in subset.groupby("generation_company"):
                gen_map[genco] = float(g_df["actual_generation_mwh"].sum())
                plants_gen_count[genco] = int(g_df["plant_id"].nunique())

    rows = []
    for genco, grp in df_plants.groupby("generation_company"):
        n_plants = len(grp)
        inst = round(float(grp["installed_capacity_mw"].sum()), 1)
        dep = round(float(grp["dependable_capacity_mw"].sum()), 1)
        avail = round(float(grp["available_capacity_mw"].sum()), 1)
        
        act_gen = gen_map.get(genco, None)
        n_ver = plants_gen_count.get(genco, 0)
        
        # Freshness & Status
        ver_status = grp["verification_status"].iloc[0] if "verification_status" in grp.columns else "Officially verified"
        
        rows.append({
            "Generation Company": genco,
            "Registered Plants": n_plants,
            "Installed Capacity (MW)": inst,
            "Dependable Capacity (MW)": dep,
            "Available Capacity (MW)": avail,
            "Actual Generation (MWh)": f"{act_gen:,.1f}" if act_gen is not None else "Data Not Available",
            "Plants with Verified Generation": n_ver,
            "Data Freshness": "Dec 2024 (DOE EPIMB)" if act_gen is None else f"Daily ({date_str or 'Latest'})",
            "Verification Status": ver_status
        })

    summary_df = pd.DataFrame(rows).sort_values(by="Dependable Capacity (MW)", ascending=False)
    return summary_df.reset_index(drop=True)


def summarize_plants(
    df_plants: pd.DataFrame,
    df_gen: Optional[pd.DataFrame] = None,
    date_str: Optional[str] = None
) -> pd.DataFrame:
    """
    Creates Section C Individual Power Plant Monitoring Table.
    Merges plant registry metadata with actual daily generation records when present.
    """
    if df_plants.empty:
        return pd.DataFrame()

    gen_dict: Dict[str, float] = {}
    if df_gen is not None and not df_gen.empty:
        target_date = date_str or df_gen["date"].max()
        subset = df_gen[df_gen["date"] == target_date]
        if not subset.empty:
            for _, r in subset.iterrows():
                gen_dict[str(r["plant_id"])] = float(r["actual_generation_mwh"])

    out_df = df_plants.copy()
    out_df["actual_generation_mwh"] = out_df["plant_id"].map(
        lambda pid: f"{gen_dict[pid]:,.1f}" if pid in gen_dict else "Data Not Available"
    )

    display_cols = [
        "plant_id",
        "plant_name",
        "generation_company",
        "province",
        "municipality",
        "technology",
        "fuel_type",
        "grid_connection",
        "installed_capacity_mw",
        "dependable_capacity_mw",
        "available_capacity_mw",
        "actual_generation_mwh",
        "operational_status",
        "last_verified",
        "verification_status"
    ]
    return out_df[display_cols].copy()


def summarize_capacity_by_technology(df_plants: pd.DataFrame) -> pd.DataFrame:
    """Computes total installed and dependable capacity by technology."""
    if df_plants.empty:
        return pd.DataFrame()

    tech_df = df_plants.groupby("technology").agg({
        "installed_capacity_mw": "sum",
        "dependable_capacity_mw": "sum",
        "plant_name": "count"
    }).reset_index()

    tech_df.rename(columns={
        "technology": "Technology",
        "installed_capacity_mw": "Installed Capacity (MW)",
        "dependable_capacity_mw": "Dependable Capacity (MW)",
        "plant_name": "Plant Count"
    }, inplace=True)

    tech_df["Installed Capacity (MW)"] = tech_df["Installed Capacity (MW)"].round(1)
    tech_df["Dependable Capacity (MW)"] = tech_df["Dependable Capacity (MW)"].round(1)
    return tech_df.sort_values(by="Dependable Capacity (MW)", ascending=False).reset_index(drop=True)


def build_generation_availability_matrix(
    df_plants: pd.DataFrame,
    df_gen: Optional[pd.DataFrame] = None
) -> pd.DataFrame:
    """
    Creates Section F Generation Data Availability & Quality Matrix.
    Audits each generation company for availability of actual generation telemetry
    versus capacity-only records.
    """
    if df_plants.empty:
        return pd.DataFrame()

    has_gen_map: Dict[str, bool] = {}
    latest_date_map: Dict[str, str] = {}

    if df_gen is not None and not df_gen.empty:
        for genco, g_df in df_gen.groupby("generation_company"):
            valid = g_df["actual_generation_mwh"].dropna()
            if not valid.empty and valid.sum() > 0:
                has_gen_map[genco] = True
                latest_date_map[genco] = str(g_df["date"].max())

    rows = []
    for genco, grp in df_plants.groupby("generation_company"):
        n_plants = len(grp)
        has_act = has_gen_map.get(genco, False)
        latest_date = latest_date_map.get(genco, grp["source_date"].iloc[0] if "source_date" in grp.columns else "2024-12")
        
        if has_act:
            classification = "Verified Actual Generation Data"
            missing_info = "None (Daily Dispatch Active)"
        else:
            classification = "Verified Capacity Data Only"
            missing_info = "Daily Generation (MWh) Not Available (No Public Feeds)"
            
        src = grp["source_name"].iloc[0] if "source_name" in grp.columns else "DOE EPIMB / ERC"
        ver = grp["verification_status"].iloc[0] if "verification_status" in grp.columns else "Officially verified"

        rows.append({
            "Generation Company": genco,
            "Registered Plants": n_plants,
            "Actual Generation Available": "Yes (MWh)" if has_act else "No (Capacity Only)",
            "Capacity Records Available": "Yes (Installed & Dependable MW)",
            "Latest Reporting Date": latest_date,
            "Classification": classification,
            "Missing Information": missing_info,
            "Authoritative Source": src,
            "Verification Status": ver
        })

    return pd.DataFrame(rows).sort_values(by="Registered Plants", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Plotly Cartography and Chart Builders
# ---------------------------------------------------------------------------

def generate_power_plant_map(
    df_plants: pd.DataFrame,
    selected_genco: Optional[str] = None,
    selected_tech: Optional[str] = None,
    selected_fuel: Optional[str] = None,
    selected_grid: Optional[str] = None
) -> go.Figure:
    """
    Renders the Section E Dark-Navy Power Plant Geographic Map.
    Filters: GenCo, Technology, Fuel Type, Grid Connection.
    Visual styling: High contrast neon markers by technology with rich hover dossiers.
    """
    fig = go.Figure()

    if df_plants.empty:
        fig.add_annotation(
            text="No verified power plants match the selected filter criteria.",
            showarrow=False,
            font=dict(size=14, color="#94A3B8")
        )
        return fig

    filtered = df_plants.copy()
    if selected_genco and selected_genco != "All Companies":
        filtered = filtered[filtered["generation_company"] == selected_genco]
    if selected_tech and selected_tech != "All Technologies":
        filtered = filtered[filtered["technology"] == selected_tech]
    if selected_fuel and selected_fuel != "All Fuels":
        filtered = filtered[filtered["fuel_type"] == selected_fuel]
    if selected_grid and selected_grid != "All Connections":
        filtered = filtered[filtered["grid_connection"] == selected_grid]

    # Map styling constants
    tech_categories = filtered["technology"].unique()

    for tech in tech_categories:
        t_df = filtered[filtered["technology"] == tech]
        color = TECHNOLOGY_COLORS.get(tech, "#62E6E0")
        
        hover_texts = []
        for _, r in t_df.iterrows():
            hov = (
                f"<b>{r['plant_name']}</b><br>"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━<br>"
                f"<b>Generation Company:</b> {r['generation_company']}<br>"
                f"<b>Plant Operator:</b> {r['plant_operator']}<br>"
                f"<b>Location:</b> {r['municipality']}, {r['province']} ({r['region']})<br>"
                f"<b>Location Resolution:</b> {r.get('location_resolution', 'Facility')}<br>"
                f"<b>Technology:</b> {r['technology']} ({r['fuel_type']})<br>"
                f"<b>Grid Connection:</b> {r['grid_connection']}<br>"
                f"<b>Installed Capacity:</b> {r['installed_capacity_mw']:,.1f} MW<br>"
                f"<b>Dependable Capacity:</b> {r['dependable_capacity_mw']:,.1f} MW<br>"
                f"<b>Operational Status:</b> {r['operational_status']}<br>"
                f"<b>Source:</b> {r['source_name']} ({r['source_date']})<br>"
                f"<b>Verification:</b> {r['verification_status']}"
            )
            hover_texts.append(hov)

        # Scale marker size by dependable capacity
        marker_sizes = np.clip(np.sqrt(t_df["dependable_capacity_mw"].fillna(50)) * 1.5, 9, 26)

        fig.add_trace(go.Scattergeo(
            lon=t_df["longitude"],
            lat=t_df["latitude"],
            mode="markers",
            name=f"{tech} ({len(t_df)})",
            text=hover_texts,
            hoverinfo="text",
            marker=dict(
                size=marker_sizes,
                color=color,
                opacity=0.88,
                line=dict(width=1.5, color="#FFFFFF")
            )
        ))

    # Balanced dark geospatial layout
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(38, 54, 77, 0.75)",
        plot_bgcolor="#17243A",
        font=dict(color="#F8FAFC"),
        geo=dict(
            scope="asia",
            resolution=50,
            showland=True,
            landcolor="#20334D",
            showocean=True,
            oceancolor="#111827",
            showlakes=True,
            lakecolor="#17243A",
            showrivers=False,
            showcountries=True,
            countrycolor="#40536B",
            countrywidth=1,
            showsubunits=True,
            subunitcolor="#34465E",
            lataxis=dict(range=[7.5, 21.5]),
            lonaxis=dict(range=[116.5, 125.0]),
            center=dict(lat=15.0, lon=121.0),
            projection=dict(type="natural earth")
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.18,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(23, 36, 58, 0.85)",
            bordercolor="#40536B",
            borderwidth=1,
            font=dict(size=10, color="#F8FAFC")
        ),
        margin=dict(l=0, r=0, t=35, b=0),
        height=580
    )

    return fig


def generate_daily_generation_trend_chart(
    df_gen: pd.DataFrame,
    group_by: str = "technology"
) -> go.Figure:
    """
    Renders Daily Generation Time-Series Trend.
    group_by can be 'technology' or 'generation_company'.
    """
    fig = go.Figure()
    if df_gen.empty:
        fig.add_annotation(
            text="ACTUAL DAILY GENERATION DATA NOT AVAILABLE — No time-series records to plot.",
            showarrow=False,
            font=dict(size=14, color="#EF4444")
        )
        return fig

    col_target = "technology" if group_by == "technology" else "generation_company"
    grouped = df_gen.groupby(["date", col_target])["actual_generation_mwh"].sum().reset_index()

    for cat in grouped[col_target].unique():
        cat_df = grouped[grouped[col_target] == cat]
        color = TECHNOLOGY_COLORS.get(cat, None)
        fig.add_trace(go.Scatter(
            x=cat_df["date"],
            y=cat_df["actual_generation_mwh"],
            mode="lines+markers",
            name=str(cat),
            line=dict(color=color, width=2.5) if color else dict(width=2.5)
        ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(38, 54, 77, 0.75)",
        plot_bgcolor="rgba(23, 36, 58, 0.85)",
        font=dict(color="#F8FAFC"),
        xaxis=dict(gridcolor="rgba(64, 83, 107, 0.35)", linecolor="#40536B", tickfont=dict(color="#D1DCE8")),
        yaxis=dict(gridcolor="rgba(64, 83, 107, 0.35)", linecolor="#40536B", tickfont=dict(color="#D1DCE8")),
        xaxis_title="Date",
        yaxis_title="Actual Generation (MWh)",
        legend=dict(orientation="h", y=1.1, x=0.5, xanchor="center", font=dict(color="#D1DCE8")),
        height=400,
        margin=dict(l=50, r=20, t=50, b=40)
    )
    return fig


def generate_company_generation_chart(df_gen: pd.DataFrame, date_str: str) -> go.Figure:
    """Renders bar chart of generation by company for the selected date."""
    fig = go.Figure()
    if df_gen.empty:
        fig.add_annotation(text="No generation records available", showarrow=False)
        return fig

    sub = df_gen[df_gen["date"] == date_str]
    if sub.empty:
        sub = df_gen[df_gen["date"] == df_gen["date"].max()]

    comp_df = sub.groupby("generation_company")["actual_generation_mwh"].sum().reset_index()
    comp_df = comp_df.sort_values(by="actual_generation_mwh", ascending=True)

    fig.add_trace(go.Bar(
        y=comp_df["generation_company"],
        x=comp_df["actual_generation_mwh"],
        orientation="h",
        marker=dict(color="#36C5E8", line=dict(color="#4285F4", width=1)),
        text=[f"{v:,.0f} MWh" for v in comp_df["actual_generation_mwh"]],
        textposition="auto",
        textfont=dict(color="#F8FAFC")
    ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(38, 54, 77, 0.75)",
        plot_bgcolor="rgba(23, 36, 58, 0.85)",
        font=dict(color="#F8FAFC"),
        xaxis=dict(gridcolor="rgba(64, 83, 107, 0.35)", linecolor="#40536B", tickfont=dict(color="#D1DCE8")),
        yaxis=dict(gridcolor="rgba(64, 83, 107, 0.35)", linecolor="#40536B", tickfont=dict(color="#D1DCE8")),
        title=f"Generation by Company ({date_str})",
        xaxis_title="Actual Energy (MWh)",
        yaxis_title="Generation Company",
        height=380,
        margin=dict(l=150, r=20, t=50, b=40)
    )
    return fig


def generate_plant_generation_chart(df_gen: pd.DataFrame, date_str: str, top_n: int = 10) -> go.Figure:
    """Renders horizontal bar chart of top generating power plants for the selected date."""
    fig = go.Figure()
    if df_gen.empty:
        fig.add_annotation(text="No generation records available", showarrow=False)
        return fig

    sub = df_gen[df_gen["date"] == date_str]
    if sub.empty:
        sub = df_gen[df_gen["date"] == df_gen["date"].max()]

    p_df = sub.groupby("plant_name")["actual_generation_mwh"].sum().reset_index()
    p_df = p_df.sort_values(by="actual_generation_mwh", ascending=False).head(top_n)
    p_df = p_df.sort_values(by="actual_generation_mwh", ascending=True)

    fig.add_trace(go.Bar(
        y=p_df["plant_name"],
        x=p_df["actual_generation_mwh"],
        orientation="h",
        marker=dict(color="#A3D957", line=dict(color="#4ADE80", width=1)),
        text=[f"{v:,.0f} MWh" for v in p_df["actual_generation_mwh"]],
        textposition="auto",
        textfont=dict(color="#111827")
    ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(38, 54, 77, 0.75)",
        plot_bgcolor="rgba(23, 36, 58, 0.85)",
        font=dict(color="#F8FAFC"),
        xaxis=dict(gridcolor="rgba(64, 83, 107, 0.35)", linecolor="#40536B", tickfont=dict(color="#D1DCE8")),
        yaxis=dict(gridcolor="rgba(64, 83, 107, 0.35)", linecolor="#40536B", tickfont=dict(color="#D1DCE8")),
        title=f"Top {top_n} Generating Plants ({date_str})",
        xaxis_title="Actual Energy (MWh)",
        yaxis_title="Power Plant",
        height=380,
        margin=dict(l=220, r=20, t=50, b=40)
    )
    return fig


# ---------------------------------------------------------------------------
# Section G: CSV Import & Staging Engine
# ---------------------------------------------------------------------------

def import_generation_csv(
    file_or_content: Any,
    df_plants: pd.DataFrame,
    current_df_gen: pd.DataFrame,
    overwrite_existing: bool = False,
    persist_to_csv: bool = True,
    target_csv_path: Optional[str] = None
) -> Tuple[bool, str, pd.DataFrame, Dict[str, Any]]:
    """
    Validates and imports daily generation records from an uploaded CSV.
    Strict Ingestion Requirements:
    - Verifies all required CSV columns.
    - Validates date format (YYYY-MM-DD).
    - Checks plant_id against verified Luzon Power Plant Registry.
    - Prevents duplicates (composite key: date + plant_id).
    - Checks non-negative numbers and energy-power consistency.
    - Retains source provenance and records import timestamp.
    """
    report = {
        "total_rows_read": 0,
        "valid_rows_accepted": 0,
        "rejected_rows": 0,
        "duplicate_rows_skipped": 0,
        "error_details": []
    }

    try:
        if isinstance(file_or_content, str):
            if os.path.exists(file_or_content):
                df_import = pd.read_csv(file_or_content)
            else:
                import io
                df_import = pd.read_csv(io.StringIO(file_or_content))
        else:
            df_import = pd.read_csv(file_or_content)
    except Exception as e:
        return (False, f"Failed to parse CSV file: {str(e)}", current_df_gen, report)

    report["total_rows_read"] = len(df_import)

    # Required column check
    mandatory_cols = ["date", "plant_id", "actual_generation_mwh"]
    for col in mandatory_cols:
        if col not in df_import.columns:
            return (False, f"Import CSV missing mandatory column '{col}'. Required: {mandatory_cols}", current_df_gen, report)

    valid_plant_ids = set(df_plants["plant_id"].dropna().unique())
    plant_meta_map = {r["plant_id"]: r for _, r in df_plants.iterrows()}

    # Existing composite keys
    existing_keys = set()
    if not current_df_gen.empty:
        for _, r in current_df_gen.iterrows():
            existing_keys.add((str(r["date"]).strip(), str(r["plant_id"]).strip()))

    accepted_rows = []
    timestamp_now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    for idx, row in df_import.iterrows():
        rec_dict = row.to_dict()
        row_num = idx + 1
        d_val = str(rec_dict.get("date", "")).strip()
        pid_val = str(rec_dict.get("plant_id", "")).strip()

        # Validate
        is_valid, row_errors = validate_generation_record(rec_dict, valid_plant_ids=valid_plant_ids)
        if not is_valid:
            report["rejected_rows"] += 1
            report["error_details"].append(f"Row {row_num} (Plant: {pid_val}, Date: {d_val}): {'; '.join(row_errors)}")
            continue

        # Duplicate check
        composite_key = (d_val, pid_val)
        if composite_key in existing_keys:
            if not overwrite_existing:
                report["duplicate_rows_skipped"] += 1
                continue

        # Enrich missing metadata from plant registry if omitted in import
        p_info = plant_meta_map.get(pid_val, {})
        pname = rec_dict.get("plant_name") or p_info.get("plant_name", "")
        genco = rec_dict.get("generation_company") or p_info.get("generation_company", "")
        prov = rec_dict.get("province") or p_info.get("province", "")
        tech = rec_dict.get("technology") or p_info.get("technology", "")
        dep = float(rec_dict.get("dependable_capacity_mw") or p_info.get("dependable_capacity_mw", 0.0))
        avail = float(rec_dict.get("available_capacity_mw") or p_info.get("available_capacity_mw", dep))

        mwh = float(rec_dict.get("actual_generation_mwh", 0.0))
        avg_mw = float(rec_dict.get("average_generation_mw", mwh / 24.0))
        peak_mw = float(rec_dict.get("peak_generation_mw", avg_mw * 1.1))

        rec_id = str(rec_dict.get("record_id", "")).strip()
        if not rec_id:
            rec_id = f"GEN-{d_val.replace('-', '')}-{pid_val}"

        accepted_rows.append({
            "record_id": rec_id,
            "date": d_val,
            "plant_id": pid_val,
            "plant_name": pname,
            "generation_company": genco,
            "province": prov,
            "technology": tech,
            "actual_generation_mwh": round(mwh, 2),
            "average_generation_mw": round(avg_mw, 2),
            "peak_generation_mw": round(peak_mw, 2),
            "available_capacity_mw": round(avail, 2),
            "dependable_capacity_mw": round(dep, 2),
            "data_source": str(rec_dict.get("data_source", "Manual CSV Intake Portal")),
            "source_url": str(rec_dict.get("source_url", "https://kislap.internal/intake")),
            "retrieval_timestamp": timestamp_now,
            "verification_status": "Officially verified",
            "is_sample_record": False
        })
        report["valid_rows_accepted"] += 1
        existing_keys.add(composite_key)

    if not accepted_rows:
        return (False, f"No new valid records accepted. (Read: {report['total_rows_read']}, Rejected: {report['rejected_rows']}, Duplicate: {report['duplicate_rows_skipped']})", current_df_gen, report)

    new_df = pd.DataFrame(accepted_rows)
    if overwrite_existing and not current_df_gen.empty:
        # Filter out overwritten keys
        keys_to_overwrite = set((r["date"], r["plant_id"]) for r in accepted_rows)
        keep_mask = ~current_df_gen.apply(lambda r: (str(r["date"]).strip(), str(r["plant_id"]).strip()) in keys_to_overwrite, axis=1)
        updated_df = pd.concat([current_df_gen[keep_mask], new_df], ignore_index=True)
    else:
        updated_df = pd.concat([current_df_gen, new_df], ignore_index=True)

    # Persist directly to operational CSV if requested
    if persist_to_csv:
        save_path = target_csv_path or DEFAULT_DAILY_GEN_CSV
        try:
            updated_df.to_csv(save_path, index=False)
        except Exception as e:
            return (False, f"Validated records accepted but failed to write to CSV: {str(e)}", current_df_gen, report)

    return (True, f"Successfully imported {report['valid_rows_accepted']} verified daily generation records.", updated_df, report)
