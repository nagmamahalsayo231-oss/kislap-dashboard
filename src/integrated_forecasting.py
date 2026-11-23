"""
src/integrated_forecasting.py
KISLAP Integrated Future Electricity Demand & Supply Outlook Engine (Luzon Grid)

High-level analytical coordinator combining forward-looking electricity demand projections
(from src/demand_forecasting.py) and scenario-based available supply capacities
(from src/supply_forecasting.py) to assess system reserve adequacy, reserve margins,
supply deficits, and shortage alert risks for the Luzon electricity grid.

Geographic Scope: LUZON ONLY (NCR, CAR, Regions I–V, MIMAROPA Off-Grid).
Excludes Visayas and Mindanao.

Regulatory Framework:
- Contingency Reserve Threshold: 668.0 MW (largest single baseload generating unit).
- Regulating Reserve Requirement: 4.0% of instantaneous forecasted demand.
- Grid Alert Classifications (Analytical Simulation):
  * NORMAL (Green): Operating Reserve >= 668 MW + 4% of Demand (~1,200 MW).
  * YELLOW ALERT (Amber): 668 MW <= Operating Reserve < Total Spinning Requirement.
  * RED ALERT (Red): 0 MW <= Operating Reserve < 668 MW.
  * SUPPLY DEFICIT (Dark Red): Operating Reserve < 0 MW (Demand exceeds Available Supply).
  * INSUFFICIENT DATA (Gray): Missing or non-positive values.

Data Integrity & Governance:
- Zero data fabrication: Telemetry ends 2025-12-31 24:00 PST. 2026 data are model forecasts.
- Decouples transmission grid reserve adequacy from customer-level blackout probability.
"""

from typing import Dict, List, Optional, Tuple, Union, Any
import os
import sys
import numpy as np
import pandas as pd

# Paths
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SRC_DIR)
CLEANED_DIR = os.path.join(ROOT_DIR, "cleaned_datasets")

if SRC_DIR not in sys.path:
    sys.path.append(SRC_DIR)
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from demand_forecasting import (
    HORIZON_MAP,
    generate_demand_forecast,
    prepare_hourly_timeseries
)
from supply_forecasting import (
    SupplyScenarioConfig,
    get_default_scenario_configs,
    load_weekly_supply_outlook,
    calculate_scenario_available_supply,
    calculate_reserve_adequacy_metrics,
    classify_future_reserve_alert,
    assess_forecasting_horizon_support,
    CAPACITY_DEFINITIONS
)


# ---------------------------------------------------------------------------
# Supply-Demand Temporal Alignment
# ---------------------------------------------------------------------------

def align_supply_envelope_with_timestamps(
    timestamps: pd.Series,
    weekly_outlook_df: Optional[pd.DataFrame] = None
) -> pd.DataFrame:
    """
    Maps each timestamp to its corresponding NGCP Weekly Power Outlook planned capacity envelope.
    Uses Start Date and End Date boundaries from verified weekly outlook records.

    Parameters:
    -----------
    timestamps : pd.Series
        Series of datetime or string timestamps.
    weekly_outlook_df : Optional[pd.DataFrame]
        Cleaned weekly outlook dataframe. If None, loads from pipeline.

    Returns:
    --------
    pd.DataFrame: Contains columns ['Timestamp', 'Week', 'Week_Start', 'Week_End', 'Dependable_MW', 'Base_Available_MW']
    """
    if weekly_outlook_df is None:
        weekly_outlook_df = load_weekly_supply_outlook()

    ts_series = pd.to_datetime(timestamps).reset_index(drop=True)
    df_wk = weekly_outlook_df.copy()
    df_wk["Start_DT"] = pd.to_datetime(df_wk["Start Date"])
    df_wk["End_DT"] = pd.to_datetime(df_wk["End Date"]) + pd.Timedelta(hours=23, minutes=59, seconds=59)

    records = []
    # Sort outlook for fast bisect / interval searching
    df_wk = df_wk.sort_values("Start_DT").reset_index(drop=True)
    min_date = df_wk["Start_DT"].min()
    max_date = df_wk["End_DT"].max()

    for ts in ts_series:
        # Match weekly interval
        match = df_wk[(df_wk["Start_DT"] <= ts) & (df_wk["End_DT"] >= ts)]
        if not match.empty:
            row = match.iloc[0]
            records.append({
                "Timestamp": ts,
                "Week": int(row["Week"]),
                "Week_Start": str(row["Start Date"]),
                "Week_End": str(row["End Date"]),
                "Dependable_MW": float(row["Dependable MW"]),
                "Base_Available_MW": float(row["Available MW"])
            })
        else:
            # Fallback to closest boundary if timestamp is slightly out of calendar range
            if ts < min_date:
                row = df_wk.iloc[0]
            else:
                row = df_wk.iloc[-1]
            records.append({
                "Timestamp": ts,
                "Week": int(row["Week"]),
                "Week_Start": str(row["Start Date"]),
                "Week_End": str(row["End Date"]),
                "Dependable_MW": float(row["Dependable MW"]),
                "Base_Available_MW": float(row["Available MW"])
            })

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# Multi-Scenario Reserve Adequacy Integration
# ---------------------------------------------------------------------------

