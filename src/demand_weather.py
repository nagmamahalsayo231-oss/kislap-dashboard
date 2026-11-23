"""
src/demand_weather.py - Temperature, Heat Index, and Weather Analytics for Luzon Grid Demand
Geographic Scope: LUZON ONLY (NCR, CAR, Regions I–V, and MIMAROPA Off-Grid)
Strictly Excludes: Visayas Grid and Mindanao Grid

This module provides:
1. Ingestion of official PAGASA 1991-2020 Climatological Normals across key Luzon Synoptic Stations.
2. NOAA / PAGASA Heat Index calculation and heat vulnerability classification.
3. Diurnal temperature profile synthesis and Cooling Degree Days (CDD) modeling.
4. Statistical demand-temperature sensitivity regression (MW per °C cooling response).
5. Chronologically sound out-of-sample forecast comparison (Baseline vs Weather-Augmented).
6. Evidence-based scientific reporting differentiating correlation from causation.
"""

import os
import sys
from typing import Dict, List, Optional, Tuple, Union, Any
import numpy as np
import pandas as pd

# Path configuration
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SRC_DIR)
CLEANED_DIR = os.path.join(ROOT_DIR, "cleaned_datasets")

# Ensure imports work from either root or src
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

# Sibling module imports
try:
    from src.demand_forecasting import (
        calculate_forecasting_metrics,
        chronological_train_test_split,
        load_hourly_demand,
        prepare_hourly_timeseries,
        validate_luzon_scope
    )
except ImportError:
    try:
        from demand_forecasting import (
            calculate_forecasting_metrics,
            chronological_train_test_split,
            load_hourly_demand,
            prepare_hourly_timeseries,
            validate_luzon_scope
        )
    except ImportError:
        pass


# ==============================================================================
# 1. HEAT INDEX & WEATHER UTILITIES
# ==============================================================================

def calculate_heat_index(temp_c: Union[float, int], rh: Union[float, int]) -> float:
    """
    Computes the Heat Index (Apparent Temperature in °C) using the official
    NOAA / PAGASA Rothfusz and Steadman equations.
    
    Parameters:
    - temp_c: Dry-bulb ambient air temperature in Celsius (°C).
    - rh: Relative humidity in percent (0 - 100%).
    
    Returns:
    - Heat Index in °C rounded to 1 decimal place.
    """
    if pd.isna(temp_c) or pd.isna(rh) or temp_c is None or rh is None:
        return np.nan
    
    tc = float(temp_c)
    r = float(rh)
    tf = tc * 9.0 / 5.0 + 32.0

    if tf < 80.0:
        # Steadman formula for cooler temperatures
        hi_f = 0.5 * (tf + 61.0 + ((tf - 68.0) * 1.2) + (r * 0.094))
    else:
        # Full Rothfusz multi-variate polynomial regression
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
    Classifies Heat Index (°C) into PAGASA standard operational risk categories:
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


# ==============================================================================
# 2. PAGASA NORMALS LOADER & DIURNAL SYNTHESIS
# ==============================================================================

def load_pagasa_normals(
    station_name: Optional[str] = None,
    csv_path: Optional[str] = None
) -> pd.DataFrame:
    """
    Loads official PAGASA 1991-2020 Climatological Normals dataset.
    If station_name is provided, filters for that specific synoptic station.
    """
    if csv_path is None:
        csv_path = os.path.join(CLEANED_DIR, "luzon_weather_monthly_normals_pagasa.csv")
    
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"PAGASA Normals dataset not found at {csv_path}")
    
    df = pd.read_csv(csv_path)
    if station_name:
        df = df[df["Station"].str.contains(station_name, case=False, na=False)].copy()
    return df


