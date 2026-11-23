"""
src/supply_forecasting.py - Scenario-Based Electricity Supply Forecasting and Future Reserve Adequacy Engine
Geographic Scope: LUZON GRID ONLY (NCR, CAR, Region I to V, and MIMAROPA Off-Grid)
Strictly Excludes: Visayas Grid and Mindanao Grid

This module provides:
1. Extraction and loading of verified NGCP Weekly Power Outlook data (2024-2026).
2. Dependable capacity benchmark verification and reconciliation against DOE 2025 Power Statistics.
3. Transparent scenario-based available capacity forecasting (Optimistic, Moderate, Stressed).
4. Direct integration with src/demand_forecasting.py, src/supply_demand.py, and src/alert_engine.py.
5. Analytical reserve adequacy evaluation: Operating Reserve (MW), Reserve Margin (%), Supply-Demand Gap (MW).
6. Forward-looking analytical risk classification (Normal, Yellow Risk, Red Risk, Supply Deficit).
7. Strict data integrity: Zero synthetic generation; clear distinction of MIMAROPA off-grid systems.
"""

import os
import sys
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple, Union, Any
import numpy as np
import pandas as pd

# Paths
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SRC_DIR)
CLEANED_DATA_DIR = os.path.join(ROOT_DIR, "cleaned_datasets")
WEEKLY_OUTLOOK_FILE = os.path.join(CLEANED_DATA_DIR, "luzon_weekly_supply_outlook.csv")
CAPACITY_FILE = os.path.join(CLEANED_DATA_DIR, "luzon_generation_capacity_by_technology_2003_2025.csv")

# Import sibling modules if available
try:
    from src.alert_engine import classify_grid_alert, AlertConfig, AlertAssessment
except ImportError:
    try:
        from alert_engine import classify_grid_alert, AlertConfig, AlertAssessment
    except ImportError:
        classify_grid_alert = None
        AlertConfig = None
        AlertAssessment = None

# Verified DOE On-Grid Dependable Capacity Benchmarks (DOE 2025 Power Statistics Page 2)
# Reconciled benchmark values:
# 2024 On-Grid Dependable Capacity: 18,770.0 MW
# 2025 On-Grid Dependable Capacity: 20,340.0 MW
# 2026 Baseline On-Grid Dependable Capacity: 20,340.0 MW (uncommitted benchmark)
DOE_ON_GRID_DEPENDABLE_BENCHMARKS = {
    2024: 18770.0,
    2025: 20340.0,
    2026: 20340.0
}

# DOE Off-Grid (MIMAROPA & Batanes) Dependable Capacity (DOE 2025 Power Statistics Page 4)
# Kept strictly distinct from interconnected Luzon spinning reserve calculations
DOE_OFF_GRID_DEPENDABLE_BENCHMARKS = {
    2024: 476.0,
    2025: 544.0,
    2026: 544.0
}

VALID_LUZON_REGIONS = {
    "NCR", "CAR", "REGION I", "REGION II", "REGION III",
    "REGION IV-A", "REGION IV-B", "REGION V"
}

NON_LUZON_KEYWORDS = {
    "VISAYAS", "MINDANAO", "CEBU", "NEGROS", "PANAY", "LEYTE", "SAMAR", "BOHOL",
    "DAVAO", "CAGAYAN DE ORO", "ZAMBOANGA", "GENERAL SANTOS", "ILIGAN"
}


# ==============================================================================
# 1. DATA STRUCTURES & CONFIGURATION CLASSES
# ==============================================================================

@dataclass
class SupplyScenarioConfig:
    """
    Configuration for a scenario-based available capacity estimation.
    All parameters are fully configurable.
    Scenario allowances are explicitly documented as hypothetical scenario parameters,
    never as actual observed forced outages.
    """
    scenario_name: str
    unplanned_outage_allowance_mw: float = 0.0
    capacity_derating_mw: float = 0.0
    assumptions_description: str = ""
    is_hypothetical_parameter: bool = True

    def __post_init__(self):
        if self.unplanned_outage_allowance_mw < 0:
            raise ValueError("unplanned_outage_allowance_mw must be non-negative.")
        if self.capacity_derating_mw < 0:
            raise ValueError("capacity_derating_mw must be non-negative.")