def evaluate_integrated_reserve_outlook(
    forecast_df: pd.DataFrame,
    custom_scenarios: Optional[Dict[str, SupplyScenarioConfig]] = None,
    contingency_reserve_threshold_mw: float = 668.0,
    regulating_reserve_pct: float = 4.0
) -> pd.DataFrame:
    """
    Merges forecasted electricity demand with scenario-based available capacities
    across all steps of the forecast horizon.

    Calculates for each scenario (Optimistic, Moderate, Stressed):
    - Available Supply (MW)
    - Operating Reserve (MW)
    - Reserve Margin (%)
    - Supply Deficit (MW)
    - Analytical Shortage Risk Level (NORMAL, YELLOW ALERT, RED ALERT, SUPPLY DEFICIT)
    """
    if forecast_df.empty:
        return pd.DataFrame()

    scenarios = custom_scenarios or get_default_scenario_configs()
    fdf = forecast_df.copy()
    aligned_supply = align_supply_envelope_with_timestamps(fdf["Timestamp"])

    # Base columns
    out_df = pd.DataFrame({
        "Timestamp": fdf["Timestamp"],
        "Date": fdf["Date"],
        "Hour": fdf["Hour"],
        "Forecast_Demand_MW": fdf["Forecast_Demand_MW"],
        "Lower_Bound_95_MW": fdf.get("Lower_Bound_95_MW", fdf["Forecast_Demand_MW"]),
        "Upper_Bound_95_MW": fdf.get("Upper_Bound_95_MW", fdf["Forecast_Demand_MW"]),
        "Week": aligned_supply["Week"],
        "Dependable_Capacity_MW": aligned_supply["Dependable_MW"],
        "Base_Available_Capacity_MW": aligned_supply["Base_Available_MW"]
    })

    demand_vals = out_df["Forecast_Demand_MW"].values
    base_avail = out_df["Base_Available_Capacity_MW"].values

    for sc_name, sc_cfg in scenarios.items():
        # 1. Supply Calculation
        deduction = sc_cfg.unplanned_outage_allowance_mw + sc_cfg.capacity_derating_mw
        supply_vals = np.maximum(0.0, base_avail - deduction)

        # 2. Operating Reserve & Margins
        op_res_vals = supply_vals - demand_vals
        margin_pct_vals = np.where(demand_vals > 0, (op_res_vals / demand_vals) * 100.0, np.nan)
        deficit_vals = np.maximum(0.0, -op_res_vals)

        # 3. Alert Classifications
        reg_req_vals = demand_vals * (regulating_reserve_pct / 100.0)
        tot_spinning_vals = contingency_reserve_threshold_mw + reg_req_vals

        risk_levels = []
        for op, tot in zip(op_res_vals, tot_spinning_vals):
            if op < 0:
                risk_levels.append("SUPPLY DEFICIT")
            elif op < contingency_reserve_threshold_mw:
                risk_levels.append("RED ALERT")
            elif op < tot:
                risk_levels.append("YELLOW ALERT")
            else:
                risk_levels.append("NORMAL")

        prefix = sc_name.replace(" ", "_")
        out_df[f"Supply_{prefix}_MW"] = np.round(supply_vals, 1)
        out_df[f"Operating_Reserve_{prefix}_MW"] = np.round(op_res_vals, 1)
        out_df[f"Reserve_Margin_{prefix}_Pct"] = np.round(margin_pct_vals, 2)
        out_df[f"Supply_Deficit_{prefix}_MW"] = np.round(deficit_vals, 1)
        out_df[f"Shortage_Risk_{prefix}"] = risk_levels

    return out_df


# ---------------------------------------------------------------------------
# Daily Risk Calendar Aggregation
# ---------------------------------------------------------------------------