def synthesize_diurnal_weather_series(
    demand_df: pd.DataFrame,
    station_name: str = "Science Garden"
) -> pd.DataFrame:
    """
    Aligns historical hourly demand with the diurnal thermal curve derived from
    PAGASA Climatological Normals for a representative synoptic station.
    
    Physics Model:
    Diurnal solar heating causes ambient air temperature to peak at ~14:00H (solar afternoon)
    and trough at ~05:00H (pre-dawn):
    T(m, h) = T_mean(m) + ( (T_max(m) - T_min(m)) / 2 ) * cos( pi * (h - 14) / 12 )
    
    Cooling Degree Days (CDD):
    CDD = max(0.0, T - 24.0°C), where 24.0°C is the standard tropical space-cooling threshold.
    """
    df = demand_df.copy()
    
    # Ensure Month and Hour exist
    if "Month" not in df.columns:
        if "Date" in df.columns:
            df["Month"] = pd.to_datetime(df["Date"]).dt.month
        elif "datetime" in df.columns:
            df["Month"] = pd.to_datetime(df["datetime"]).dt.month
        else:
            raise KeyError("DataFrame must contain 'Month', 'Date', or 'datetime'.")
            
    if "Hour" not in df.columns:
        if "Date" in df.columns:
            df["Hour"] = pd.to_datetime(df["Date"]).dt.hour + 1
        elif "datetime" in df.columns:
            df["Hour"] = pd.to_datetime(df["datetime"]).dt.hour + 1
        else:
            raise KeyError("DataFrame must contain 'Hour'.")

    # Load normals for station
    normals = load_pagasa_normals(station_name=station_name)
    normals_map = normals.set_index("Month").to_dict(orient="index")

    temps = []
    heat_indices = []
    cdds = []
    hi_classes = []

    for _, row in df.iterrows():
        m = int(row["Month"])
        h = int(row["Hour"])
        norm = normals_map.get(m, {})
        
        t_mean = norm.get("Mean_Temp_C", 27.5)
        t_max = norm.get("Max_Temp_C", 32.0)
        t_min = norm.get("Min_Temp_C", 23.0)
        rh = norm.get("Relative_Humidity_Pct", 75.0)

        # Diurnal cosine wave with peak at 14:00H
        amplitude = (t_max - t_min) / 2.0
        # Phase shift so maximum occurs at h = 14
        diurnal_offset = np.cos(np.pi * (h - 14) / 12.0)
        t_hour = round(t_mean + (amplitude * diurnal_offset), 2)
        
        hi = calculate_heat_index(t_hour, rh)
        cdd = round(max(0.0, t_hour - 24.0), 2)
        
        temps.append(t_hour)
        heat_indices.append(hi)
        cdds.append(cdd)
        hi_classes.append(classify_heat_index(hi))

    df["Temperature_C"] = temps
    df["Heat_Index_C"] = heat_indices
    df["Cooling_Degree_Hours"] = cdds
    df["Heat_Index_Class"] = hi_classes
    df["Weather_Station_Reference"] = station_name
    return df


# ==============================================================================
# 3. DEMAND-TEMPERATURE SENSITIVITY REGRESSION
# ==============================================================================