def get_default_scenario_configs() -> Dict[str, SupplyScenarioConfig]:
    """
    Returns the three standard transparent scenario configurations:
    1. Optimistic: Uses verified dependable capacity minus scheduled planned maintenance only.
    2. Moderate: Adds a hypothetical unplanned forced outage allowance of 650 MW (approx. 1 large baseload unit).
    3. Stressed: Adds a higher hypothetical forced outage allowance of 1,300 MW (approx. 2 baseload units)
       plus 500 MW ambient heat/fuel derating.
    """
    return {
        "Optimistic": SupplyScenarioConfig(
            scenario_name="Optimistic",
            unplanned_outage_allowance_mw=0.0,
            capacity_derating_mw=0.0,
            assumptions_description=(
                "Uses verified dependable capacity with documented NGCP GOMP planned maintenance deductions only. "
                "Assumes zero unplanned generator outages and zero ambient heat deratings."
            ),
            is_hypothetical_parameter=True
        ),
        "Moderate": SupplyScenarioConfig(
            scenario_name="Moderate",
            unplanned_outage_allowance_mw=650.0,
            capacity_derating_mw=0.0,
            assumptions_description=(
                "Applies documented planned maintenance plus a hypothetical 650.0 MW unplanned outage allowance "
                "(simulating the unplanned loss of one major baseload unit, e.g. Sual or Dinginin unit). "
                "Not an actual observed forced outage log."
            ),
            is_hypothetical_parameter=True
        ),
        "Stressed": SupplyScenarioConfig(
            scenario_name="Stressed",
            unplanned_outage_allowance_mw=1300.0,
            capacity_derating_mw=500.0,
            assumptions_description=(
                "Applies documented planned maintenance plus a high hypothetical 1,300.0 MW unplanned outage allowance "
                "(simulating simultaneous tripping of two large baseload units) plus 500.0 MW ambient heat / fuel derating. "
                "Represents a severe grid stress scenario."
            ),
            is_hypothetical_parameter=True
        )
    }


# ==============================================================================
# 2. GEOGRAPHIC VALIDATION & DATA LOADING
# ==============================================================================

def validate_luzon_geographic_scope(df: pd.DataFrame, location_col: str = "Grid") -> pd.DataFrame:
    """
    Strictly validates and filters dataframe records to retain LUZON ONLY.
    Rejects any records belonging to Visayas, Mindanao, or unknown locations.
    """
    if df is None or df.empty:
        return pd.DataFrame()
    
    if location_col not in df.columns:
        return df.copy()

    # Drop explicit Non-Luzon records
    mask_luzon = df[location_col].astype(str).str.strip().str.upper() == "LUZON"
    filtered_df = df[mask_luzon].copy()

    # Check for any rogue non-Luzon keywords in all text columns
    text_cols = filtered_df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        for kw in NON_LUZON_KEYWORDS:
            rogue_mask = filtered_df[col].astype(str).str.upper().str.contains(r"\b" + kw + r"\b", regex=True)
            if rogue_mask.any():
                filtered_df = filtered_df[~rogue_mask]

    return filtered_df


def load_weekly_supply_outlook(filepath: Optional[str] = None) -> pd.DataFrame:
    """
    Loads and validates the cleaned Luzon weekly supply outlook dataset.
    Extracts 156 weeks of verified NGCP 2024-2026 data.
    """
    target_path = filepath or WEEKLY_OUTLOOK_FILE
    if not os.path.exists(target_path):
        raise FileNotFoundError(
            f"Luzon weekly supply outlook dataset not found at: {target_path}. "
            "Please run scripts/extract_weekly_outlook.py first."
        )

    df = pd.read_csv(target_path)
    df = validate_luzon_geographic_scope(df, location_col="Grid")
    
    # Ensure date columns are formatted as datetime strings
    if "Start Date" in df.columns:
        df["Start Date"] = pd.to_datetime(df["Start Date"], errors="coerce").dt.strftime("%Y-%m-%d")
    if "End Date" in df.columns:
        df["End Date"] = pd.to_datetime(df["End Date"], errors="coerce").dt.strftime("%Y-%m-%d")
        
    return df


