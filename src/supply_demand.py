"""
src/supply_demand.py
KISLAP Supply-Demand Analysis Engine (Luzon Electricity Grid)

Provides empirical analysis of electricity supply (Installed and Dependable Capacity)
and demand (Hourly and Peak Demand) for the Luzon grid, Philippines.

Key Metrics & Principles:
- Operating Reserve (MW) = Dependable Capacity - Peak Demand
- Reserve Margin (%) = ((Dependable Capacity - Peak Demand) / Peak Demand) * 100
- Clearly distinguishes Installed Capacity (nameplate) from Dependable Capacity (actual reliable output).
- Strictly enforces Luzon geographic boundaries (NCR, CAR, Regions I-V, MIMAROPA off-grid).
- Incompatible time horizons and missing historical data are explicitly handled.
- Annual dependable capacity is strictly labeled as an annual macro benchmark, NOT real-time available dispatch.
"""

from typing import Dict, List, Optional, Tuple, Union
import os
import sys
import numpy as np
import pandas as pd

# Ensure src is in search path
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SRC_DIR)
if SRC_DIR not in sys.path:
    sys.path.append(SRC_DIR)

try:
    from pipeline import (
        load_generation_capacity,
        load_system_peak,
        load_hourly_demand,
        load_regional_energy_delivery,
    )
except ImportError:
    from src.pipeline import (
        load_generation_capacity,
        load_system_peak,
        load_hourly_demand,
        load_regional_energy_delivery,
    )


# ---------------------------------------------------------------------------
# Geographic Scope & Validation Helpers
# ---------------------------------------------------------------------------

VALID_LUZON_GRID_NAMES = {"LUZON", "Luzon"}

def validate_luzon_scope(
    df: pd.DataFrame,
    grid_col: str = "Grid",
    entity_col: Optional[str] = None,
    raise_on_invalid: bool = False
) -> pd.DataFrame:
    """
    Verifies and enforces that a DataFrame contains ONLY Luzon records.
    Filters out any records from Visayas, Mindanao, or undefined regions.

    Parameters:
    -----------
    df : pd.DataFrame
        Input DataFrame to validate.
    grid_col : str
        Name of the grid column (defaults to 'Grid').
    entity_col : Optional[str]
        Optional name of the regional entity column.
    raise_on_invalid : bool
        If True, raises ValueError if non-Luzon records are detected.
        If False, filters out non-Luzon rows and returns the cleaned subset.

    Returns:
    --------
    pd.DataFrame: Validated DataFrame containing strictly Luzon observations.
    """
    if df is None or df.empty:
        return df

    filtered_df = df.copy()

    if grid_col in filtered_df.columns:
        invalid_mask = ~filtered_df[grid_col].astype(str).str.upper().isin({"LUZON"})
        if invalid_mask.any():
            invalid_records = filtered_df.loc[invalid_mask, grid_col].unique().tolist()
            if raise_on_invalid:
                raise ValueError(
                    f"Geographic scope violation: non-Luzon grid records detected: {invalid_records}. "
                    f"KISLAP requires LUZON ONLY."
                )
            filtered_df = filtered_df.loc[~invalid_mask].copy()

    if entity_col and entity_col in filtered_df.columns:
        # Known non-Luzon keywords
        non_luzon_keywords = ["VISAYAS", "MINDANAO", "CEBU", "PANAY", "LEYTE", "NEGROS", "DAVAO"]
        pattern = "|".join(non_luzon_keywords)
        invalid_mask = filtered_df[entity_col].astype(str).str.upper().str.contains(pattern)
        if invalid_mask.any():
            invalid_entities = filtered_df.loc[invalid_mask, entity_col].unique().tolist()
            if raise_on_invalid:
                raise ValueError(
                    f"Geographic scope violation: non-Luzon regional entities detected: {invalid_entities}."
                )
            filtered_df = filtered_df.loc[~invalid_mask].copy()

    return filtered_df


# ---------------------------------------------------------------------------
# Core Analytical Formulas
# ---------------------------------------------------------------------------