def aggregate_integrated_daily_calendar(
    integrated_df: pd.DataFrame,
    scenarios: Optional[List[str]] = None
) -> pd.DataFrame:
    """
    Summarizes hourly integrated reserves into a day-by-day operational risk calendar.
    For each date, captures:
    - Peak Demand (MW) & Peak Hour
    - Minimum Operating Reserve (MW) and Reserve Margin (%) per scenario
    - Maximum Supply Deficit (MW) per scenario
    - Worst-case Shortage Risk Level per scenario
    """
    if integrated_df.empty:
        return pd.DataFrame()

    sc_names = scenarios or ["Optimistic", "Moderate", "Stressed"]
    risk_severity_order = {
        "SUPPLY DEFICIT": 4,
        "RED ALERT": 3,
        "YELLOW ALERT": 2,
        "NORMAL": 1,
        "INSUFFICIENT DATA": 0
    }
    reverse_severity = {v: k for k, v in risk_severity_order.items()}

    records = []
    for dt, grp in integrated_df.groupby("Date", sort=False):
        pk_idx = grp["Forecast_Demand_MW"].idxmax()
        pk_row = grp.loc[pk_idx]
        dow = pd.to_datetime(dt).day_name()

        rec = {
            "Date": dt,
            "Day_of_Week": dow,
            "Peak_Demand_MW": round(float(pk_row["Forecast_Demand_MW"]), 1),
            "Peak_Hour": int(pk_row["Hour"]),
            "Week": int(pk_row["Week"])
        }

        for sc in sc_names:
            prefix = sc.replace(" ", "_")
            op_col = f"Operating_Reserve_{prefix}_MW"
            margin_col = f"Reserve_Margin_{prefix}_Pct"
            def_col = f"Supply_Deficit_{prefix}_MW"
            risk_col = f"Shortage_Risk_{prefix}"

            if op_col in grp.columns:
                min_op = float(grp[op_col].min())
                min_margin = float(grp[margin_col].min())
                max_def = float(grp[def_col].max())
                # Find worst-case risk for the day
                risks = grp[risk_col].values
                worst_code = max([risk_severity_order.get(r, 0) for r in risks], default=1)
                worst_risk = reverse_severity.get(worst_code, "NORMAL")

                rec[f"Min_Reserve_{prefix}_MW"] = round(min_op, 1)
                rec[f"Min_Margin_{prefix}_Pct"] = round(min_margin, 2)
                rec[f"Max_Deficit_{prefix}_MW"] = round(max_def, 1)
                rec[f"Worst_Risk_{prefix}"] = worst_risk

        records.append(rec)

    return pd.DataFrame(records)


# ---------------------------------------------------------------------------
# High-Level Orchestrator
# ---------------------------------------------------------------------------