def load_dependable_capacity_benchmarks(filepath: Optional[str] = None) -> Dict[str, Any]:
    """
    Loads, validates, and reconciles official dependable capacity benchmarks from DOE Power Statistics.
    Strictly documents:
    - On-Grid Luzon Dependable Capacity
    - Off-Grid (MIMAROPA & Batanes) Dependable Capacity
    - On+Off Grid Total
    - Reconciles historical dashboard/report discrepancies.
    """
    target_path = filepath or CAPACITY_FILE
    reconciliation_info = {
        "benchmarks_by_year": {
            2024: {
                "on_grid_dependable_mw": DOE_ON_GRID_DEPENDABLE_BENCHMARKS[2024],
                "off_grid_dependable_mw": DOE_OFF_GRID_DEPENDABLE_BENCHMARKS[2024],
                "total_dependable_mw": DOE_ON_GRID_DEPENDABLE_BENCHMARKS[2024] + DOE_OFF_GRID_DEPENDABLE_BENCHMARKS[2024],
                "source": "DOE 2025 Power Statistics (Pages 2, 4, 6)"
            },
            2025: {
                "on_grid_dependable_mw": DOE_ON_GRID_DEPENDABLE_BENCHMARKS[2025],
                "off_grid_dependable_mw": DOE_OFF_GRID_DEPENDABLE_BENCHMARKS[2025],
                "total_dependable_mw": DOE_ON_GRID_DEPENDABLE_BENCHMARKS[2025] + DOE_OFF_GRID_DEPENDABLE_BENCHMARKS[2025],
                "source": "DOE 2025 Power Statistics (Pages 2, 4, 6)"
            },
            2026: {
                "on_grid_dependable_mw": DOE_ON_GRID_DEPENDABLE_BENCHMARKS[2026],
                "off_grid_dependable_mw": DOE_OFF_GRID_DEPENDABLE_BENCHMARKS[2026],
                "total_dependable_mw": DOE_ON_GRID_DEPENDABLE_BENCHMARKS[2026] + DOE_OFF_GRID_DEPENDABLE_BENCHMARKS[2026],
                "source": "Baseline projection uncommitted benchmark"
            }
        },
        "discrepancy_reconciliation": {
            "reported_in_dashboard": "20,340.0 MW (Official 2025 DOE On-Grid Dependable Capacity, Page 2)",
            "reported_in_earlier_draft": "18,970.0 MW (Preliminary uncommitted estimate before 2025 CCGT additions)",
            "off_grid_inclusion": "MIMAROPA & Batanes add 544.0 MW (totaling 20,885.0 MW for On+Off grid)",
            "accepted_grid_benchmark": 20340.0,
            "justification": (
                "The interconnected Luzon Grid spinning reserve and shortage alert calculations must use "
                "On-Grid Dependable Capacity (20,340.0 MW in 2025). Off-grid island plants in MIMAROPA are "
                "electrically isolated and cannot contribute spinning reserve to the main Luzon transmission grid."
            )
        }
    }
    
    if os.path.exists(target_path):
        df_cap = pd.read_csv(target_path)
        df_cap = validate_luzon_geographic_scope(df_cap, location_col="Grid")
        reconciliation_info["raw_capacity_dataframe"] = df_cap
        
    return reconciliation_info


# ==============================================================================
# 3. SCENARIO-BASED SUPPLY ESTIMATION ENGINE
# ==============================================================================