def calculate_operating_reserve(
    capacity_mw: Union[float, int, np.number, None],
    demand_mw: Union[float, int, np.number, None]
) -> float:
    """
    Calculates the Operating Reserve (MW) for comparable supply and demand observations.

    Formula:
        Operating Reserve (MW) = Capacity (MW) - Demand (MW)

    Parameters:
    -----------
    capacity_mw : float or None
        Available or dependable capacity in Megawatts.
    demand_mw : float or None
        Observed electricity demand or peak load in Megawatts.

    Returns:
    --------
    float: Calculated operating reserve in MW, or np.nan if inputs are missing/invalid.
    """
    if capacity_mw is None or demand_mw is None:
        return np.nan
    try:
        c = float(capacity_mw)
        d = float(demand_mw)
        if np.isnan(c) or np.isnan(d):
            return np.nan
        return c - d
    except (ValueError, TypeError):
        return np.nan


def calculate_reserve_margin(
    dependable_capacity_mw: Union[float, int, np.number, None],
    peak_demand_mw: Union[float, int, np.number, None]
) -> float:
    """
    Calculates the Reserve Margin (%) relative to peak demand.

    Formula:
        Reserve Margin (%) = ((Dependable Capacity - Peak Demand) / Peak Demand) * 100

    CRITICAL ENGINEERING PRINCIPLE:
    Dependable Capacity MUST be used, NOT Installed Capacity, because
    nameplate installed capacity does not reflect actual output deratings,
    ambient temperature limits, or fuel constraints.

    Parameters:
    -----------
    dependable_capacity_mw : float or None
        Dependable capacity in Megawatts.
    peak_demand_mw : float or None
        Peak electricity demand in Megawatts.

    Returns:
    --------
    float: Reserve margin as a percentage, or np.nan if inputs are missing, invalid, or non-positive.
    """
    if dependable_capacity_mw is None or peak_demand_mw is None:
        return np.nan
    try:
        cap = float(dependable_capacity_mw)
        peak = float(peak_demand_mw)
        if np.isnan(cap) or np.isnan(peak):
            return np.nan
        if peak <= 0:
            return np.nan
        return ((cap - peak) / peak) * 100.0
    except (ValueError, TypeError):
        return np.nan


# ---------------------------------------------------------------------------
# Generation Capacity Processing
# ---------------------------------------------------------------------------

def load_and_process_capacity(
    grid_connection: str = "On-Grid",
    capacity_type: Optional[str] = None
) -> pd.DataFrame:
    """
    Loads and standardizes the Luzon generation capacity dataset (2003-2025).

    Parameters:
    -----------
    grid_connection : str
        Grid connection category: 'On-Grid' (default), 'Off-Grid' (MIMAROPA),
        or 'On+Off Grid Total'.
    capacity_type : Optional[str]
        'Installed Capacity', 'Dependable Capacity', or None (returns both).

    Returns:
    --------
    pd.DataFrame: Cleaned and filtered capacity records for Luzon.
    """
    df = load_generation_capacity()
    df = validate_luzon_scope(df, grid_col="Grid")

    if grid_connection:
        df = df[df["Grid_Connection"].str.strip().str.upper() == grid_connection.strip().upper()].copy()

    if capacity_type:
        df = df[df["Capacity_Type"].str.strip().str.upper() == capacity_type.strip().upper()].copy()

    return df.reset_index(drop=True)


def get_total_capacity_time_series(grid_connection: str = "On-Grid") -> pd.DataFrame:
    """
    Extracts annual total Installed vs Dependable capacity for Luzon (2003-2025).
    Computes capacity deratings and dependable-to-installed ratios.

    Parameters:
    -----------
    grid_connection : str
        'On-Grid' (default), 'Off-Grid', or 'On+Off Grid Total'.

    Returns:
    --------
    pd.DataFrame: Table with columns:
        ['Year', 'Grid_Connection', 'Installed_Capacity_MW', 'Dependable_Capacity_MW',
         'Derating_MW', 'Dependable_Ratio_Pct']
    """
    raw_df = load_and_process_capacity(grid_connection=grid_connection)
    totals_df = raw_df[raw_df["Technology"] == "Total Capacity"].copy()

    pivoted = totals_df.pivot(
        index=["Year", "Grid_Connection"],
        columns="Capacity_Type",
        values="Capacity_MW"
    ).reset_index()

    # Rename columns for clarity
    pivoted = pivoted.rename(
        columns={
            "Installed Capacity": "Installed_Capacity_MW",
            "Dependable Capacity": "Dependable_Capacity_MW"
        }
    )

    pivoted["Derating_MW"] = pivoted["Installed_Capacity_MW"] - pivoted["Dependable_Capacity_MW"]
    pivoted["Dependable_Ratio_Pct"] = (
        pivoted["Dependable_Capacity_MW"] / pivoted["Installed_Capacity_MW"]
    ) * 100.0

    pivoted = pivoted.sort_values("Year")
    return pivoted.reset_index(drop=True)


