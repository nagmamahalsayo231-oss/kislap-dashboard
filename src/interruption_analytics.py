"""
src/interruption_analytics.py - Historical Power Interruption Analytics Engine for Luzon
Geographic Scope: LUZON ONLY (NCR, CAR, Region I to V, and MIMAROPA Off-Grid)
Strictly Excludes: Visayas Grid and Mindanao Grid

This module provides:
1. Standardized loading, validation, and geographic filtering of power interruption event logs.
2. Deduplication, timestamp integrity, and duration calculations.
3. Frequency, total duration, and average duration metrics.
4. Monthly and yearly trend analysis.
5. Regional and provincial summaries where location records exist.
6. Cause-based, grid-vs-distribution, and planned-vs-unplanned classifications.
7. Reliability index estimators (SAIFI, SAIDI, CAIDI) under Philippine Distribution Code standards.
8. Data completeness and reliability diagnostics handling zero-event states gracefully.
"""

import os
import sys
from typing import Dict, List, Optional, Tuple, Union, Any
import numpy as np
import pandas as pd

# Path configuration
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SRC_DIR)
CLEANED_DATA_DIR = os.path.join(ROOT_DIR, "cleaned_datasets")
DEFAULT_INTERRUPTIONS_CSV = os.path.join(CLEANED_DATA_DIR, "luzon_power_interruptions.csv")

# Standard 13-column schema required by KISLAP
REQUIRED_COLUMNS = [
    "Event_ID",
    "Start_DateTime",
    "End_DateTime",
    "Duration_Minutes",
    "Province",
    "Municipality",
    "Region",
    "Distribution_Utility",
    "Affected_Customers",
    "Interruption_Cause",
    "Grid_or_Distribution_Level",
    "Source",
    "Verification_Status"
]

VALID_LUZON_REGIONS = {
    "NCR", "CAR", "REGION I", "REGION II", "REGION III",
    "REGION IV-A", "REGION IV-B", "REGION V"
}

NON_LUZON_KEYWORDS = {
    "VISAYAS", "MINDANAO", "CEBU", "NEGROS", "PANAY", "LEYTE", "SAMAR", "BOHOL",
    "DAVAO", "CAGAYAN DE ORO", "ZAMBOANGA", "GENERAL SANTOS", "ILIGAN", "MISAMIS"
}

CAUSE_CATEGORIES = {
    "GENERATION_SUPPLY_DEFICIT": [
        "SUPPLY SHORTAGE", "GENERATOR TRIP", "RED ALERT MANUAL LOAD DROPPING",
        "UNDER-FREQUENCY LOAD SHEDDING", "UFLS", "GENERATION DEFICIT"
    ],
    "TRANSMISSION_FAULT": [
        "TRANSMISSION TRIP", "SUBSTATION FAULT", "GRID DISTURBANCE",
        "HIGH VOLTAGE LINE TRIP", "LIGHTNING STRIKE TRANSMISSION", "T-LINE FAULT"
    ],
    "DISTRIBUTION_TECHNICAL_FAULT": [
        "DISTRIBUTION FEEDER TRIP", "TRANSFORMER BLOWN", "POLE DAMAGE",
        "PRIMARY LINE FAULT", "SHORT CIRCUIT", "EQUIPMENT FAILURE"
    ],
    "WEATHER_ENVIRONMENT": [
        "TYPHOON", "SEVERE STORM", "FLOODING", "VEGETATION CONTACT",
        "FALLEN TREE", "LANDSLIDE", "HIGH WINDS"
    ],
    "PLANNED_MAINTENANCE": [
        "PLANNED MAINTENANCE", "SCHEDULED OVERHAUL", "FEEDER RECONDUCTORING",
        "POLE REPLACEMENT", "SUBSTATION MAINTENANCE"
    ],
    "THIRD_PARTY_ACCIDENT": [
        "VEHICULAR ACCIDENT", "HIT BY TRUCK", "CONSTRUCTION ACCIDENT",
        "KITE FLYING", "ILLEGAL ATTACHMENT"
    ]
}


# ==============================================================================
# 1. GEOGRAPHIC VALIDATION & INGESTION
# ==============================================================================