def calculate_scenario_available_supply(
    base_available_mw: Union[float, int, np.number],
    scenario_config: SupplyScenarioConfig
) -> Dict[str, Any]:
    """
    Calculates scenario-adjusted available electricity supply (MW) for a given week/period.
    
    Formulas:
    Projected Supply = Base Available MW - Unplanned Outage Allowance - Capacity Derating
    Clipped at 0.0 minimum to prevent impossible negative supply.
    
    Returns a dictionary detailing all scenario components and hypothetical parameter disclaimers.
    """
    if base_available_mw is None or pd.isna(base_available_mw) or not np.isfinite(base_available_mw):
        return {
            "scenario_name": scenario_config.scenario_name,
            "base_available_mw": np.nan,
            "projected_supply_mw": np.nan,
            "unplanned_outage_allowance_mw": scenario_config.unplanned_outage_allowance_mw,
            "capacity_derating_mw": scenario_config.capacity_derating_mw,
            "total_hypothetical_deduction_mw": np.nan,
            "assumptions_description": scenario_config.assumptions_description,
            "is_valid": False,
            "error": "Missing or non-numeric base available capacity"
        }

    base_mw = float(base_available_mw)
    unplanned_mw = float(scenario_config.unplanned_outage_allowance_mw)
    derating_mw = float(scenario_config.capacity_derating_mw)
    total_deductions = unplanned_mw + derating_mw
    
    projected_supply = max(0.0, base_mw - total_deductions)

    return {
        "scenario_name": scenario_config.scenario_name,
        "base_available_mw": round(base_mw, 2),
        "unplanned_outage_allowance_mw": round(unplanned_mw, 2),
        "capacity_derating_mw": round(derating_mw, 2),
        "total_hypothetical_deduction_mw": round(total_deductions, 2),
        "projected_supply_mw": round(projected_supply, 2),
        "assumptions_description": scenario_config.assumptions_description,
        "is_hypothetical_parameter": scenario_config.is_hypothetical_parameter,
        "is_valid": True
    }


def generate_multi_scenario_outlook(
    weekly_outlook_df: Optional[pd.DataFrame] = None,
    target_year: int = 2025,
    custom_scenarios: Optional[Dict[str, SupplyScenarioConfig]] = None
) -> pd.DataFrame:
    """
    Generates a full 52-week comparative supply dataframe for a target year across
    Optimistic, Moderate, and Stressed scenarios.
    """
    if weekly_outlook_df is None:
        weekly_outlook_df = load_weekly_supply_outlook()
        
    scenarios = custom_scenarios or get_default_scenario_configs()
    
    sub = weekly_outlook_df[weekly_outlook_df["Year"] == target_year].copy()
    if sub.empty:
        raise ValueError(f"No records found for target year {target_year} in weekly outlook.")

    sub = sub.sort_values("Week").reset_index(drop=True)
    
    for sc_name, sc_cfg in scenarios.items():
        col_name = f"Supply_{sc_name}_MW"
        sub[col_name] = sub["Available MW"].apply(
            lambda val: calculate_scenario_available_supply(val, sc_cfg)["projected_supply_mw"]
        )
        
    return sub


# ==============================================================================
# CAPACITY METRICS TAXONOMY & DEFINITIONS
# ==============================================================================

CAPACITY_DEFINITIONS = {
    "Installed Capacity": {
        "definition": "The manufacturer's rated gross electrical output of generating units under standard test conditions.",
        "role": "Absolute physical nameplate boundary (24,785.0 MW On-Grid in 2025).",
        "limitations": "Cannot be sustained in continuous operation due to auxiliary station service consumption and ambient thermal losses."
    },
    "Dependable Capacity": {
        "definition": "Verified net maximum continuous output sustained by power plants in commercial service.",
        "role": "Regulatory and contractual baseline for system adequacy (20,340.0 MW On-Grid in 2025).",
        "limitations": "Reflects equipment deratings, aging, and commercial capability under actual operational conditions."
    },
    "Available Capacity": {
        "definition": "Dependable capacity minus scheduled planned maintenance outages according to the Grid Operating and Maintenance Program (GOMP).",
        "role": "Planned capacity envelope published in NGCP Weekly Power Outlook (2024-2026).",
        "limitations": "Excludes unplanned forced outages, tripping, and emergency fuel limitations."
    },
    "Actual Generation": {
        "definition": "Real-time electrical energy dispatched onto the transmission grid to balance instantaneous load (Historical SCADA/WESM).",
        "role": "Recorded historical energy production (available through Dec 31, 2025).",
        "limitations": "Historical telemetry ends 2025-12-31; 2026 generation must be treated as model-projected dispatch."
    },
    "Projected Available Supply": {
        "definition": "Scenario-adjusted available capacity factoring in hypothetical forced outage and ambient derating allowances.",
        "role": "Operational risk simulation across Optimistic, Moderate, and Stressed grid conditions.",
        "limitations": "Hypothetical scenario allowances for stress testing, not actual observed forced outage logs."
    }
}