def get_capacity_by_technology(
    year: Optional[int] = None,
    capacity_type: str = "Dependable Capacity",
    grid_connection: str = "On-Grid",
    include_subtotals: bool = False
) -> pd.DataFrame:
    """
    Extracts capacity distribution across fuel technologies for a specific year or all years.

    Parameters:
    -----------
    year : Optional[int]
        Specific year (2003-2025). If None, returns all years.
    capacity_type : str
        'Dependable Capacity' (default) or 'Installed Capacity'.
    grid_connection : str
        'On-Grid' (default), 'Off-Grid', or 'On+Off Grid Total'.
    include_subtotals : bool
        If False (default), filters out 'Total Capacity' and 'Renewable Energy (RE)'
        to prevent double counting of individual RE fuels.

    Returns:
    --------
    pd.DataFrame: Table with columns ['Year', 'Technology', 'Capacity_Type', 'Capacity_MW', 'Share_Pct']
    """
    df = load_and_process_capacity(grid_connection=grid_connection, capacity_type=capacity_type)

    if not include_subtotals:
        subtotal_labels = {"TOTAL CAPACITY", "RENEWABLE ENERGY (RE)"}
        df = df[~df["Technology"].str.strip().str.upper().isin(subtotal_labels)].copy()

    if year is not None:
        df = df[df["Year"] == year].copy()

    # Calculate percentage share within each year and capacity type
    df["Share_Pct"] = df.groupby(["Year", "Capacity_Type"])["Capacity_MW"].transform(
        lambda s: (s / s.sum()) * 100.0 if s.sum() > 0 else 0.0
    )

    return df[["Year", "Grid_Connection", "Capacity_Type", "Technology", "Capacity_MW", "Share_Pct"]].reset_index(drop=True)


# ---------------------------------------------------------------------------
# Demand Analysis & Historical Peak Identification
# ---------------------------------------------------------------------------

def get_historical_peak_demand(
    granularity: str = "annual",
    source: str = "system_peak"
) -> pd.DataFrame:
    """
    Retrieves historical peak demand observations for Luzon.

    Parameters:
    -----------
    granularity : str
        'annual' (2008-2026) or 'monthly' (2008-2026).
    source : str
        'system_peak' (official coincident peaks from NGCP/DOE) or
        'hourly_demand' (computed from hourly load records, available 2013-2025).

    Returns:
    --------
    pd.DataFrame: Peak demand observations with timestamps and growth metrics.
    """
    if source == "system_peak":
        df = load_system_peak(granularity=granularity)
        df = validate_luzon_scope(df, grid_col="Grid")
        return df.copy()

    elif source == "hourly_demand":
        hourly_df = load_hourly_demand(format="long")
        hourly_df = validate_luzon_scope(hourly_df, grid_col="Grid")

        if granularity == "annual":
            idx = hourly_df.groupby("Year")["Demand_MW"].idxmax()
            peaks = hourly_df.loc[idx, ["Year", "Demand_MW", "Date", "Hour"]].copy()
            peaks = peaks.rename(columns={"Demand_MW": "Annual_Peak_Demand_MW"})
            peaks = peaks.sort_values("Year")
            return peaks.reset_index(drop=True)

        elif granularity == "monthly":
            idx = hourly_df.groupby(["Year", "Month"])["Demand_MW"].idxmax()
            peaks = hourly_df.loc[idx, ["Year", "Month", "Demand_MW", "Date", "Hour"]].copy()
            peaks = peaks.rename(columns={"Demand_MW": "Monthly_Peak_Demand_MW"})
            peaks = peaks.sort_values(["Year", "Month"])
            return peaks.reset_index(drop=True)

        else:
            raise ValueError(f"Unsupported granularity: {granularity}. Choose 'annual' or 'monthly'.")
    else:
        raise ValueError(f"Unsupported source: {source}. Choose 'system_peak' or 'hourly_demand'.")