def validate_luzon_interruption_scope(df: pd.DataFrame) -> pd.DataFrame:
    """
    Strictly validates and filters interruption records to retain LUZON ONLY.
    Excludes Visayas, Mindanao, or unverified geographical locations.
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=REQUIRED_COLUMNS)

    clean_df = df.copy()

    # Filter by Region column if present
    if "Region" in clean_df.columns:
        # Standardize region strings
        region_upper = clean_df["Region"].astype(str).str.strip().str.upper()
        # Drop explicit Visayas / Mindanao regions (Region VI, VII, VIII, IX, X, XI, XII, XIII, BARMM)
        non_luzon_regions = {
            "REGION VI", "REGION VII", "REGION VIII", "REGION IX", "REGION X",
            "REGION XI", "REGION XII", "REGION XIII", "BARMM", "ARMM", "CARAGA"
        }
        clean_df = clean_df[~region_upper.isin(non_luzon_regions)]

    # Check for rogue non-Luzon keywords in text columns
    text_cols = clean_df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        for kw in NON_LUZON_KEYWORDS:
            mask = clean_df[col].astype(str).str.upper().str.contains(r"\b" + kw + r"\b", regex=True)
            if mask.any():
                clean_df = clean_df[~mask]

    return clean_df.reset_index(drop=True)


def load_interruption_dataset(filepath: Optional[str] = None) -> pd.DataFrame:
    """
    Loads and normalizes the standard Luzon power interruption dataset.
    If the file is missing or empty, returns an empty DataFrame with REQUIRED_COLUMNS.
    Performs timestamp parsing, duration derivation, and deduplication.
    """
    target_path = filepath or DEFAULT_INTERRUPTIONS_CSV

    if not os.path.exists(target_path):
        return pd.DataFrame(columns=REQUIRED_COLUMNS)

    try:
        df = pd.read_csv(target_path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=REQUIRED_COLUMNS)

    if df.empty:
        # Ensure all required columns are present
        for col in REQUIRED_COLUMNS:
            if col not in df.columns:
                df[col] = pd.Series(dtype="object")
        return df[REQUIRED_COLUMNS]

    # Validate geographic scope strictly
    df = validate_luzon_interruption_scope(df)

    # Parse timestamps
    for date_col in ["Start_DateTime", "End_DateTime"]:
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

    # Calculate / derive duration if missing but timestamps are valid
    if "Start_DateTime" in df.columns and "End_DateTime" in df.columns:
        valid_times = df["Start_DateTime"].notna() & df["End_DateTime"].notna()
        # Derive duration in minutes
        calculated_duration = (df.loc[valid_times, "End_DateTime"] - df.loc[valid_times, "Start_DateTime"]).dt.total_seconds() / 60.0
        
        if "Duration_Minutes" not in df.columns:
            df["Duration_Minutes"] = np.nan
            
        # Fill missing duration where calculated is valid
        mask_fill = df["Duration_Minutes"].isna() & valid_times
        df.loc[mask_fill, "Duration_Minutes"] = calculated_duration[mask_fill]

        # Invalidate negative durations (chronological integrity)
        neg_mask = df["Duration_Minutes"] < 0
        df.loc[neg_mask, "Duration_Minutes"] = np.nan

    # Deduplication
    dedup_cols = [c for c in ["Event_ID", "Start_DateTime", "Distribution_Utility", "Province"] if c in df.columns]
    if dedup_cols:
        df = df.drop_duplicates(subset=dedup_cols).reset_index(drop=True)

    # Ensure all required columns exist
    for col in REQUIRED_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    return df[REQUIRED_COLUMNS]


# ==============================================================================
# 2. DATA COMPLETENESS & RELIABILITY DIAGNOSTICS
# ==============================================================================

def check_interruption_data_completeness(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Evaluates dataset completeness, missing fields, and analytical readiness.
    Provides diagnostic metrics without treating missing data as zero occurrences.
    """
    if df is None or df.empty:
        return {
            "total_records": 0,
            "data_status": "NO_HISTORICAL_DATA",
            "has_records": False,
            "is_sufficient_for_modeling": False,
            "missing_fields": {col: 0 for col in REQUIRED_COLUMNS},
            "completeness_score_pct": 0.0,
            "diagnostic_message": (
                "No historical power interruption records are currently available in the repository. "
                "Verified event logs are awaiting ingestion from NGCP, DOE, ERC, or distribution utilities."
            )
        }

    total = len(df)
    missing_counts = {}
    for col in REQUIRED_COLUMNS:
        if col in df.columns:
            missing_counts[col] = int(df[col].isna().sum())
        else:
            missing_counts[col] = total

    # Completeness score: proportion of non-null values across essential columns
    essential_cols = ["Start_DateTime", "Duration_Minutes", "Province", "Interruption_Cause", "Grid_or_Distribution_Level"]
    valid_cells = sum(total - missing_counts.get(c, total) for c in essential_cols)
    max_cells = len(essential_cols) * total
    completeness_score = (valid_cells / max_cells * 100.0) if max_cells > 0 else 0.0

    is_sufficient = bool(total >= 100 and completeness_score >= 80.0)

    return {
        "total_records": total,
        "data_status": "VERIFIED_DATA_AVAILABLE" if is_sufficient else "PARTIAL_INSUFFICIENT_DATA",
        "has_records": True,
        "is_sufficient_for_modeling": is_sufficient,
        "missing_fields": missing_counts,
        "completeness_score_pct": round(completeness_score, 2),
        "diagnostic_message": (
            f"Dataset contains {total} historical records with {completeness_score:.1f}% completeness. "
            f"{'Sufficient for statistical modeling.' if is_sufficient else 'Insufficient records for reliable machine learning.'}"
        )
    }