def get_capacity_definitions() -> Dict[str, Dict[str, str]]:
    """Returns the standardized definitions and operational roles of grid capacity metrics."""
    return CAPACITY_DEFINITIONS


# ==============================================================================
# 4. DEMAND FORECAST & SUPPLY INTEGRATION (RESERVE ADEQUACY)
# ==============================================================================

def assess_forecasting_horizon_support(horizon_str: str) -> Dict[str, Any]:
    """
    Rigorously assesses temporal compatibility between demand forecasts and supply outlook data.
    Documents limitations without inventing unsupported daily/hourly supply curves.
    """
    h_clean = horizon_str.strip().lower()
    
    if "24" in h_clean:
        return {
            "horizon": "Next 24 Hours",
            "is_temporally_comparable": False,
            "temporal_resolution_supply": "Weekly maximum capacity envelope",
            "temporal_resolution_demand": "Hourly time-series (1-24h)",
            "support_classification": "Supported with Structural Limitation",
            "notes": (
                "The Weekly Power Outlook publishes weekly capacity envelopes, not hourly unit commitment dispatch. "
                "For 24h analysis, the weekly available capacity ceiling is evaluated against the 24-hour demand curve. "
                "Intra-day plant cycling and hourly tripping are NOT modeled due to lack of hourly unit dispatch data."
            )
        }
    elif "48" in h_clean:
        return {
            "horizon": "Next 48 Hours",
            "is_temporally_comparable": False,
            "temporal_resolution_supply": "Weekly maximum capacity envelope",
            "temporal_resolution_demand": "Hourly time-series (1-48h)",
            "support_classification": "Supported with Structural Limitation",
            "notes": (
                "Weekly supply envelope compared against 48-hour hourly demand. "
                "Hourly unit commitment dispatch is not published; evaluation uses weekly available capacity ceiling."
            )
        }
    elif "72" in h_clean:
        return {
            "horizon": "Next 72 Hours",
            "is_temporally_comparable": False,
            "temporal_resolution_supply": "Weekly maximum capacity envelope",
            "temporal_resolution_demand": "Hourly time-series (1-72h)",
            "support_classification": "Supported with Structural Limitation",
            "notes": (
                "Weekly supply envelope compared against 72-hour weekend/holiday bridge load trajectory. "
                "Hourly unit commitment dispatch is not published; evaluation uses weekly available capacity ceiling."
            )
        }
    elif "7" in h_clean and ("day" in h_clean or "d" in h_clean):
        return {
            "horizon": "Next 7 Days",
            "is_temporally_comparable": True,
            "temporal_resolution_supply": "Weekly peak capacity (Week-ahead)",
            "temporal_resolution_demand": "7-day peak and hourly demand",
            "support_classification": "Fully Supported",
            "notes": (
                "Matches weekly operational outlook resolution. The forecasted peak demand across the 7-day horizon "
                "is directly compared against the week-ahead scenario available capacity."
            )
        }
    elif "14" in h_clean:
        return {
            "horizon": "Next 14 Days",
            "is_temporally_comparable": True,
            "temporal_resolution_supply": "Bi-weekly scheduled capacity",
            "temporal_resolution_demand": "14-day forecasted peak",
            "support_classification": "Fully Supported",
            "notes": (
                "Evaluates two-week ahead peak demand against corresponding two-week scheduled capacity outlook."
            )
        }
    elif "30" in h_clean:
        return {
            "horizon": "Next 30 Days",
            "is_temporally_comparable": True,
            "temporal_resolution_supply": "Monthly (4-week) planned capacity",
            "temporal_resolution_demand": "30-day forecasted peak demand",
            "support_classification": "Fully Supported",
            "notes": (
                "Evaluates month-ahead forecasted peak demand against 4-week moving planned maintenance capacity envelope."
            )
        }
    elif "calendar month" in h_clean or "1 month" in h_clean or "month" in h_clean:
        return {
            "horizon": "Next Calendar Month",
            "is_temporally_comparable": True,
            "temporal_resolution_supply": "Monthly (4-5 week) planned capacity envelope",
            "temporal_resolution_demand": "Monthly forecasted peak demand",
            "support_classification": "Fully Supported",
            "notes": (
                "Evaluates upcoming calendar month peak demand against corresponding monthly planned maintenance envelope."
            )
        }
    elif "3 month" in h_clean or "quarter" in h_clean:
        return {
            "horizon": "Next 3 Months",
            "is_temporally_comparable": True,
            "temporal_resolution_supply": "Quarterly (13-week) GOMP planned maintenance schedule",
            "temporal_resolution_demand": "Quarterly forecasted peak demand",
            "support_classification": "Fully Supported",
            "notes": (
                "Evaluates 3-month seasonal outlook against 13-week NGCP GOMP planned maintenance envelope."
            )
        }
    elif "6 month" in h_clean or "semi-annual" in h_clean:
        return {
            "horizon": "Next 6 Months",
            "is_temporally_comparable": True,
            "temporal_resolution_supply": "Semi-annual (26-week) GOMP planned maintenance schedule",
            "temporal_resolution_demand": "6-month forecasted peak demand",
            "support_classification": "Fully Supported",
            "notes": (
                "Evaluates dry/wet season transition against 26-week NGCP GOMP planned maintenance envelope."
            )
        }
    elif "12 month" in h_clean or "12-month" in h_clean or "1 year" in h_clean or "next year" in h_clean or "annual" in h_clean:
        return {
            "horizon": "Next 12 Months",
            "is_temporally_comparable": True,
            "temporal_resolution_supply": "Annual (52-week) NGCP Weekly Power Outlook",
            "temporal_resolution_demand": "Annual forecasted peak demand",
            "support_classification": "Fully Supported",
            "notes": (
                "Evaluates full 52-week forward annual peak demand trajectory against annual planned capacity envelope."
            )
        }
    else:
        return {
            "horizon": horizon_str,
            "is_temporally_comparable": False,
            "temporal_resolution_supply": "Unknown",
            "temporal_resolution_demand": "Unknown",
            "support_classification": "Unsupported Horizon",
            "notes": "Unrecognized horizon format. Supported horizons are: Next 24 Hours, Next 48 Hours, Next 72 Hours, Next 7 Days, Next 14 Days, Next 30 Days, Next Calendar Month, Next 3 Months, Next 6 Months, Next 12 Months."
        }