def analyze_historical_demand(granularity: str = "hourly") -> Dict[str, Union[pd.DataFrame, Dict]]:
    """
    Analyzes historical Luzon electricity demand patterns.

    Parameters:
    -----------
    granularity : str
        'hourly' (2013-2025) or 'monthly' (2013-2025).

    Returns:
    --------
    dict containing:
        - 'summary_statistics': Descriptive metrics (mean, median, min, max, std, skewness, kurtosis).
        - 'diurnal_profile': Average, min, and max load for each hour of the day (1-24).
        - 'annual_metrics': Annual energy (MWh), base load (MW), peak load (MW), load factor (%).
    """
    if granularity == "hourly":
        df = load_hourly_demand(format="long")
        df = validate_luzon_scope(df, grid_col="Grid")

        # 1. Summary Statistics
        series = df["Demand_MW"].dropna()
        q25, q75 = np.percentile(series, [25, 75])
        summary_stats = {
            "record_count": int(len(series)),
            "min_mw": float(series.min()),
            "mean_mw": float(series.mean()),
            "median_mw": float(series.median()),
            "max_mw": float(series.max()),
            "std_mw": float(series.std()),
            "variance_mw2": float(series.var()),
            "iqr_mw": float(q75 - q25),
            "skewness": float(series.skew()),
            "kurtosis": float(series.kurtosis()),
            "date_range_start": str(df["Date"].min()),
            "date_range_end": str(df["Date"].max())
        }

        # 2. Diurnal 24-hour Profile
        diurnal = df.groupby("Hour")["Demand_MW"].agg(
            Mean_MW="mean",
            Median_MW="median",
            Min_MW="min",
            Max_MW="max",
            Std_MW="std"
        ).reset_index()

        # 3. Annual Metrics
        annual = df.groupby("Year").agg(
            Total_Energy_MWh=("Demand_MW", lambda s: float(s.sum())),
            Base_Load_MW=("Demand_MW", "min"),
            Peak_Load_MW=("Demand_MW", "max"),
            Average_Load_MW=("Demand_MW", "mean")
        ).reset_index()
        annual["Load_Factor_Pct"] = (annual["Average_Load_MW"] / annual["Peak_Load_MW"]) * 100.0

        return {
            "summary_statistics": summary_stats,
            "diurnal_profile": diurnal,
            "annual_metrics": annual
        }

    elif granularity == "monthly":
        df = load_regional_energy_delivery(granularity="monthly")
        df = validate_luzon_scope(df, grid_col="Grid")
        luzon_total = df[df["Geographic_Entity"].str.upper() == "LUZON"].copy()

        monthly_profile = luzon_total.groupby("Month_Number")["Energy_Delivery_MWh"].agg(
            Mean_MWh="mean",
            Min_MWh="min",
            Max_MWh="max",
            Std_MWh="std"
        ).reset_index()

        return {
            "monthly_delivery_profile": monthly_profile
        }
    else:
        raise ValueError(f"Unsupported granularity: {granularity}.")


# ---------------------------------------------------------------------------
# Integrated Supply-Demand Balancer & Comparison Tables
# ---------------------------------------------------------------------------

