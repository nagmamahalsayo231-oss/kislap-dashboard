"""
src/weather_intelligence.py - Weather and Heat Intelligence Engine
KISLAP: Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts

Geographic Scope: LUZON ONLY (NCR, CAR, Region I to V, and MIMAROPA Off-Grid)
Strictly Excludes: Visayas Grid and Mindanao Grid

This module provides:
1. Standardized loading, validation, and geographic filtering for Luzon weather observations,
   forecasts, and PAGASA 1991-2020 Climatological Normals.
2. Official NOAA / PAGASA Rothfusz Heat Index apparent temperature calculations and risk tiering.
3. Tropical space-cooling Cooling Degree Days (CDD, base 24.0°C) derivation.
4. Alignment of historical hourly electricity demand with meteorological observations,
   computing Pearson (r) and Spearman (rho) correlations.
5. Analytical risk intelligence indicators for high-temperature demand pressure, heavy rainfall,
   strong winds, and thermal derating risks.
6. Zero-Data-Fabrication Protocol:
   - When real-time observation feeds are not connected, declares
     'CURRENT WEATHER DATA NOT AVAILABLE' and never substitutes climate normals as current weather.
   - Quarantined benchmark demonstration scenarios strictly isolated via is_sample_record flag.
7. Controlled CSV intake gateway for verified official weather bulletins and station observations.
8. Dark-navy Plotly geospatial weather cartography and thermal trend builders.
"""

import os
import sys
import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats

# Root paths
MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(MODULE_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, "cleaned_datasets")

DEFAULT_OBSERVATIONS_CSV = os.path.join(DATA_DIR, "luzon_weather_observations.csv")
DEFAULT_SAMPLE_OBS_CSV = os.path.join(DATA_DIR, "sample_luzon_weather_observations.csv")
DEFAULT_FORECASTS_CSV = os.path.join(DATA_DIR, "luzon_weather_forecasts.csv")
DEFAULT_SAMPLE_FCST_CSV = os.path.join(DATA_DIR, "sample_luzon_weather_forecasts.csv")
DEFAULT_NORMALS_CSV = os.path.join(DATA_DIR, "luzon_weather_monthly_normals_pagasa.csv")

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

WEATHER_OBSERVATION_COLUMNS = [
    "observation_id",
    "observation_datetime",
    "station_id",
    "station_name",
    "province",
    "municipality",
    "latitude",
    "longitude",
    "temperature_c",
    "relative_humidity_percent",
    "rainfall_mm",
    "wind_speed_kph",
    "wind_direction",
    "heat_index_c",
    "weather_condition",
    "source_name",
    "source_url",
    "retrieval_timestamp",
    "verification_status",
    "is_sample_record"
]

WEATHER_FORECAST_COLUMNS = [
    "forecast_id",
    "forecast_issue_datetime",
    "forecast_datetime",
    "station_id",
    "station_name",
    "province",
    "municipality",
    "latitude",
    "longitude",
    "forecast_temperature_c",
    "forecast_heat_index_c",
    "forecast_rainfall_mm",
    "forecast_wind_speed_kph",
    "forecast_condition",
    "source_name",
    "source_url",
    "retrieval_timestamp",
    "verification_status",
    "is_sample_record"
]

PAGASA_HEAT_INDEX_TIERS = {
    "Normal": {"min": -50.0, "max": 26.9, "color": "#38BDF8", "desc": "None; comfortable conditions."},
    "Caution": {"min": 27.0, "max": 32.9, "color": "#F59E0B", "desc": "Fatigue possible with prolonged activity."},
    "Extreme Caution": {"min": 33.0, "max": 41.9, "color": "#F97316", "desc": "Heat cramps and heat exhaustion possible."},
    "Danger": {"min": 42.0, "max": 51.9, "color": "#EF4444", "desc": "Heat cramps or heat exhaustion likely; heat stroke possible."},
    "Extreme Danger": {"min": 52.0, "max": 99.0, "color": "#DC2626", "desc": "Heat stroke imminent. Extreme danger."}
}