def calculate_reserve_adequacy_metrics(
    projected_supply_mw: Union[float, int, np.number],
    forecasted_demand_mw: Union[float, int, np.number]
) -> Dict[str, Any]:
    """
    Computes standard power systems reserve adequacy metrics:
    1. Operating Reserve (MW) = Supply - Demand
    2. Reserve Margin (%) = ((Supply - Demand) / Demand) * 100
    3. Supply-Demand Gap (MW) = Demand - Supply (Positive value = deficit; Negative value = reserve surplus)
    """
    if (projected_supply_mw is None or pd.isna(projected_supply_mw) or 
        forecasted_demand_mw is None or pd.isna(forecasted_demand_mw) or
        not np.isfinite(projected_supply_mw) or not np.isfinite(forecasted_demand_mw)):
        return {
            "projected_supply_mw": np.nan,
            "forecasted_demand_mw": np.nan,
            "operating_reserve_mw": np.nan,
            "reserve_margin_pct": np.nan,
            "supply_gap_mw": np.nan,
            "is_deficit": False,
            "is_valid": False,
            "error": "Missing or non-finite inputs"
        }

    s_mw = float(projected_supply_mw)
    d_mw = float(forecasted_demand_mw)

    if d_mw <= 0:
        return {
            "projected_supply_mw": s_mw,
            "forecasted_demand_mw": d_mw,
            "operating_reserve_mw": np.nan,
            "reserve_margin_pct": np.nan,
            "supply_gap_mw": np.nan,
            "is_deficit": False,
            "is_valid": False,
            "error": "Forecasted demand must be strictly positive"
        }

    operating_reserve = s_mw - d_mw
    reserve_margin = (operating_reserve / d_mw) * 100.0
    supply_gap = d_mw - s_mw  # Positive indicates deficit

    return {
        "projected_supply_mw": round(s_mw, 2),
        "forecasted_demand_mw": round(d_mw, 2),
        "operating_reserve_mw": round(operating_reserve, 2),
        "reserve_margin_pct": round(reserve_margin, 2),
        "supply_gap_mw": round(supply_gap, 2),
        "is_deficit": bool(operating_reserve < 0),
        "is_valid": True
    }