def build_annual_supply_demand_balance(
    grid_connection: str = "On-Grid"
) -> pd.DataFrame:
    """
    Constructs the annual macro-level supply-demand balance table for Luzon.
    Merges annual Dependable Capacity (2003-2025) with annual System Peak Demand (2008-2026).

    IMPORTANT TIME HORIZON AND COMPATIBILITY RULES:
    1. Overlapping and directly comparable years: 2008 to 2025.
    2. Years 2003-2007: Official capacity is available, but annual peak demand is not
       present in the system peak record (marked as 'Missing Peak Demand').
    3. Year 2026: Official peak demand is recorded (14,534 MW on 2026-05-28), but official
       generation capacity is not yet published in the 2003-2025 bulletin (marked as 'Missing Capacity Data').
    4. DISCLAIMER: Annual dependable capacity is an annual macro benchmark and MUST NOT
       be represented as real-time available supply.

    Parameters:
    -----------
    grid_connection : str
        'On-Grid' (default), 'Off-Grid' (MIMAROPA), or 'On+Off Grid Total'.

    Returns:
    --------
    pd.DataFrame: Table with columns:
        ['Year', 'Grid_Connection', 'Installed_Capacity_MW', 'Dependable_Capacity_MW',
         'Annual_Peak_Demand_MW', 'Operating_Reserve_MW', 'Reserve_Margin_Pct',
         'Peak_Occurrence_Date', 'Peak_Occurrence_Time', 'Data_Compatibility_Status',
         'Comparison_Type']
    """
    cap_df = get_total_capacity_time_series(grid_connection=grid_connection)
    peak_df = get_historical_peak_demand(granularity="annual", source="system_peak")

    # Full outer merge on Year
    merged = pd.merge(
        cap_df,
        peak_df[["Year", "Annual_Peak_Demand_MW", "Occurrence_Date", "Occurrence_Time"]],
        on="Year",
        how="outer"
    )

    merged = merged.sort_values("Year")
    merged["Grid_Connection"] = grid_connection

    # Compute reserve metrics row by row
    merged["Operating_Reserve_MW"] = merged.apply(
        lambda r: calculate_operating_reserve(r["Dependable_Capacity_MW"], r["Annual_Peak_Demand_MW"]),
        axis=1
    )
    merged["Reserve_Margin_Pct"] = merged.apply(
        lambda r: calculate_reserve_margin(r["Dependable_Capacity_MW"], r["Annual_Peak_Demand_MW"]),
        axis=1
    )

    # Classify data compatibility
    def classify_status(row):
        has_cap = pd.notna(row["Dependable_Capacity_MW"])
        has_peak = pd.notna(row["Annual_Peak_Demand_MW"])
        if has_cap and has_peak:
            return "Comparable"
        elif has_cap and not has_peak:
            return "Missing Peak Demand (pre-2008)"
        elif not has_cap and has_peak:
            return "Missing Capacity Data (post-2025)"
        return "Incompatible"

    merged["Data_Compatibility_Status"] = merged.apply(classify_status, axis=1)
    merged["Comparison_Type"] = "Annual Macro Benchmark (Not Real-Time Dispatch)"

    merged = merged.rename(
        columns={
            "Occurrence_Date": "Peak_Occurrence_Date",
            "Occurrence_Time": "Peak_Occurrence_Time"
        }
    )

    column_order = [
        "Year",
        "Grid_Connection",
        "Installed_Capacity_MW",
        "Dependable_Capacity_MW",
        "Annual_Peak_Demand_MW",
        "Operating_Reserve_MW",
        "Reserve_Margin_Pct",
        "Peak_Occurrence_Date",
        "Peak_Occurrence_Time",
        "Data_Compatibility_Status",
        "Comparison_Type"
    ]
    return merged[column_order].reset_index(drop=True)


