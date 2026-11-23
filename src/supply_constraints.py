"""
src/supply_constraints.py - Generation Company Supply Constraints & Plant Outage Analytics
Geographic Scope: LUZON ONLY (NCR, CAR, Regions I–V, and MIMAROPA Off-Grid)
Strictly Excludes: Visayas Grid and Mindanao Grid

This module provides:
1. Ingestion of verified Luzon Generation Asset Portfolio & GenCo ownership registries (DOE & ERC).
2. Distinction between Installed Capacity, Dependable Capacity, Available Capacity, and Generation.
3. GenCo market concentration metrics (Market Share %, Portfolio Capacity, and HHI).
4. Aggregate Luzon supply constraint calculations: Planned Outages (GOMP), Forced Outages, Deratings.
5. Strict physical separation of MIMAROPA off-grid generation from the interconnected Luzon Grid.
6. Technology-specific outage tracking across Coal, Natural Gas, Geothermal, Hydro, and Oil-based assets.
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


# ==============================================================================
# 1. DOMAIN VALIDATION & METRIC DISTINCTION ENFORCEMENT
# ==============================================================================

def validate_capacity_metrics_distinction(
    installed_mw: Union[float, int],
    dependable_mw: Union[float, int],
    available_mw: Union[float, int],
    generation_mwh: Optional[Union[float, int]] = None
) -> Dict[str, Any]:
    """
    Rigorously validates physical power system constraints:
    Rule 1: Installed Nameplate Capacity >= Dependable Capacity >= Available Capacity.
    Rule 2: Generation (MWh) is electrical energy delivered over time, NOT instantaneous power capacity (MW).
    Rule 3: Non-negative values are mandatory.
    """
    if installed_mw is None or pd.isna(installed_mw) or installed_mw < 0:
        raise ValueError(f"Installed capacity must be non-negative, got {installed_mw}")
    if dependable_mw is None or pd.isna(dependable_mw) or dependable_mw < 0:
        raise ValueError(f"Dependable capacity must be non-negative, got {dependable_mw}")
    if available_mw is None or pd.isna(available_mw) or available_mw < 0:
        raise ValueError(f"Available capacity must be non-negative, got {available_mw}")

    inst = float(installed_mw)
    dep = float(dependable_mw)
    avail = float(available_mw)

    is_physically_sound = True
    warnings = []

    if dep > inst:
        is_physically_sound = False
        warnings.append(f"Dependable capacity ({dep:.1f} MW) exceeds installed nameplate ({inst:.1f} MW), violating thermodynamic limits.")

    if avail > dep:
        warnings.append(f"Available capacity ({avail:.1f} MW) exceeds dependable capacity ({dep:.1f} MW); verify if cold standby/peaking is included.")

    mechanical_derated_mw = max(0.0, inst - dep)
    outage_derated_mw = max(0.0, dep - avail)

    result = {
        "installed_capacity_mw": inst,
        "dependable_capacity_mw": dep,
        "available_capacity_mw": avail,
        "mechanical_derated_mw": round(mechanical_derated_mw, 1),
        "outage_derated_mw": round(outage_derated_mw, 1),
        "is_physically_sound": is_physically_sound,
        "warnings": warnings,
        "units": "Megawatts (MW) for capacity; Megawatt-hours (MWh) for energy"
    }

    if generation_mwh is not None and not pd.isna(generation_mwh):
        gen = float(generation_mwh)
        result["actual_generation_mwh"] = gen
        # 24-hour theoretical maximum energy
        max_possible_24h_mwh = dep * 24.0
        result["max_possible_24h_mwh"] = max_possible_24h_mwh
        if gen > max_possible_24h_mwh * 1.05:
            warnings.append(f"Generation ({gen:.1f} MWh) exceeds 24-hour dependable limit ({max_possible_24h_mwh:.1f} MWh).")

    return result


# ==============================================================================
# 2. GENCO PORTFOLIO LOADER & MARKET CONCENTRATION
# ==============================================================================

def load_genco_portfolio(
    include_offgrid: bool = False,
    csv_path: Optional[str] = None
) -> pd.DataFrame:
    """
    Loads verified Luzon Generation Asset Portfolio (DOE & ERC registries).
    
    Parameters:
    - include_offgrid: If False, filters strictly for interconnected Luzon grid.
                       If True, includes MIMAROPA off-grid / SPUG island systems.
    """
    if csv_path is None:
        csv_path = os.path.join(CLEANED_DIR, "luzon_genco_capacity_portfolio.csv")

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"GenCo portfolio dataset not found at {csv_path}")

    df = pd.read_csv(csv_path)

    if not include_offgrid:
        df = df[df["Grid_Connection"] == "Grid-Connected"].copy()

    # Calculate mechanical derating if not pre-computed
    if "Mechanical_Derated_MW" not in df.columns:
        df["Mechanical_Derated_MW"] = df["Installed_Capacity_MW"] - df["Dependable_Capacity_MW"]

    return df


def calculate_genco_market_shares(
    df: Optional[pd.DataFrame] = None
) -> pd.DataFrame:
    """
    Computes portfolio capacity, dependable capacity, deratings, and market share
    percentages for each Generation Company operating in the interconnected Luzon Grid.
    
    Also computes the Herfindahl-Hirschman Index (HHI) for market concentration.
    """
    if df is None:
        df = load_genco_portfolio(include_offgrid=False)

    total_dependable = df["Dependable_Capacity_MW"].sum()

    agg_df = df.groupby("Generation_Company").agg(
        Power_Plants_Count=("Power_Plant", "count"),
        Installed_Capacity_MW=("Installed_Capacity_MW", "sum"),
        Dependable_Capacity_MW=("Dependable_Capacity_MW", "sum"),
        Mechanical_Derated_MW=("Mechanical_Derated_MW", "sum"),
    ).reset_index()

    agg_df["Market_Share_Pct"] = (agg_df["Dependable_Capacity_MW"] / total_dependable) * 100.0
    agg_df["Derating_Pct"] = (agg_df["Mechanical_Derated_MW"] / agg_df["Installed_Capacity_MW"]) * 100.0
    agg_df = agg_df.sort_values(by="Dependable_Capacity_MW", ascending=False).reset_index(drop=True)

    # Compute Herfindahl-Hirschman Index (HHI)
    # HHI = sum(s_i^2) where s_i is market share in percent (0 - 100)
    hhi = (agg_df["Market_Share_Pct"] ** 2).sum()
    agg_df.attrs["HHI"] = round(float(hhi), 1)
    agg_df.attrs["Total_Dependable_MW"] = round(float(total_dependable), 1)
    
    return agg_df


# ==============================================================================
# 3. AGGREGATE SUPPLY CONSTRAINTS & UNAVAILABLE MW
# ==============================================================================

def calculate_aggregate_supply_constraints(
    dependable_mw: Union[float, int],
    planned_outage_mw: Union[float, int],
    forced_outage_mw: Union[float, int] = 0.0,
    ambient_derated_mw: Union[float, int] = 0.0
) -> Dict[str, Any]:
    """
    Calculates total unavailable generation capacity and net dispatchable supply.
    
    Formulas:
    Total Unavailable MW = Planned Outages (GOMP) + Forced Outages + Ambient Thermal Derating
    Net Available Supply (MW) = Dependable Capacity - Total Unavailable MW
    Supply Availability Factor (%) = (Net Available / Dependable) * 100
    Supply Constraint Ratio (%) = (Total Unavailable / Dependable) * 100
    """
    dep = float(dependable_mw) if dependable_mw is not None else 0.0
    pln = float(planned_outage_mw) if planned_outage_mw is not None else 0.0
    frc = float(forced_outage_mw) if forced_outage_mw is not None else 0.0
    amb = float(ambient_derated_mw) if ambient_derated_mw is not None else 0.0

    if dep <= 0:
        return {
            "error": "Dependable capacity must be strictly positive.",
            "net_available_mw": 0.0,
            "total_unavailable_mw": pln + frc + amb
        }

    total_unavail = pln + frc + amb
    net_avail = max(0.0, dep - total_unavail)
    avail_factor = (net_avail / dep) * 100.0
    constraint_ratio = (total_unavail / dep) * 100.0

    return {
        "dependable_capacity_mw": round(dep, 1),
        "planned_outage_mw": round(pln, 1),
        "forced_outage_mw": round(frc, 1),
        "ambient_derated_mw": round(amb, 1),
        "total_unavailable_mw": round(total_unavail, 1),
        "net_available_supply_mw": round(net_avail, 1),
        "availability_factor_pct": round(avail_factor, 2),
        "constraint_ratio_pct": round(constraint_ratio, 2)
    }


# ==============================================================================
# 4. MIMAROPA OFF-GRID SEPARATION ENFORCEMENT
# ==============================================================================

def separate_mimaropa_offgrid_capacity(
    df: Optional[pd.DataFrame] = None
) -> Dict[str, Any]:
    """
    Enforces strict physical grid isolation between the interconnected Luzon Grid
    and MIMAROPA off-grid island systems (Palawan, Mindoro, Marinduque, Romblon, Batanes).
    
    Electrical Engineering Fact:
    Because these island systems lack high-voltage AC/DC submarine cable interconnection
    to the mainland transmission grid, their generation capacity cannot support Luzon
    spinning reserve or relieve mainland power shortages.
    """
    if df is None:
        df = load_genco_portfolio(include_offgrid=True)

    ongrid_df = df[df["Grid_Connection"] == "Grid-Connected"]
    offgrid_df = df[df["Grid_Connection"] == "Off-Grid / SPUG"]

    ongrid_inst = ongrid_df["Installed_Capacity_MW"].sum()
    ongrid_dep = ongrid_df["Dependable_Capacity_MW"].sum()
    
    offgrid_inst = offgrid_df["Installed_Capacity_MW"].sum()
    offgrid_dep = offgrid_df["Dependable_Capacity_MW"].sum()

    return {
        "interconnected_luzon_grid": {
            "installed_capacity_mw": round(float(ongrid_inst), 1),
            "dependable_capacity_mw": round(float(ongrid_dep), 1),
            "plants_count": len(ongrid_df),
            "connection_status": "Synchronized Bulk Transmission Network"
        },
        "mimaropa_offgrid_systems": {
            "installed_capacity_mw": round(float(offgrid_inst), 1),
            "dependable_capacity_mw": round(float(offgrid_dep), 1),
            "plants_count": len(offgrid_df),
            "provinces_included": ["Palawan", "Oriental Mindoro", "Occidental Mindoro", "Marinduque", "Romblon", "Batanes"],
            "connection_status": "Electrically Isolated Mini-Grids & SPUG Plants",
            "regulatory_rule": "Strictly excluded from Interconnected Luzon Spinning & Contingency Reserve"
        },
        "combined_total_installed_mw": round(float(ongrid_inst + offgrid_inst), 1),
        "combined_total_dependable_mw": round(float(ongrid_dep + offgrid_dep), 1)
    }


# ==============================================================================
# 5. WEEKLY TECHNOLOGY-SPECIFIC OUTAGE TRACKER (NGCP GOMP)
# ==============================================================================

def load_weekly_technology_outages(
    csv_path: Optional[str] = None
) -> pd.DataFrame:
    """
    Loads the 156-week NGCP Weekly Power Outlook (2024-2026) and calculates
    weekly outage rates by fuel technology (Coal, Natural Gas, Hydro, Geothermal).
    """
    if csv_path is None:
        csv_path = os.path.join(CLEANED_DIR, "luzon_weekly_supply_outlook.csv")

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Weekly supply outlook dataset not found at {csv_path}")

    df = pd.read_csv(csv_path)

    # Calculate weekly planned outage rate using derived or explicit planned outage MW
    planned_mw = df["Planned Outage MW"].fillna(df["Planned Outage Derived MW"])
    if planned_mw.isna().all() or "Planned Outage Derived MW" not in df.columns:
        planned_mw = df["Dependable MW"] - df["Available MW"]
    
    df["Effective_Planned_Outage_MW"] = planned_mw
    df["Outage_Rate_Pct"] = (planned_mw / df["Dependable MW"]) * 100.0
    df["Thermal_Available_MW"] = df["Coal MW"] + df["Natural Gas MW"]
    df["Renewable_Available_MW"] = df["Hydro MW"] + df["Geothermal MW"] + df["Solar MW"] + df["Wind MW"] + df["Biomass MW"]

    return df