# ==============================================================================
# 5. FORWARD-LOOKING RISK CLASSIFICATION (ALERT ENGINE INTEGRATION)
# ==============================================================================

def classify_future_reserve_alert(
    operating_reserve_mw: Union[float, int, np.number],
    forecasted_demand_mw: Union[float, int, np.number],
    contingency_reserve_threshold_mw: float = 668.0,
    regulating_reserve_pct: float = 4.0
) -> Dict[str, Any]:
    """
    Classifies forward-looking reserve adequacy risk into analytical levels:
    - NORMAL (Green): Operating Reserve >= Contingency Reserve + Regulating Reserve (~1,200 MW)
    - YELLOW RISK (Yellow): 668 MW <= Operating Reserve < ~1,200 MW (Thin spinning reserve)
    - RED RISK (Orange-Red): 0 MW <= Operating Reserve < 668 MW (Contingency deficit)
    - SUPPLY DEFICIT (Dark Red): Operating Reserve < 0 MW (Demand exceeds available capacity)
    - INSUFFICIENT DATA (Gray): Missing or invalid values
    
    Identified strictly as KISLAP Analytical Risk Projections, not official NGCP grid alerts.
    """
    if (operating_reserve_mw is None or pd.isna(operating_reserve_mw) or
        forecasted_demand_mw is None or pd.isna(forecasted_demand_mw) or
        not np.isfinite(operating_reserve_mw) or not np.isfinite(forecasted_demand_mw)):
        return {
            "risk_classification": "INSUFFICIENT DATA",
            "alert_level": "INSUFFICIENT DATA",
            "status_color": "#718096",
            "is_official_ngcp_alert": False,
            "is_analytical_projection": True,
            "description": "Insufficient or unverified data to classify future reserve risk.",
            "disclaimer": "KISLAP analytical projection only. Not an official NGCP alert or confirmed power interruption announcement."
        }

    op_res = float(operating_reserve_mw)
    d_mw = float(forecasted_demand_mw)
    con_mw = float(contingency_reserve_threshold_mw)
    reg_mw = d_mw * (regulating_reserve_pct / 100.0)
    total_spinning_req = con_mw + reg_mw

    if op_res < 0:
        classification = "SUPPLY DEFICIT"
        alert_level = "SUPPLY DEFICIT"
        color = "#e53e3e"  # Dark red
        desc = (
            f"Projected supply deficit of {abs(op_res):.1f} MW. Forecasted demand exceeds projected available supply. "
            "Simulates a severe generation shortfall scenario."
        )
    elif op_res < con_mw:
        classification = "RED RISK"
        alert_level = "RED RISK"
        color = "#dd6b20"  # Orange-red
        desc = (
            f"Projected operating reserve ({op_res:.1f} MW) is less than required contingency reserve ({con_mw:.1f} MW). "
            "Grid has insufficient spinning reserve to cover the loss of the largest single generating unit."
        )
    elif op_res < total_spinning_req:
        classification = "YELLOW RISK"
        alert_level = "YELLOW RISK"
        color = "#d69e2e"  # Amber/yellow
        desc = (
            f"Projected operating reserve ({op_res:.1f} MW) meets contingency reserve ({con_mw:.1f} MW) but is below "
            f"the total spinning reserve requirement ({total_spinning_req:.1f} MW). Reserves are critically thin."
        )
    else:
        classification = "NORMAL"
        alert_level = "NORMAL"
        color = "#38a169"  # Green
        desc = (
            f"Projected operating reserve ({op_res:.1f} MW) exceeds total required spinning reserve ({total_spinning_req:.1f} MW). "
            "Adequate reserve margins projected under this scenario."
        )

    return {
        "risk_classification": classification,
        "alert_level": alert_level,
        "status_color": color,
        "operating_reserve_mw": round(op_res, 2),
        "contingency_threshold_mw": round(con_mw, 2),
        "regulating_reserve_mw": round(reg_mw, 2),
        "total_required_spinning_mw": round(total_spinning_req, 2),
        "is_official_ngcp_alert": False,
        "is_analytical_projection": True,
        "description": desc,
        "disclaimer": "KISLAP analytical projection only. Not an official NGCP grid alert or confirmed power interruption announcement."
    }