def build_monthly_supply_demand_indicative_balance(
    grid_connection: str = "On-Grid"
) -> pd.DataFrame:
    """
    Constructs an indicative monthly supply-demand balance table comparing monthly
    system peak demands (2008-2026) against the annual dependable capacity benchmark.

    DISCLAIMER:
    This is an indicative macro benchmark. Actual monthly dispatchable capacity fluctuates
    below annual dependable capacity due to planned seasonal maintenance, forced plant outages,
    and hydro availability during the dry season.

    Parameters:
    -----------
    grid_connection : str
        'On-Grid' (default), 'Off-Grid', or 'On+Off Grid Total'.

    Returns:
    --------
    pd.DataFrame: Table with columns:
        ['Year', 'Month_Number', 'Month_Name', 'Peak_Demand_MW', 'Annual_Benchmark_Dependable_MW',
         'Indicative_Reserve_MW', 'Indicative_Reserve_Margin_Pct', 'Occurrence_Timestamp',
         'Comparison_Type']
    """
    peak_mo = get_historical_peak_demand(granularity="monthly", source="system_peak")
    cap_yr = get_total_capacity_time_series(grid_connection=grid_connection)

    merged = pd.merge(
        peak_mo,
        cap_yr[["Year", "Dependable_Capacity_MW"]],
        on="Year",
        how="left"
    )

    merged = merged.rename(columns={"Dependable_Capacity_MW": "Annual_Benchmark_Dependable_MW"})

    merged["Indicative_Reserve_MW"] = merged.apply(
        lambda r: calculate_operating_reserve(r["Annual_Benchmark_Dependable_MW"], r["Peak_Demand_MW"]),
        axis=1
    )
    merged["Indicative_Reserve_Margin_Pct"] = merged.apply(
        lambda r: calculate_reserve_margin(r["Annual_Benchmark_Dependable_MW"], r["Peak_Demand_MW"]),
        axis=1
    )

    merged["Comparison_Type"] = "Annual Capacity Benchmark vs Monthly Peak (Indicative)"
    merged = merged.sort_values(["Year", "Month_Number"])
    return merged.reset_index(drop=True)


def generate_chart_ready_supply_demand(grid_connection: str = "On-Grid") -> Dict[str, pd.DataFrame]:
    """
    Generates tidy, chart-ready datasets formatted specifically for visualization
    in Streamlit and Plotly dashboards.

    Returns:
    --------
    dict containing:
        - 'annual_comparison_tidy': Long-format comparison of Installed, Dependable, and Peak Demand.
        - 'technology_mix_annual': Fuel mix breakdown across years.
        - 'reserve_margin_trend': Annual reserve margin series for comparable years.
    """
    balance_df = build_annual_supply_demand_balance(grid_connection=grid_connection)
    comparable_df = balance_df[balance_df["Data_Compatibility_Status"] == "Comparable"].copy()

    # 1. Tidy Long Format Comparison
    tidy_records = []
    for _, row in comparable_df.iterrows():
        yr = int(row["Year"])
        tidy_records.append({
            "Year": yr,
            "Metric": "Installed Capacity",
            "Value_MW": row["Installed_Capacity_MW"],
            "Category": "Supply (Nameplate)"
        })
        tidy_records.append({
            "Year": yr,
            "Metric": "Dependable Capacity",
            "Value_MW": row["Dependable_Capacity_MW"],
            "Category": "Supply (Reliable)"
        })
        tidy_records.append({
            "Year": yr,
            "Metric": "Peak Demand",
            "Value_MW": row["Annual_Peak_Demand_MW"],
            "Category": "Demand (Coincident Peak)"
        })
    tidy_comparison = pd.DataFrame(tidy_records)

    # 2. Fuel Mix Breakdown
    tech_mix = get_capacity_by_technology(
        capacity_type="Dependable Capacity",
        grid_connection=grid_connection,
        include_subtotals=False
    )

    # 3. Reserve Margin Trend
    rm_trend = comparable_df[["Year", "Reserve_Margin_Pct", "Operating_Reserve_MW"]].copy()

    return {
        "annual_comparison_tidy": tidy_comparison,
        "technology_mix_annual": tech_mix,
        "reserve_margin_trend": rm_trend
    }


if __name__ == "__main__":
    print("Testing KISLAP Supply-Demand Analysis Engine...")
    annual_bal = build_annual_supply_demand_balance(grid_connection="On-Grid")
    print(f"Annual Balance Shape: {annual_bal.shape}")
    print(annual_bal.tail(6))

    hourly_stats = analyze_historical_demand("hourly")
    print("\nHourly Summary Statistics:")
    for k, v in hourly_stats["summary_statistics"].items():
        print(f"  {k}: {v}")

    chart_data = generate_chart_ready_supply_demand("On-Grid")
    print("\nChart-Ready Tidy Comparison Shape:", chart_data["annual_comparison_tidy"].shape)
    print("Supply-Demand Analysis Engine verification completed successfully!")