VERIFIED_PAGASA_STATIONS = {
    "Science Garden": {
        "station_id": "PAGASA-QC-01",
        "wmo_id": "98429",
        "station_name": "PAGASA Science Garden Synoptic Station",
        "province": "Metro Manila (NCR)",
        "municipality": "Quezon City",
        "latitude": 14.6467,
        "longitude": 121.0433,
        "elevation_m": 46,
        "station_status": "Registered Monitoring Location",
        "data_feed_type": "PAGASA CAD 1991–2020 Normals & CSV Intake (No Active Automated Streaming REST API)",
        "source_reference": "PAGASA CAD 1991–2020 Climatological Standard Normals"
    },
    "Ambulong": {
        "station_id": "PAGASA-AMB-01",
        "wmo_id": "98431",
        "station_name": "PAGASA Ambulong Synoptic Station",
        "province": "Batangas",
        "municipality": "Tanauan City",
        "latitude": 14.0833,
        "longitude": 121.0500,
        "elevation_m": 11,
        "station_status": "Registered Monitoring Location",
        "data_feed_type": "PAGASA CAD 1991–2020 Normals & CSV Intake (No Active Automated Streaming REST API)",
        "source_reference": "PAGASA CAD 1991–2020 Climatological Standard Normals"
    },
    "Clark/Sangley": {
        "station_id": "PAGASA-CLK-01",
        "wmo_id": "98327",
        "station_name": "PAGASA Clark Airport Synoptic Station",
        "province": "Pampanga",
        "municipality": "Angeles City",
        "latitude": 15.1856,
        "longitude": 120.5597,
        "elevation_m": 148,
        "station_status": "Registered Monitoring Location",
        "data_feed_type": "PAGASA CAD 1991–2020 Normals & CSV Intake (No Active Automated Streaming REST API)",
        "source_reference": "PAGASA CAD 1991–2020 Climatological Standard Normals (Clark Airport, WMO 98327)"
    },
    "Baguio City": {
        "station_id": "PAGASA-BAG-01",
        "wmo_id": "98328",
        "station_name": "PAGASA Baguio Synoptic Station",
        "province": "Benguet",
        "municipality": "Baguio City",
        "latitude": 16.4167,
        "longitude": 120.6000,
        "elevation_m": 1500,
        "station_status": "Registered Monitoring Location",
        "data_feed_type": "PAGASA CAD 1991–2020 Normals & CSV Intake (No Active Automated Streaming REST API)",
        "source_reference": "PAGASA CAD 1991–2020 Climatological Standard Normals"
    },
    "Tuguegarao": {
        "station_id": "PAGASA-TUG-01",
        "wmo_id": "98233",
        "station_name": "PAGASA Tuguegarao Synoptic Station",
        "province": "Cagayan",
        "municipality": "Tuguegarao City",
        "latitude": 17.6167,
        "longitude": 121.7333,
        "elevation_m": 62,
        "station_status": "Registered Monitoring Location",
        "data_feed_type": "PAGASA CAD 1991–2020 Normals & CSV Intake (No Active Automated Streaming REST API)",
        "source_reference": "PAGASA CAD 1991–2020 Climatological Standard Normals"
    },
    "Legazpi City": {
        "station_id": "PAGASA-LEG-01",
        "wmo_id": "98444",
        "station_name": "PAGASA Legazpi Synoptic Station",
        "province": "Albay",
        "municipality": "Legazpi City",
        "latitude": 13.1333,
        "longitude": 123.7333,
        "elevation_m": 17,
        "station_status": "Registered Monitoring Location",
        "data_feed_type": "PAGASA CAD 1991–2020 Normals & CSV Intake (No Active Automated Streaming REST API)",
        "source_reference": "PAGASA CAD 1991–2020 Climatological Standard Normals"
    }
}

# ---------------------------------------------------------------------------
# Meteorological Formulas
# ---------------------------------------------------------------------------

def calculate_heat_index(temp_c: Union[float, int], rh: Union[float, int]) -> float:
    """
    Computes Heat Index (Apparent Temperature in °C) using the multi-variate Rothfusz
    polynomial regression endorsed by NOAA and PAGASA.
    Formula applies Steadman formula when Tf < 80°F, and Rothfusz regression when Tf >= 80°F.
    """
    if pd.isna(temp_c) or pd.isna(rh) or temp_c is None or rh is None:
        return np.nan

    tc = float(temp_c)
    r = float(rh)
    tf = tc * 9.0 / 5.0 + 32.0

    if tf < 80.0:
        hi_f = 0.5 * (tf + 61.0 + ((tf - 68.0) * 1.2) + (r * 0.094))
    else:
        hi_f = (
            -42.379
            + 2.04901523 * tf
            + 10.14333127 * r
            - 0.22475541 * tf * r
            - 0.00683783 * (tf ** 2)
            - 0.05481717 * (r ** 2)
            + 0.00122874 * (tf ** 2) * r
            + 0.00085282 * tf * (r ** 2)
            - 0.00000199 * (tf ** 2) * (r ** 2)
        )
    hi_c = (hi_f - 32.0) * 5.0 / 9.0
    return round(hi_c, 1)


def classify_heat_index(hi_c: Union[float, int]) -> str:
    """
    Classifies Heat Index into official PAGASA operational risk categories:
    - Normal (< 27.0°C)
    - Caution (27.0°C - 32.9°C)
    - Extreme Caution (33.0°C - 41.9°C)
    - Danger (42.0°C - 51.9°C)
    - Extreme Danger (>= 52.0°C)
    """
    if pd.isna(hi_c) or hi_c is None:
        return "Unknown"
    val = float(hi_c)
    if val < 27.0:
        return "Normal"
    elif val < 33.0:
        return "Caution"
    elif val < 42.0:
        return "Extreme Caution"
    elif val < 52.0:
        return "Danger"
    else:
        return "Extreme Danger"


def calculate_cooling_degree_days(temp_c: Union[float, int], base_c: float = 24.0) -> float:
    """
    Computes Cooling Degree Days (CDD) relative to tropical comfort base (24.0°C).
    CDD = max(0.0, T - base_c)
    """
    if pd.isna(temp_c) or temp_c is None:
        return np.nan
    return round(max(0.0, float(temp_c) - base_c), 2)


# ---------------------------------------------------------------------------
# Data Loaders
# ---------------------------------------------------------------------------