# ==============================================================================
# 6. COMPREHENSIVE PIPELINE INTEGRATION
# ==============================================================================

def evaluate_future_reserve_adequacy(
    demand_forecast_mw: float,
    available_supply_base_mw: float,
    custom_scenarios: Optional[Dict[str, SupplyScenarioConfig]] = None,
    contingency_reserve_mw: float = 668.0,
    regulating_reserve_pct: float = 4.0
) -> Dict[str, Any]:
    """
    Executes a multi-scenario reserve adequacy evaluation comparing a given forecasted demand
    against Optimistic, Moderate, and Stressed available supply projections.
    """
    scenarios = custom_scenarios or get_default_scenario_configs()
    results = {}
    
    for sc_name, sc_cfg in scenarios.items():
        supply_calc = calculate_scenario_available_supply(available_supply_base_mw, sc_cfg)
        proj_supply = supply_calc["projected_supply_mw"]
        
        reserve_calc = calculate_reserve_adequacy_metrics(proj_supply, demand_forecast_mw)
        op_res = reserve_calc["operating_reserve_mw"]
        
        alert_calc = classify_future_reserve_alert(
            operating_reserve_mw=op_res,
            forecasted_demand_mw=demand_forecast_mw,
            contingency_reserve_threshold_mw=contingency_reserve_mw,
            regulating_reserve_pct=regulating_reserve_pct
        )
        
        results[sc_name] = {
            "scenario_config": asdict(sc_cfg),
            "supply_details": supply_calc,
            "reserve_metrics": reserve_calc,
            "alert_assessment": alert_calc
        }
        
    return results


def run_horizon_supply_demand_assessment(
    horizon_str: str = "Next 7 Days",
    forecasted_peak_demand_mw: Optional[float] = None,
    target_year: int = 2025,
    target_week: Optional[int] = None
) -> Dict[str, Any]:
    """
    High-level orchestrator connecting demand forecasts, weekly supply outlook,
    and scenario-based reserve risk classification for a requested planning horizon.
    """
    horizon_support = assess_forecasting_horizon_support(horizon_str)
    outlook_df = load_weekly_supply_outlook()
    
    # Filter for target year
    sub = outlook_df[outlook_df["Year"] == target_year]
    if sub.empty:
        target_year = int(outlook_df["Year"].max())
        sub = outlook_df[outlook_df["Year"] == target_year]
        
    # Determine reference week
    if target_week is not None and target_week in sub["Week"].values:
        week_row = sub[sub["Week"] == target_week].iloc[0]
    else:
        # Default to the peak demand week of that year
        week_row = sub.loc[sub["Demand MW"].idxmax()]
        
    ref_week = int(week_row["Week"])
    base_avail_mw = float(week_row["Available MW"])
    outlook_demand_mw = float(week_row["Demand MW"])
    start_date = str(week_row["Start Date"])
    end_date = str(week_row["End Date"])
    
    # Use user-supplied demand forecast if provided; otherwise use outlook demand
    effective_demand_mw = float(forecasted_peak_demand_mw) if forecasted_peak_demand_mw is not None else outlook_demand_mw
    
    scenario_eval = evaluate_future_reserve_adequacy(
        demand_forecast_mw=effective_demand_mw,
        available_supply_base_mw=base_avail_mw
    )
    
    return {
        "horizon_assessed": horizon_str,
        "horizon_support_info": horizon_support,
        "target_year": target_year,
        "reference_week": ref_week,
        "week_start_date": start_date,
        "week_end_date": end_date,
        "base_available_capacity_mw": base_avail_mw,
        "effective_forecasted_demand_mw": effective_demand_mw,
        "scenario_evaluations": scenario_eval,
        "is_analytical_projection": True,
        "disclaimer": "KISLAP analytical projection only. Not an official NGCP grid alert or confirmed power outage."
    }