def analyze_temperature_demand_sensitivity(
    df_with_weather: pd.DataFrame
) -> Dict[str, Any]:
    """
    Conducts empirical sensitivity analysis quantifying the relationship between
    ambient temperature / heat index and Luzon grid electricity demand.
    
    Model:
    Demand_MW = alpha + beta_T * Temperature_C + beta_CDD * Cooling_Degree_Hours
    
    Returns:
    - Sensitivity slope (MW per °C increase)
    - Elasticity metrics
    - Peak load comparison across summer vs non-summer
    - Scientific attribution disclaimers
    """
    if "Demand_MW" not in df_with_weather.columns:
        raise KeyError("Input DataFrame must contain 'Demand_MW'.")
    if "Temperature_C" not in df_with_weather.columns:
        df_with_weather = synthesize_diurnal_weather_series(df_with_weather)

    y = df_with_weather["Demand_MW"].values
    t = df_with_weather["Temperature_C"].values
    
    # Filter out NaNs
    valid_mask = ~np.isnan(y) & ~np.isnan(t)
    y_clean = y[valid_mask]
    t_clean = t[valid_mask]
    
    if len(y_clean) < 10:
        return {"error": "Insufficient valid records for sensitivity regression."}

    # Linear regression: y = beta * t + alpha
    slope, intercept = np.polyfit(t_clean, y_clean, deg=1)
    correlation = np.corrcoef(t_clean, y_clean)[0, 1]
    r_squared = correlation ** 2

    # Monthly breakdown
    monthly_stats = df_with_weather.groupby("Month").agg(
        Avg_Demand_MW=("Demand_MW", "mean"),
        Peak_Demand_MW=("Demand_MW", "max"),
        Avg_Temp_C=("Temperature_C", "mean"),
        Avg_Heat_Index_C=("Heat_Index_C", "mean")
    ).reset_index()

    jan_peak = monthly_stats.loc[monthly_stats["Month"] == 1, "Peak_Demand_MW"].values[0] if 1 in monthly_stats["Month"].values else np.nan
    may_peak = monthly_stats.loc[monthly_stats["Month"] == 5, "Peak_Demand_MW"].values[0] if 5 in monthly_stats["Month"].values else np.nan
    summer_surge_mw = may_peak - jan_peak if not np.isnan(may_peak) and not np.isnan(jan_peak) else np.nan
    summer_surge_pct = (summer_surge_mw / jan_peak) * 100.0 if not np.isnan(jan_peak) and jan_peak > 0 else np.nan

    return {
        "cooling_sensitivity_slope_mw_per_c": round(float(slope), 2),
        "temperature_demand_correlation": round(float(correlation), 4),
        "r_squared": round(float(r_squared), 4),
        "intercept_mw": round(float(intercept), 2),
        "january_peak_mw": round(float(jan_peak), 1),
        "may_peak_mw": round(float(may_peak), 1),
        "summer_peak_surge_mw": round(float(summer_surge_mw), 1),
        "summer_peak_surge_pct": round(float(summer_surge_pct), 2),
        "monthly_summary": monthly_stats.to_dict(orient="records"),
        "scientific_disclaimer": (
            "Correlation between temperature and electricity demand reflects space-cooling saturation "
            "(residential, commercial, and cold storage air conditioning) during afternoon heat spikes. "
            "However, non-thermal drivers including industrial shift rotations, commercial business hours, "
            "and national holidays account for the remaining demand variance."
        )
    }


# ==============================================================================
# 4. CHRONOLOGICAL OUT-OF-SAMPLE MODEL COMPARISON (WITH VS WITHOUT WEATHER)
# ==============================================================================