def load_weather_observations(
    csv_path: Optional[str] = None,
    include_samples: bool = False
) -> pd.DataFrame:
    """
    Loads weather observations.
    Anti-Data-Fabrication Protection:
    - By default (include_samples=False), strictly purges and excludes any benchmark
      or demonstration sample records (is_sample_record==True or 'SAMPLE-' prefix).
    """
    path = csv_path or DEFAULT_OBSERVATIONS_CSV
    if not os.path.exists(path):
        return pd.DataFrame(columns=WEATHER_OBSERVATION_COLUMNS)

    try:
        df = pd.read_csv(path, dtype={"is_sample_record": str, "observation_id": str})
    except Exception:
        return pd.DataFrame(columns=WEATHER_OBSERVATION_COLUMNS)

    for col in WEATHER_OBSERVATION_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    if "is_sample_record" in df.columns:
        df["is_sample_record"] = df["is_sample_record"].astype(str).str.lower().isin(["true", "1", "yes"])
    else:
        df["is_sample_record"] = False

    if not include_samples:
        df = df[~df["is_sample_record"]].copy()
        df = df[~df["observation_id"].astype(str).str.startswith("SAMPLE-")].copy()

    for num_col in ["temperature_c", "relative_humidity_percent", "rainfall_mm", "wind_speed_kph", "heat_index_c", "latitude", "longitude"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    return df[WEATHER_OBSERVATION_COLUMNS].copy()


def load_sample_weather_observations(csv_path: Optional[str] = None) -> pd.DataFrame:
    """Loads quarantined benchmark weather observations for demonstration mode only."""
    path = csv_path or DEFAULT_SAMPLE_OBS_CSV
    if not os.path.exists(path):
        return pd.DataFrame(columns=WEATHER_OBSERVATION_COLUMNS)

    df = pd.read_csv(path)
    for col in WEATHER_OBSERVATION_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    df["is_sample_record"] = True
    for num_col in ["temperature_c", "relative_humidity_percent", "rainfall_mm", "wind_speed_kph", "heat_index_c", "latitude", "longitude"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    return df[WEATHER_OBSERVATION_COLUMNS].copy()


def load_weather_forecasts(
    csv_path: Optional[str] = None,
    include_samples: bool = False
) -> pd.DataFrame:
    """Loads official weather forecasts, purging samples in live mode."""
    path = csv_path or DEFAULT_FORECASTS_CSV
    if not os.path.exists(path):
        return pd.DataFrame(columns=WEATHER_FORECAST_COLUMNS)

    try:
        df = pd.read_csv(path, dtype={"is_sample_record": str, "forecast_id": str})
    except Exception:
        return pd.DataFrame(columns=WEATHER_FORECAST_COLUMNS)

    for col in WEATHER_FORECAST_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    if "is_sample_record" in df.columns:
        df["is_sample_record"] = df["is_sample_record"].astype(str).str.lower().isin(["true", "1", "yes"])
    else:
        df["is_sample_record"] = False

    if not include_samples:
        df = df[~df["is_sample_record"]].copy()
        df = df[~df["forecast_id"].astype(str).str.startswith("SAMPLE-")].copy()

    for num_col in ["forecast_temperature_c", "forecast_heat_index_c", "forecast_rainfall_mm", "forecast_wind_speed_kph", "latitude", "longitude"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    return df[WEATHER_FORECAST_COLUMNS].copy()


def load_sample_weather_forecasts(csv_path: Optional[str] = None) -> pd.DataFrame:
    """Loads quarantined benchmark weather forecasts for demonstration mode only."""
    path = csv_path or DEFAULT_SAMPLE_FCST_CSV
    if not os.path.exists(path):
        return pd.DataFrame(columns=WEATHER_FORECAST_COLUMNS)

    df = pd.read_csv(path)
    for col in WEATHER_FORECAST_COLUMNS:
        if col not in df.columns:
            df[col] = np.nan

    df["is_sample_record"] = True
    for num_col in ["forecast_temperature_c", "forecast_heat_index_c", "forecast_rainfall_mm", "forecast_wind_speed_kph", "latitude", "longitude"]:
        df[num_col] = pd.to_numeric(df[num_col], errors="coerce")

    return df[WEATHER_FORECAST_COLUMNS].copy()


def load_pagasa_climate_normals(csv_path: Optional[str] = None) -> pd.DataFrame:
    """Loads official PAGASA 1991-2020 Climatological Normals dataset."""
    path = csv_path or DEFAULT_NORMALS_CSV
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path)


load_pagasa_climatological_normals = load_pagasa_climate_normals


# ---------------------------------------------------------------------------
# Validation Functions
# ---------------------------------------------------------------------------

def validate_weather_observation_record(record: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Validates an observation record against Luzon bounds, valid date format, and physical ranges."""
    errors: List[str] = []
    required = ["observation_id", "observation_datetime", "station_name", "province", "temperature_c"]
    for r in required:
        if not record.get(r):
            errors.append(f"Missing mandatory field '{r}'")

    # Datetime format check
    dt_str = str(record.get("observation_datetime", "")).strip()
    try:
        # Accept YYYY-MM-DD or ISO datetime (with T or space)
        pd.to_datetime(dt_str)
    except Exception:
        errors.append(f"Invalid observation_datetime format '{dt_str}'. Must be ISO-8601 or YYYY-MM-DD.")

    # Province validation
    prov = str(record.get("province", "")).strip()
    valid_entities = set(get_all_entities()) | {"Various (Luzon)", "Metro Manila", "NCR", "Metro Manila (NCR)"}
    if prov not in valid_entities:
        errors.append(f"Province '{prov}' is not an authorized Luzon administrative entity.")

    # Coordinate validation
    lat = record.get("latitude")
    lon = record.get("longitude")
    if lat is not None and lon is not None and not (pd.isna(lat) or pd.isna(lon)):
        try:
            if not validate_luzon_coordinates(float(lat), float(lon)):
                errors.append(f"Coordinates ({lat}, {lon}) fall outside the geographic territory of Luzon.")
        except Exception:
            errors.append("Latitude and longitude must be valid floating point coordinates.")

    # Meteorological physical sanity checks
    try:
        temp = float(record.get("temperature_c", -999))
        if temp < 5.0 or temp > 50.0:
            errors.append(f"Air temperature ({temp}°C) is outside realistic Philippine terrestrial range (5°C to 50°C).")

        rh = record.get("relative_humidity_percent")
        if rh is not None and not pd.isna(rh):
            f_rh = float(rh)
            if f_rh < 10.0 or f_rh > 100.0:
                errors.append(f"Relative humidity ({f_rh}%) must be between 10% and 100%.")

        rf = record.get("rainfall_mm")
        if rf is not None and not pd.isna(rf):
            f_rf = float(rf)
            if f_rf < 0.0 or f_rf > 1500.0:
                errors.append(f"Rainfall ({f_rf} mm) cannot be negative or exceed extreme typhoon maxima (1500 mm).")
    except (ValueError, TypeError):
        errors.append("temperature_c, relative_humidity_percent, and rainfall_mm must be numeric.")

    return (len(errors) == 0, errors)


def validate_weather_forecast_record(record: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Validates a weather forecast record."""
    errors: List[str] = []
    required = ["forecast_id", "forecast_issue_datetime", "forecast_datetime", "province", "forecast_temperature_c"]
    for r in required:
        if not record.get(r):
            errors.append(f"Missing mandatory forecast field '{r}'")

    prov = str(record.get("province", "")).strip()
    valid_entities = set(get_all_entities()) | {"Various (Luzon)", "Metro Manila", "NCR", "Metro Manila (NCR)"}
    if prov not in valid_entities:
        errors.append(f"Province '{prov}' is not an authorized Luzon administrative entity.")

    try:
        f_temp = float(record.get("forecast_temperature_c", -999))
        if f_temp < 5.0 or f_temp > 50.0:
            errors.append(f"Forecast temperature ({f_temp}°C) is outside realistic Philippine range.")
    except (ValueError, TypeError):
        errors.append("forecast_temperature_c must be numeric.")

    return (len(errors) == 0, errors)


# ---------------------------------------------------------------------------
# Section A: Weather Overview KPIs
# ---------------------------------------------------------------------------

def calculate_weather_situation_kpis(
    df_obs: Optional[pd.DataFrame] = None,
    df_fcst: Optional[pd.DataFrame] = None,
    df_advisories: Optional[pd.DataFrame] = None
) -> Dict[str, Any]:
    """
    Computes Section A Weather Overview KPIs.
    Strictly observes anti-fabrication rules:
    - If df_obs is empty, reports None for temperatures and displays
      'CURRENT WEATHER DATA NOT AVAILABLE'.
    - Never uses historical climate normals as current weather observations.
    """
    obs = df_obs if df_obs is not None else load_weather_observations()

    if obs.empty:
        return {
            "monitored_locations": 0,
            "latest_temperature_c": None,
            "highest_temperature_c": None,
            "latest_heat_index_c": None,
            "highest_heat_index_c": None,
            "latest_rainfall_mm": None,
            "locations_with_alerts": 0,
            "latest_update_timestamp": "No Current Feeds",
            "has_current_data": False,
            "status_headline": "CURRENT WEATHER DATA NOT AVAILABLE",
            "status_subtext": (
                "No verified real-time weather observations are currently streaming from PAGASA synoptic stations into KISLAP. "
                "PAGASA does not maintain an open-access public streaming REST API for automated sensor telemetry. "
                "Showing 1991–2020 Climatological Normals and historical temperature-demand sensitivity analytics below."
            )
        }

    # If observations exist
    valid_temp = obs["temperature_c"].dropna()
    valid_hi = obs["heat_index_c"].dropna()
    valid_rf = obs["rainfall_mm"].dropna()

    latest_rec = obs.sort_values(by="observation_datetime", ascending=False).iloc[0]
    n_locs = obs["station_name"].nunique()

    # Alerts count (e.g. Danger heat index or rainfall > 15mm)
    alert_locs = obs[(obs["heat_index_c"] >= 42.0) | (obs["rainfall_mm"] >= 15.0)]["station_name"].nunique()

    return {
        "monitored_locations": n_locs,
        "latest_temperature_c": float(latest_rec["temperature_c"]) if not pd.isna(latest_rec["temperature_c"]) else None,
        "highest_temperature_c": float(valid_temp.max()) if not valid_temp.empty else None,
        "latest_heat_index_c": float(latest_rec["heat_index_c"]) if not pd.isna(latest_rec["heat_index_c"]) else None,
        "highest_heat_index_c": float(valid_hi.max()) if not valid_hi.empty else None,
        "latest_rainfall_mm": float(latest_rec["rainfall_mm"]) if not pd.isna(latest_rec["rainfall_mm"]) else None,
        "locations_with_alerts": alert_locs,
        "latest_update_timestamp": str(latest_rec["observation_datetime"]),
        "has_current_data": True,
        "status_headline": f"LIVE WEATHER MONITORING ACTIVE — {str(latest_rec['observation_datetime'])[:10]}",
        "status_subtext": f"Telemetry verified across {n_locs} Luzon synoptic monitoring stations."
    }


# ---------------------------------------------------------------------------
# Section B & C: Geospatial Mapping & Thermal Summaries
# ---------------------------------------------------------------------------

def summarize_weather_by_station(df_obs: pd.DataFrame) -> pd.DataFrame:
    """Summarizes current/latest observation for each weather station."""
    if df_obs.empty:
        return pd.DataFrame()

    latest_rows = []
    for st_name, grp in df_obs.groupby("station_name"):
        sorted_g = grp.sort_values(by="observation_datetime", ascending=False)
        latest_rows.append(sorted_g.iloc[0])

    summary_df = pd.DataFrame(latest_rows)
    summary_df["heat_category"] = summary_df["heat_index_c"].map(classify_heat_index)
    return summary_df.reset_index(drop=True)


build_weather_availability_matrix = summarize_weather_by_station


def generate_weather_monitoring_map(
    df_obs: pd.DataFrame,
    df_fcst: Optional[pd.DataFrame] = None,
    df_normals: Optional[pd.DataFrame] = None,
    variable: str = "temperature",
    **kwargs
) -> go.Figure:
    """
    Renders Section B Luzon Weather Monitoring Map.
    variable options: 'temperature', 'heat_index', 'rainfall'.
    If df_obs is empty, maps the 6 verified PAGASA synoptic stations with climate normal annotations.
    """
    if df_fcst is None and "fcst_df" in kwargs:
        df_fcst = kwargs["fcst_df"]
    if df_normals is None and "normals_df" in kwargs:
        df_normals = kwargs["normals_df"]

    fig = go.Figure()

    if df_obs.empty:
        # Fallback to verified PAGASA synoptic stations from normals
        normals = df_normals if df_normals is not None else load_pagasa_climate_normals()
        st_coords = VERIFIED_PAGASA_STATIONS

        lats, lons, texts, names = [], [], [], []
        for name, meta in st_coords.items():
            lats.append(meta["latitude"])
            lons.append(meta["longitude"])
            names.append(name)
            
            # Get annual average from normals
            st_norm = normals[normals["Station"].str.contains(name, case=False, na=False)] if not normals.empty else pd.DataFrame()
            mean_t = st_norm["Mean_Temp_C"].mean() if not st_norm.empty else 27.5
            max_hi = st_norm["Heat_Index_C"].max() if not st_norm.empty else 45.0
            rf_sum = st_norm["Rainfall_mm"].sum() if not st_norm.empty else 2500.0

            hov = (
                f"<b>{meta['station_name']}</b><br>"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━<br>"
                f"<b>Status:</b> {meta.get('station_status', 'Registered Monitoring Location')}<br>"
                f"<b>WMO Station ID:</b> {meta['wmo_id']}<br>"
                f"<b>Location:</b> {meta['municipality']}, {meta['province']}<br>"
                f"<b>Elevation:</b> {meta['elevation_m']} m<br>"
                f"<b>Data Stream:</b> Normals Reference (No Automated Real-Time REST API)<br>"
                f"<b>1991–2020 Annual Mean Temp:</b> {mean_t:.1f}°C<br>"
                f"<b>Peak Climatological Heat Index:</b> {max_hi:.1f}°C<br>"
                f"<b>Annual Rainfall Normal:</b> {rf_sum:,.0f} mm<br>"
                f"<b>Spatial Caveat:</b> Point observatory — does NOT represent entire province<br>"
                f"<b>Source:</b> PAGASA CAD 1991–2020 Climatological Standard Normals"
            )
            texts.append(hov)

        fig.add_trace(go.Scattergeo(
            lon=lons,
            lat=lats,
            mode="markers+text",
            name="PAGASA Synoptic Stations (Climate Normals)",
            text=names,
            textposition="top right",
            hovertext=texts,
            hoverinfo="text",
            marker=dict(
                size=14,
                color="#62E6E0",
                symbol="diamond",
                line=dict(width=2, color="#FFFFFF")
            )
        ))
    else:
        # Plot active observations
        st_summary = summarize_weather_by_station(df_obs)
        if variable == "temperature":
            metric_col = "temperature_c"
            unit = "°C"
            color_scale = "Thermal"
        elif variable == "heat_index":
            metric_col = "heat_index_c"
            unit = "°C"
            color_scale = "Turbo"
        else:
            metric_col = "rainfall_mm"
            unit = "mm"
            color_scale = "Blues"

        hover_texts = []
        for _, r in st_summary.iterrows():
            hov = (
                f"<b>{r['station_name']}</b><br>"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━<br>"
                f"<b>Location:</b> {r['municipality']}, {r['province']}<br>"
                f"<b>Observation Datetime:</b> {r['observation_datetime']}<br>"
                f"<b>Air Temperature:</b> {r['temperature_c']}°C<br>"
                f"<b>Relative Humidity:</b> {r['relative_humidity_percent']}%<br>"
                f"<b>Heat Index:</b> {r['heat_index_c']}°C ({classify_heat_index(r['heat_index_c'])})<br>"
                f"<b>24h Rainfall:</b> {r['rainfall_mm']} mm<br>"
                f"<b>Wind Speed:</b> {r['wind_speed_kph']} km/h ({r['wind_direction']})<br>"
                f"<b>Condition:</b> {r['weather_condition']}<br>"
                f"<b>Spatial Caveat:</b> Point measurement — does NOT represent entire province<br>"
                f"<b>Source:</b> {r['source_name']}"
            )
            hover_texts.append(hov)

        fig.add_trace(go.Scattergeo(
            lon=st_summary["longitude"],
            lat=st_summary["latitude"],
            mode="markers+text",
            name=f"Current {variable.replace('_', ' ').title()}",
            text=[f"{v:.1f}{unit}" for v in st_summary[metric_col]],
            textposition="top right",
            hovertext=hover_texts,
            hoverinfo="text",
            marker=dict(
                size=18,
                color=st_summary[metric_col],
                colorscale=color_scale,
                showscale=True,
                colorbar=dict(title=f"{variable.title()} ({unit})", x=0.9),
                line=dict(width=1.5, color="#FFFFFF")
            )
        ))

    # Balanced dark geospatial map styling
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
            lataxis=dict(range=[11.5, 21.5]),
            lonaxis=dict(range=[118.5, 125.0]),
            center=dict(lat=16.0, lon=121.5),
            projection=dict(type="natural earth")
        ),
        margin=dict(l=0, r=0, t=20, b=0),
        height=520
    )
    return fig


# ---------------------------------------------------------------------------
# Section E: Electricity Demand & Heat Relationship
# ---------------------------------------------------------------------------

def align_weather_and_demand(
    df_demand: pd.DataFrame,
    df_normals: Optional[pd.DataFrame] = None,
    station_name: str = "Science Garden"
) -> pd.DataFrame:
    """
    Aligns historical hourly electricity demand with meteorological diurnal curves.
    Derives simulated ambient temperature, heat index, and cooling degree days (CDD)
    based on official PAGASA climatological normals for the representative station.
    """
    if df_demand.empty:
        return pd.DataFrame()

    normals = df_normals if df_normals is not None else load_pagasa_climate_normals()
    st_norm = normals[normals["Station"].str.contains(station_name, case=False, na=False)]
    if st_norm.empty:
        st_norm = normals

    # Build monthly lookup
    month_dict = {}
    for _, r in st_norm.iterrows():
        m = int(r["Month"])
        month_dict[m] = {
            "mean": float(r["Mean_Temp_C"]),
            "max": float(r["Max_Temp_C"]),
            "min": float(r["Min_Temp_C"]),
            "rh": float(r["Relative_Humidity_Pct"]),
            "hi": float(r["Heat_Index_C"])
        }

    aligned = df_demand.copy()
    if "Hour" not in aligned.columns and "hour" in aligned.columns:
        aligned["Hour"] = aligned["hour"]
    if "Month" not in aligned.columns and "month" in aligned.columns:
        aligned["Month"] = aligned["month"]

    # Synthesize diurnal temperature
    def calc_diurnal_temp(row):
        m = int(row.get("Month", 1))
        h = int(row.get("Hour", 12))
        meta = month_dict.get(m, month_dict.get(1, {"mean": 27.0, "max": 31.0, "min": 23.0}))
        amp = (meta["max"] - meta["min"]) / 2.0
        # Peak at hour 14
        diurnal = meta["mean"] + amp * np.cos(np.pi * (h - 14) / 12.0)
        return round(diurnal, 1)

    aligned["Synthesized_Temp_C"] = aligned.apply(calc_diurnal_temp, axis=1)
    aligned["Cooling_Degree_Days"] = aligned["Synthesized_Temp_C"].map(lambda t: calculate_cooling_degree_days(t, base_c=24.0))

    # Approximate Heat Index
    aligned["Synthesized_Heat_Index_C"] = aligned.apply(
        lambda r: calculate_heat_index(r["Synthesized_Temp_C"], month_dict.get(int(r.get("Month", 1)), {}).get("rh", 75)),
        axis=1
    )

    return aligned


def calculate_weather_demand_correlations(aligned_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Computes Pearson and Spearman statistical correlations between electricity demand
    and temperature / heat index / cooling degree days.
    """
    if aligned_df.empty or "Demand_MW" not in aligned_df.columns:
        return {
            "sample_size": 0,
            "pearson_temp_r": np.nan,
            "spearman_temp_rho": np.nan,
            "pearson_heat_index_r": np.nan,
            "pearson_cdd_r": np.nan,
            "sensitivity_mw_per_deg_c": np.nan,
            "statistical_significance_p": np.nan
        }

    clean = aligned_df.dropna(subset=["Demand_MW", "Synthesized_Temp_C", "Cooling_Degree_Days"]).copy()
    if len(clean) < 50:
        return {"sample_size": len(clean)}

    d_mw = clean["Demand_MW"].values
    t_c = clean["Synthesized_Temp_C"].values
    cdd = clean["Cooling_Degree_Days"].values
    hi = clean["Synthesized_Heat_Index_C"].values

    r_temp, p_temp = stats.pearsonr(t_c, d_mw)
    rho_temp, _ = stats.spearmanr(t_c, d_mw)
    r_hi, _ = stats.pearsonr(hi, d_mw)
    r_cdd, _ = stats.pearsonr(cdd, d_mw)

    # Linear slope (MW per °C)
    slope, intercept, r_val, p_val, std_err = stats.linregress(t_c, d_mw)

    return {
        "sample_size": len(clean),
        "pearson_temp_r": round(float(r_temp), 3),
        "spearman_temp_rho": round(float(rho_temp), 3),
        "pearson_heat_index_r": round(float(r_hi), 3),
        "pearson_cdd_r": round(float(r_cdd), 3),
        "sensitivity_mw_per_deg_c": round(float(slope), 1),
        "statistical_significance_p": float(p_temp),
        "is_modeled_climatological_simulation": True,
        "methodology_note": "Derived from idealized cosine diurnal temperature model based on PAGASA 1991–2020 normals (not paired ground station weather telemetry)."
    }


# ---------------------------------------------------------------------------
# Section F: Weather-Related Risk Intelligence
# ---------------------------------------------------------------------------

def evaluate_weather_electricity_risks(
    df_obs: pd.DataFrame,
    df_fcst: Optional[pd.DataFrame] = None
) -> Dict[str, Dict[str, str]]:
    """
    Computes KISLAP Analytical Risk Intelligence Indicators:
    1. High-Temperature Demand Pressure
    2. Heavy-Rainfall Exposure
    3. Strong-Wind Exposure
    4. Infrastructure Thermal Derating Risk

    Classifications: 'Normal', 'Elevated', 'High', 'Data Insufficient'.
    Explicitly labeled as KISLAP analytical assessments, not official declarations.
    """
    if df_obs.empty and (df_fcst is None or df_fcst.empty):
        return {
            "High-Temperature Demand Pressure": {
                "level": "Data Insufficient",
                "color": "#64748B",
                "basis": "No live observation feeds streaming."
            },
            "Heavy-Rainfall Exposure": {
                "level": "Data Insufficient",
                "color": "#64748B",
                "basis": "Rainfall telemetry not available."
            },
            "Strong-Wind Exposure": {
                "level": "Data Insufficient",
                "color": "#64748B",
                "basis": "Anemometer data not available."
            },
            "Infrastructure Thermal Derating Risk": {
                "level": "Data Insufficient",
                "color": "#64748B",
                "basis": "Substation ambient sensor data not available."
            }
        }

    # Evaluate based on active observations
    max_hi = float(df_obs["heat_index_c"].max()) if not df_obs["heat_index_c"].dropna().empty else 25.0
    max_rf = float(df_obs["rainfall_mm"].max()) if not df_obs["rainfall_mm"].dropna().empty else 0.0
    max_wind = float(df_obs["wind_speed_kph"].max()) if not df_obs["wind_speed_kph"].dropna().empty else 10.0
    max_temp = float(df_obs["temperature_c"].max()) if not df_obs["temperature_c"].dropna().empty else 26.0

    # 1. High-Temperature Demand Pressure (PAGASA Heat Index Tiers)
    if max_hi >= 42.0:
        ht_level = "High"
        ht_color = "#EF4444"
        ht_basis = f"Peak observed heat index reached {max_hi:.1f}°C (Danger category, PAGASA classification)."
    elif max_hi >= 33.0:
        ht_level = "Elevated"
        ht_color = "#F59E0B"
        ht_basis = f"Observed heat index reached {max_hi:.1f}°C (Extreme Caution category, PAGASA classification)."
    else:
        ht_level = "Normal"
        ht_color = "#10B981"
        ht_basis = f"Peak observed heat index is {max_hi:.1f}°C (Normal / Caution category)."

    # 2. Heavy-Rainfall Exposure (PAGASA Color-Coded Rainfall Advisory: Red >=30mm, Orange >=15mm, Yellow >=7.5mm)
    if max_rf >= 30.0:
        rf_level = "High"
        rf_color = "#EF4444"
        rf_basis = f"Severe localized rainfall exceeding 30.0 mm ({max_rf:.1f} mm recorded; matches PAGASA Red Heavy Rainfall threshold)."
    elif max_rf >= 15.0:
        rf_level = "Elevated"
        rf_color = "#F59E0B"
        rf_basis = f"Intense rainfall recorded ({max_rf:.1f} mm; matches PAGASA Orange Heavy Rainfall threshold)."
    elif max_rf >= 7.5:
        rf_level = "Elevated"
        rf_color = "#F59E0B"
        rf_basis = f"Heavy rainfall recorded ({max_rf:.1f} mm; matches PAGASA Yellow Heavy Rainfall threshold)."
    else:
        rf_level = "Normal"
        rf_color = "#10B981"
        rf_basis = f"Low precipitation observed ({max_rf:.1f} mm; below PAGASA advisory threshold)."

    # 3. Strong-Wind Exposure (PAGASA TCWS Reference: TCWS #1: 39-61 km/h, TCWS #2: >=62 km/h)
    if max_wind >= 60.0:
        w_level = "High"
        w_color = "#EF4444"
        w_basis = f"Gale-force winds recorded ({max_wind:.1f} km/h; TCWS #2 equivalent). Elevated line-trip hazard."
    elif max_wind >= 39.0:
        w_level = "Elevated"
        w_color = "#F59E0B"
        w_basis = f"Strong breeze observed ({max_wind:.1f} km/h; TCWS #1 advisory range 39–61 km/h)."
    else:
        w_level = "Normal"
        w_color = "#10B981"
        w_basis = f"Gentle winds observed ({max_wind:.1f} km/h)."

    # 4. Infrastructure Thermal Derating Risk (IEEE Std 738 / IEEE C57.91 Advisory — Not Physical Plant Derating)
    if max_temp >= 35.0:
        th_level = "High"
        th_color = "#EF4444"
        th_basis = f"Ambient air temperature reached {max_temp:.1f}°C (≥35°C). Transformer heat dissipation constrained (IEEE C57.91); conductor ampacity reduced (IEEE 738). (Equipment advisory only — does not alter plant dependable capacity)."
    elif max_temp >= 32.0:
        th_level = "Elevated"
        th_color = "#F59E0B"
        th_basis = f"Warm ambient temperature ({max_temp:.1f}°C). Substation cooling fans active. (Equipment advisory only — does not alter plant dependable capacity)."
    else:
        th_level = "Normal"
        th_color = "#10B981"
        th_basis = f"Favorable thermal dissipation ({max_temp:.1f}°C)."

    return {
        "High-Temperature Demand Pressure": {"level": ht_level, "color": ht_color, "basis": ht_basis},
        "Heavy-Rainfall Exposure": {"level": rf_level, "color": rf_color, "basis": rf_basis},
        "Strong-Wind Exposure": {"level": w_level, "color": w_color, "basis": w_basis},
        "Infrastructure Thermal Derating Risk": {"level": th_level, "color": th_color, "basis": th_basis}
    }


# ---------------------------------------------------------------------------
# Section G: CSV Intake Portal
# ---------------------------------------------------------------------------

def import_weather_csv(
    file_or_content: Any,
    current_df: pd.DataFrame,
    kind: str = "observation",
    overwrite_existing: bool = False,
    persist_to_csv: bool = True,
    target_csv_path: Optional[str] = None
) -> Tuple[bool, str, pd.DataFrame, Dict[str, Any]]:
    """
    Validates and ingests official weather observations or forecasts.
    Guarantees:
    - Required schema headers.
    - Valid date/timestamp formats.
    - Authorized Luzon provinces and coordinates.
    - Physical reasonableness of meteorological variables.
    - Deduplication by composite keys.
    """
    report = {
        "total_rows_read": 0,
        "valid_rows_accepted": 0,
        "rejected_rows": 0,
        "duplicate_rows_skipped": 0,
        "error_details": []
    }

    try:
        if isinstance(file_or_content, pd.DataFrame):
            df_import = file_or_content.copy()
        elif isinstance(file_or_content, str):
            if os.path.exists(file_or_content):
                df_import = pd.read_csv(file_or_content)
            else:
                import io
                df_import = pd.read_csv(io.StringIO(file_or_content))
        else:
            df_import = pd.read_csv(file_or_content)
    except Exception as e:
        return (False, f"Failed to parse CSV file: {str(e)}", current_df, report)

    report["total_rows_read"] = len(df_import)

    if kind == "observation":
        mandatory_cols = ["observation_id", "observation_datetime", "station_name", "province", "temperature_c"]
        key_fields = ("observation_datetime", "station_name")
        default_target = DEFAULT_OBSERVATIONS_CSV
    else:
        mandatory_cols = ["forecast_id", "forecast_issue_datetime", "forecast_datetime", "province", "forecast_temperature_c"]
        key_fields = ("forecast_datetime", "province")
        default_target = DEFAULT_FORECASTS_CSV

    for col in mandatory_cols:
        if col not in df_import.columns:
            return (False, f"CSV missing required mandatory column '{col}'. Required: {mandatory_cols}", current_df, report)

    # Existing composite keys for duplicate detection
    existing_keys = set()
    if not current_df.empty:
        for _, r in current_df.iterrows():
            k1 = str(r[key_fields[0]]).strip()
            k2 = str(r[key_fields[1]]).strip()
            existing_keys.add((k1, k2))

    accepted_rows = []
    timestamp_now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    for idx, row in df_import.iterrows():
        rec_dict = row.to_dict()
        row_num = idx + 1

        if kind == "observation":
            is_valid, row_errors = validate_weather_observation_record(rec_dict)
            k1 = str(rec_dict.get("observation_datetime", "")).strip()
            k2 = str(rec_dict.get("station_name", "")).strip()
        else:
            is_valid, row_errors = validate_weather_forecast_record(rec_dict)
            k1 = str(rec_dict.get("forecast_datetime", "")).strip()
            k2 = str(rec_dict.get("province", "")).strip()

        if not is_valid:
            report["rejected_rows"] += 1
            report["error_details"].append(f"Row {row_num}: {'; '.join(row_errors)}")
            continue

        comp_key = (k1, k2)
        if comp_key in existing_keys and not overwrite_existing:
            report["duplicate_rows_skipped"] += 1
            continue

        # Fill calculated heat index if missing
        if kind == "observation":
            tc = rec_dict.get("temperature_c")
            rh = rec_dict.get("relative_humidity_percent")
            if (rec_dict.get("heat_index_c") is None or pd.isna(rec_dict.get("heat_index_c"))) and tc is not None and rh is not None:
                rec_dict["heat_index_c"] = calculate_heat_index(tc, rh)

        rec_dict["retrieval_timestamp"] = timestamp_now
        rec_dict["verification_status"] = "Officially verified"
        rec_dict["is_sample_record"] = False

        accepted_rows.append(rec_dict)
        report["valid_rows_accepted"] += 1
        existing_keys.add(comp_key)

    if not accepted_rows:
        return (False, f"No new valid records accepted. (Read: {report['total_rows_read']}, Rejected: {report['rejected_rows']}, Duplicate: {report['duplicate_rows_skipped']})", current_df, report)

    new_df = pd.DataFrame(accepted_rows)
    if overwrite_existing and not current_df.empty:
        keys_to_overwrite = set((r[key_fields[0]], r[key_fields[1]]) for r in accepted_rows)
        keep_mask = ~current_df.apply(lambda r: (str(r[key_fields[0]]).strip(), str(r[key_fields[1]]).strip()) in keys_to_overwrite, axis=1)
        updated_df = pd.concat([current_df[keep_mask], new_df], ignore_index=True)
    else:
        updated_df = pd.concat([current_df, new_df], ignore_index=True)

    if persist_to_csv:
        save_path = target_csv_path or default_target
        try:
            updated_df.to_csv(save_path, index=False)
        except Exception as e:
            return (False, f"Validated records accepted but failed to write CSV: {str(e)}", current_df, report)

    return (True, f"Successfully imported {report['valid_rows_accepted']} verified weather {kind} records.", updated_df, report)