# ==============================================================================
# 3. CORE SUMMARY KPIS & AGGREGATIONS
# ==============================================================================

def calculate_interruption_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Computes key summary performance indicators for power interruption events:
    - Total event frequency
    - Total interrupted duration (minutes and hours)
    - Average and median event duration
    - Total affected customers
    - Distinction between bulk grid vs distribution and planned vs unplanned.
    Handles empty/missing datasets gracefully without division-by-zero.
    """
    if df is None or df.empty:
        return {
            "has_data": False,
            "total_events": 0,
            "total_duration_minutes": 0.0,
            "total_duration_hours": 0.0,
            "average_duration_minutes": np.nan,
            "median_duration_minutes": np.nan,
            "max_duration_minutes": np.nan,
            "total_affected_customers": 0,
            "average_affected_customers": np.nan,
            "bulk_grid_events": 0,
            "distribution_events": 0,
            "planned_events": 0,
            "unplanned_events": 0,
            "status_message": "INSUFFICIENT HISTORICAL INTERRUPTION DATA IN REPOSITORY"
        }

    total_events = len(df)
    
    # Valid positive durations
    dur_series = df["Duration_Minutes"].dropna()
    valid_durations = dur_series[dur_series >= 0]
    
    tot_dur_min = float(valid_durations.sum()) if not valid_durations.empty else 0.0
    tot_dur_hrs = tot_dur_min / 60.0
    avg_dur_min = float(valid_durations.mean()) if not valid_durations.empty else np.nan
    med_dur_min = float(valid_durations.median()) if not valid_durations.empty else np.nan
    max_dur_min = float(valid_durations.max()) if not valid_durations.empty else np.nan

    # Customers
    cust_series = pd.to_numeric(df.get("Affected_Customers", pd.Series(dtype="float")), errors="coerce").dropna()
    tot_cust = int(cust_series.sum()) if not cust_series.empty else 0
    avg_cust = float(cust_series.mean()) if not cust_series.empty else np.nan

    # Grid level breakdown
    grid_col = df.get("Grid_or_Distribution_Level", pd.Series(dtype="object")).astype(str).str.upper()
    bulk_events = int(grid_col.str.contains("GRID|TRANSMISSION|GENERATION", regex=True).sum())
    dist_events = int(grid_col.str.contains("DISTRIBUTION|FEEDER", regex=True).sum())

    # Planned vs Unplanned
    cause_col = df.get("Interruption_Cause", pd.Series(dtype="object")).astype(str).str.upper()
    planned_events = int(cause_col.str.contains("PLANNED|SCHEDULED|MAINTENANCE", regex=True).sum())
    unplanned_events = total_events - planned_events

    return {
        "has_data": True,
        "total_events": total_events,
        "total_duration_minutes": round(tot_dur_min, 2),
        "total_duration_hours": round(tot_dur_hrs, 2),
        "average_duration_minutes": round(avg_dur_min, 2) if pd.notna(avg_dur_min) else np.nan,
        "median_duration_minutes": round(med_dur_min, 2) if pd.notna(med_dur_min) else np.nan,
        "max_duration_minutes": round(max_dur_min, 2) if pd.notna(max_dur_min) else np.nan,
        "total_affected_customers": tot_cust,
        "average_affected_customers": round(avg_cust, 1) if pd.notna(avg_cust) else np.nan,
        "bulk_grid_events": bulk_events,
        "distribution_events": dist_events,
        "planned_events": planned_events,
        "unplanned_events": unplanned_events,
        "status_message": f"Verified: {total_events} events recorded."
    }


# ==============================================================================
# 4. TEMPORAL TREND ANALYTICS
# ==============================================================================

def analyze_monthly_interruption_trends(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregates interruption events by Year and Month.
    Returns DataFrame with columns: [Year, Month, Year_Month, Event_Count, Total_Duration_Minutes, Avg_Duration_Minutes, Affected_Customers].
    """
    if df is None or df.empty or "Start_DateTime" not in df.columns:
        return pd.DataFrame(columns=[
            "Year", "Month", "Year_Month", "Event_Count", "Total_Duration_Minutes",
            "Avg_Duration_Minutes", "Affected_Customers"
        ])

    clean = df.dropna(subset=["Start_DateTime"]).copy()
    clean["Start_DateTime"] = pd.to_datetime(clean["Start_DateTime"], errors="coerce")
    clean = clean.dropna(subset=["Start_DateTime"])
    if clean.empty:
        return pd.DataFrame(columns=[
            "Year", "Month", "Year_Month", "Event_Count", "Total_Duration_Minutes",
            "Avg_Duration_Minutes", "Affected_Customers"
        ])

    clean["Year"] = clean["Start_DateTime"].dt.year
    clean["Month"] = clean["Start_DateTime"].dt.month
    clean["Year_Month"] = clean["Start_DateTime"].dt.strftime("%Y-%m")

    grouped = clean.groupby(["Year", "Month", "Year_Month"]).agg(
        Event_Count=("Event_ID", "count"),
        Total_Duration_Minutes=("Duration_Minutes", lambda s: float(s.dropna().sum())),
        Avg_Duration_Minutes=("Duration_Minutes", lambda s: float(s.dropna().mean()) if not s.dropna().empty else np.nan),
        Affected_Customers=("Affected_Customers", lambda s: int(pd.to_numeric(s, errors="coerce").dropna().sum()))
    ).reset_index().sort_values(["Year", "Month"])

    return grouped