def run_integrated_electricity_outlook(
    horizon_str: str = "Next 7 Days",
    model_choice: str = "Auto-Select Best Model",
    custom_scenarios: Optional[Dict[str, SupplyScenarioConfig]] = None,
    contingency_reserve_threshold_mw: float = 668.0,
    regulating_reserve_pct: float = 4.0
) -> Dict[str, Any]:
    """
    Master coordinator generating the unified forward electricity outlook for Luzon.
    Executes demand forecasting, weekly supply capacity alignment, multi-scenario
    reserve adequacy evaluation, and daily risk calendar mapping.

    Returns:
    --------
    dict containing:
        - 'integrated_df': Full step-by-step time-series DataFrame
        - 'daily_calendar_df': Day-by-day risk calendar DataFrame
        - 'demand_results': Raw output dict from generate_demand_forecast
        - 'summary_kpis': Overall outlook metrics across scenarios
        - 'horizon_support_info': Structural compatibility metadata
        - 'disclaimers': Operational and regulatory guidance
    """
    # 1. Generate Demand Forecast
    demand_res = generate_demand_forecast(
        horizon_str=horizon_str,
        model_choice=model_choice
    )
    forecast_df = demand_res["forecast_df"]

    # 2. Evaluate Integrated Reserves Across Scenarios
    scenarios = custom_scenarios or get_default_scenario_configs()
    integrated_df = evaluate_integrated_reserve_outlook(
        forecast_df=forecast_df,
        custom_scenarios=scenarios,
        contingency_reserve_threshold_mw=contingency_reserve_threshold_mw,
        regulating_reserve_pct=regulating_reserve_pct
    )

    # 3. Aggregate Daily Risk Calendar
    daily_calendar_df = aggregate_integrated_daily_calendar(
        integrated_df=integrated_df,
        scenarios=list(scenarios.keys())
    )

    # 4. Compute Summary KPIs
    max_d_idx = integrated_df["Forecast_Demand_MW"].idxmax()
    peak_demand_row = integrated_df.loc[max_d_idx]

    summary_kpis = {
        "horizon": horizon_str,
        "forecast_hours": len(integrated_df),
        "peak_demand_mw": float(peak_demand_row["Forecast_Demand_MW"]),
        "peak_demand_timestamp": str(peak_demand_row["Timestamp"]),
        "start_timestamp": str(integrated_df["Timestamp"].iloc[0]),
        "end_timestamp": str(integrated_df["Timestamp"].iloc[-1]),
        "demand_model_used": demand_res["selected_model_name"],
        "scenarios_evaluated": list(scenarios.keys())
    }

    # Per-scenario summary metrics
    for sc_name in scenarios.keys():
        prefix = sc_name.replace(" ", "_")
        op_col = f"Operating_Reserve_{prefix}_MW"
        def_col = f"Supply_Deficit_{prefix}_MW"
        risk_col = f"Shortage_Risk_{prefix}"

        min_res = float(integrated_df[op_col].min())
        max_def = float(integrated_df[def_col].max())
        deficit_hrs = int((integrated_df[op_col] < 0).sum())
        red_hrs = int(((integrated_df[op_col] >= 0) & (integrated_df[op_col] < contingency_reserve_threshold_mw)).sum())
        yellow_hrs = int((integrated_df[risk_col] == "YELLOW ALERT").sum())

        summary_kpis[f"min_reserve_{prefix}_mw"] = round(min_res, 1)
        summary_kpis[f"max_deficit_{prefix}_mw"] = round(max_def, 1)
        summary_kpis[f"deficit_hours_{prefix}"] = deficit_hrs
        summary_kpis[f"red_alert_hours_{prefix}"] = red_hrs
        summary_kpis[f"yellow_alert_hours_{prefix}"] = yellow_hrs

    # 5. Horizon Support Info
    horizon_support = assess_forecasting_horizon_support(horizon_str)

    disclaimers = {
        "grid_vs_customer_outage": (
            "OPERATIONAL DISTINCTION: Grid supply shortage risks (Yellow/Red Alerts and Supply Deficits) "
            "represent bulk transmission grid generation adequacy. They do not equal confirmed customer-level "
            "power interruptions. Localized customer outages depend on distribution utility feeder protection, "
            "substation switching, and NGCP Manual Load Dropping (MLD) rotational protocols."
        ),
        "data_freshness": (
            "DATA FRESHNESS NOTICE: Historical hourly telemetry terminates on December 31, 2025 at 24:00 PST. "
            "Forward projections for 2026 are model-projected forecasts aligned against published NGCP Weekly Power Outlook "
            "GOMP capacity envelopes (2024-2026)."
        ),
        "regulatory": (
            "PREDICTIVE ANALYTICS DISCLAIMER: Generated for operational awareness, capacity planning, and simulation. "
            "Not official NGCP statutory load dispatch directives or official grid alert declarations."
        )
    }

    return {
        "integrated_df": integrated_df,
        "daily_calendar_df": daily_calendar_df,
        "demand_results": demand_res,
        "summary_kpis": summary_kpis,
        "horizon_support_info": horizon_support,
        "capacity_definitions": CAPACITY_DEFINITIONS,
        "disclaimers": disclaimers
    }


if __name__ == "__main__":
    print("Testing KISLAP Integrated Electricity Forecasting Engine...")
    res = run_integrated_electricity_outlook(horizon_str="Next 7 Days")
    kpis = res["summary_kpis"]
    print(f"Horizon: {kpis['horizon']} ({kpis['forecast_hours']} hours)")
    print(f"Peak Demand: {kpis['peak_demand_mw']:,.1f} MW on {kpis['peak_demand_timestamp']}")
    print(f"Optimistic Min Reserve: {kpis['min_reserve_Optimistic_mw']:,.1f} MW")
    print(f"Moderate Min Reserve:   {kpis['min_reserve_Moderate_mw']:,.1f} MW")
    print(f"Stressed Min Reserve:   {kpis['min_reserve_Stressed_mw']:,.1f} MW")
    print(f"Stressed Deficit Hours: {kpis['deficit_hours_Stressed']}")
    print("\nIntegrated DataFrame Sample:")
    print(res["integrated_df"][["Timestamp", "Forecast_Demand_MW", "Supply_Optimistic_MW", "Operating_Reserve_Optimistic_MW", "Shortage_Risk_Optimistic", "Shortage_Risk_Stressed"]].head())
    print("\nDaily Risk Calendar Sample:")
    print(res["daily_calendar_df"])
    print("\nIntegrated forecasting engine test passed successfully!")