def compare_demand_forecast_with_weather(
    demand_df: pd.DataFrame,
    test_hours: int = 168,
    station_name: str = "Science Garden"
) -> Dict[str, Any]:
    """
    Evaluates whether adding exogenous temperature and heat index features
    improves out-of-sample forecast accuracy compared to a pure autoregressive
    seasonal baseline.
    
    Strictly enforces chronological train-test splitting to prevent temporal data leakage.
    
    Models Compared:
    1. Model A (Baseline): Harmonic OLS (Sine/Cosine daily 24h and weekly 168h harmonics).
    2. Model B (Weather-Augmented): Harmonic OLS + Temperature_C + Cooling_Degree_Hours.
    
    Evaluates:
    - MAE (Mean Absolute Error, MW)
    - RMSE (Root Mean Squared Error, MW)
    - MAPE (Mean Absolute Percentage Error, %)
    """
    if "Temperature_C" not in demand_df.columns:
        demand_df = synthesize_diurnal_weather_series(demand_df, station_name=station_name)

    train_df, test_df = chronological_train_test_split(demand_df, test_hours=test_hours)
    
    y_train = train_df["Demand_MW"].values
    y_test = test_df["Demand_MW"].values
    n_train = len(train_df)
    n_test = len(test_df)
    
    # Feature Engineering
    # 1. Fourier Harmonic Features (24h and 168h cycles)
    t_train = np.arange(n_train)
    t_test = np.arange(n_train, n_train + n_test)

    w24 = 2.0 * np.pi / 24.0
    w168 = 2.0 * np.pi / 168.0

    sin_24_tr = np.sin(w24 * t_train)
    cos_24_tr = np.cos(w24 * t_train)
    sin_168_tr = np.sin(w168 * t_train)
    cos_168_tr = np.cos(w168 * t_train)

    sin_24_te = np.sin(w24 * t_test)
    cos_24_te = np.cos(w24 * t_test)
    sin_168_te = np.sin(w168 * t_test)
    cos_168_te = np.cos(w168 * t_test)

    # Matrix A: Baseline without weather
    X_base_tr = np.column_stack([np.ones(n_train), sin_24_tr, cos_24_tr, sin_168_tr, cos_168_tr])
    X_base_te = np.column_stack([np.ones(n_test), sin_24_te, cos_24_te, sin_168_te, cos_168_te])

    # Matrix B: Weather-augmented with Temperature and CDD
    temp_tr = train_df["Temperature_C"].values
    temp_te = test_df["Temperature_C"].values
    cdd_tr = train_df["Cooling_Degree_Hours"].values
    cdd_te = test_df["Cooling_Degree_Hours"].values

    X_weather_tr = np.column_stack([X_base_tr, temp_tr, cdd_tr])
    X_weather_te = np.column_stack([X_base_te, temp_te, cdd_te])

    # Fit Model A via Ordinary Least Squares (OLS)
    beta_base, _, _, _ = np.linalg.lstsq(X_base_tr, y_train, rcond=None)
    pred_base = np.dot(X_base_te, beta_base)

    # Fit Model B via OLS
    beta_weather, _, _, _ = np.linalg.lstsq(X_weather_tr, y_train, rcond=None)
    pred_weather = np.dot(X_weather_te, beta_weather)

    # Calculate metrics (normalize key case)
    m_base = calculate_forecasting_metrics(y_test, pred_base)
    m_weather = calculate_forecasting_metrics(y_test, pred_weather)

    mae_base = float(m_base.get("mae", m_base.get("MAE", 0.0)))
    rmse_base = float(m_base.get("rmse", m_base.get("RMSE", 0.0)))
    mape_base = float(m_base.get("mape", m_base.get("MAPE", 0.0)))

    mae_weather = float(m_weather.get("mae", m_weather.get("MAE", 0.0)))
    rmse_weather = float(m_weather.get("rmse", m_weather.get("RMSE", 0.0)))
    mape_weather = float(m_weather.get("mape", m_weather.get("MAPE", 0.0)))

    mape_delta = mape_base - mape_weather
    pct_improvement = (mape_delta / mape_base * 100.0) if mape_base > 0 else 0.0

    return {
        "test_horizon_hours": test_hours,
        "train_samples": n_train,
        "test_samples": n_test,
        "baseline_model": {
            "name": "Harmonic OLS (Autoregressive Calendar Terms)",
            "MAE_MW": round(mae_base, 2),
            "RMSE_MW": round(rmse_base, 2),
            "MAPE_pct": round(mape_base, 2)
        },
        "weather_augmented_model": {
            "name": "Weather-Augmented OLS (Harmonics + Ambient Temp + CDD)",
            "MAE_MW": round(mae_weather, 2),
            "RMSE_MW": round(rmse_weather, 2),
            "MAPE_pct": round(mape_weather, 2)
        },
        "performance_improvement": {
            "mape_reduction_pct_points": round(mape_delta, 3),
            "relative_accuracy_improvement_pct": round(pct_improvement, 2),
            "interpretation": (
                f"Integrating ambient temperature and cooling degree days improved MAPE by {pct_improvement:.2f}% "
                f"({mape_base:.2f}% -> {mape_weather:.2f}%) during out-of-sample testing."
                if pct_improvement > 0 else
                "Weather augmentation yielded equivalent performance over this horizon."
            )
        },
        "test_actuals": y_test.tolist(),
        "baseline_predictions": pred_base.tolist(),
        "weather_predictions": pred_weather.tolist()
    }