def analyze_yearly_interruption_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregates interruption events by calendar year."""
    if df is None or df.empty or "Start_DateTime" not in df.columns:
        return pd.DataFrame(columns=["Year", "Event_Count", "Total_Duration_Hours", "Avg_Duration_Minutes", "Affected_Customers"])

    clean = df.dropna(subset=["Start_DateTime"]).copy()
    clean["Start_DateTime"] = pd.to_datetime(clean["Start_DateTime"], errors="coerce")
    clean = clean.dropna(subset=["Start_DateTime"])
    if clean.empty:
        return pd.DataFrame(columns=["Year", "Event_Count", "Total_Duration_Hours", "Avg_Duration_Minutes", "Affected_Customers"])

    clean["Year"] = clean["Start_DateTime"].dt.year

    grouped = clean.groupby("Year").agg(
        Event_Count=("Event_ID", "count"),
        Total_Duration_Hours=("Duration_Minutes", lambda s: float(s.dropna().sum()) / 60.0),
        Avg_Duration_Minutes=("Duration_Minutes", lambda s: float(s.dropna().mean()) if not s.dropna().empty else np.nan),
        Affected_Customers=("Affected_Customers", lambda s: int(pd.to_numeric(s, errors="coerce").dropna().sum()))
    ).reset_index().sort_values("Year")

    return grouped


# ==============================================================================
# 5. GEOGRAPHICAL & CAUSE-BASED BREAKDOWN
# ==============================================================================

def analyze_provincial_interruptions(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregates interruptions by Region and Province within Luzon."""
    if df is None or df.empty:
        return pd.DataFrame(columns=["Region", "Province", "Event_Count", "Total_Duration_Minutes", "Avg_Duration_Minutes", "Affected_Customers"])

    clean = df.dropna(subset=["Province"]).copy()
    if clean.empty:
        return pd.DataFrame(columns=["Region", "Province", "Event_Count", "Total_Duration_Minutes", "Avg_Duration_Minutes", "Affected_Customers"])

    grouped = clean.groupby(["Region", "Province"]).agg(
        Event_Count=("Event_ID", "count"),
        Total_Duration_Minutes=("Duration_Minutes", lambda s: float(s.dropna().sum())),
        Avg_Duration_Minutes=("Duration_Minutes", lambda s: float(s.dropna().mean()) if not s.dropna().empty else np.nan),
        Affected_Customers=("Affected_Customers", lambda s: int(pd.to_numeric(s, errors="coerce").dropna().sum()))
    ).reset_index().sort_values("Event_Count", ascending=False)

    return grouped


def classify_interruption_causes(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardizes interruption causes into standardized power systems categories:
    - Generation / Supply Deficit
    - Transmission Fault
    - Distribution Local Fault
    - Severe Weather / Typhoon
    - Planned Preventive Maintenance
    - Third-Party / External Accident
    - Other / Unclassified
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=["Standard_Category", "Event_Count", "Percent_Share", "Total_Duration_Minutes"])

    causes = df["Interruption_Cause"].fillna("Unknown").astype(str).str.strip()
    
    def map_cause(cause_str: str) -> str:
        cu = cause_str.upper()
        for cat, kw_list in CAUSE_CATEGORIES.items():
            if any(kw in cu for kw in kw_list):
                return cat.replace("_", " ").title()
        return "Other / Unclassified"

    df_mapped = df.copy()
    df_mapped["Standard_Category"] = causes.apply(map_cause)

    grouped = df_mapped.groupby("Standard_Category").agg(
        Event_Count=("Event_ID", "count"),
        Total_Duration_Minutes=("Duration_Minutes", lambda s: float(s.dropna().sum()))
    ).reset_index()

    total_events = grouped["Event_Count"].sum()
    grouped["Percent_Share"] = (grouped["Event_Count"] / total_events * 100.0) if total_events > 0 else 0.0
    grouped = grouped.sort_values("Event_Count", ascending=False)

    return grouped


# ==============================================================================
# 6. RELIABILITY INDICES (SAIFI, SAIDI, CAIDI)
# ==============================================================================

def calculate_reliability_indices(
    df: pd.DataFrame,
    total_customer_base: Optional[int] = None
) -> Dict[str, Any]:
    """
    Computes standard utility and grid reliability metrics under ERC / Philippine Distribution Code standards:
    - SAIFI (System Average Interruption Frequency Index) = Sum(Customer-interruptions) / Total Customers
    - SAIDI (System Average Interruption Duration Index) = Sum(Customer-interruption minutes) / Total Customers
    - CAIDI (Customer Average Interruption Duration Index) = SAIDI / SAIFI = Average restoration time per interrupted customer
    
    If total_customer_base is not provided, defaults to benchmark Luzon consumer count (~12,500,000 customers).
    """
    # Benchmark Luzon customer count (ERC/DOE 2024 distribution customers ~12.5M across Meralco + Electric Coops)
    DEFAULT_LUZON_CUSTOMERS = 12500000
    n_t = total_customer_base or DEFAULT_LUZON_CUSTOMERS

    if df is None or df.empty:
        return {
            "has_data": False,
            "saifi": np.nan,
            "saidi_minutes": np.nan,
            "saidi_hours": np.nan,
            "caidi_minutes": np.nan,
            "customer_base_used": n_t,
            "status": "INSUFFICIENT DATA TO COMPUTE SAIFI / SAIDI"
        }

    clean = df.dropna(subset=["Affected_Customers", "Duration_Minutes"]).copy()
    clean["Affected_Customers"] = pd.to_numeric(clean["Affected_Customers"], errors="coerce").fillna(0)
    clean["Duration_Minutes"] = pd.to_numeric(clean["Duration_Minutes"], errors="coerce").fillna(0)

    total_customer_interruptions = clean["Affected_Customers"].sum()
    total_customer_minutes = (clean["Affected_Customers"] * clean["Duration_Minutes"]).sum()

    if n_t <= 0:
        return {
            "has_data": False,
            "saifi": np.nan,
            "saidi_minutes": np.nan,
            "saidi_hours": np.nan,
            "caidi_minutes": np.nan,
            "status": "INVALID CUSTOMER BASE"
        }

    saifi = total_customer_interruptions / n_t
    saidi_min = total_customer_minutes / n_t
    saidi_hrs = saidi_min / 60.0
    caidi_min = (saidi_min / saifi) if saifi > 0 else np.nan

    return {
        "has_data": True,
        "saifi": round(float(saifi), 4),
        "saidi_minutes": round(float(saidi_min), 2),
        "saidi_hours": round(float(saidi_hrs), 4),
        "caidi_minutes": round(float(caidi_min), 2) if pd.notna(caidi_min) else np.nan,
        "total_customer_interruptions": int(total_customer_interruptions),
        "total_customer_minutes": round(float(total_customer_minutes), 1),
        "customer_base_used": int(n_t),
        "status": "COMPUTED"
    }
