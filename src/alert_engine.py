"""
src/alert_engine.py
KISLAP Grid Alert Classification Engine (Luzon Electricity Grid)

Implements a modular, configurable power shortage alert classification system
for the Luzon electricity grid based on Philippine Grid Code principles.

Alert Classification Rules:
- RED ALERT: Operating reserve is zero or negative (<= 0 MW). Generation deficiency exists.
- YELLOW ALERT: Operating reserve is greater than zero but less than the required contingency
  reserve (or contingency + regulating reserve depending on configured rule mode).
  The system lacks sufficient spinning reserves to withstand the trip of the largest generating unit.
- NORMAL: Operating reserves meet or exceed the required reserve threshold.
- INSUFFICIENT DATA: Missing, null, incompatible, or non-positive supply or demand observations.

IMPORTANT GOVERNANCE & INTEGRITY DIRECTIVES:
1. Configurable Preliminary Assumptions:
   - Default Contingency Reserve = 668.0 MW (nominal capacity of largest single unit on Luzon grid,
     e.g., Sual or Dinginin supercritical coal units).
   - Default Regulating Reserve = 4.0% of demand (frequency regulation allowance).
   - Both values are PRELIMINARY and CONFIGURABLE.
2. Official Verification Disclaimer:
   - Analytical assessments are strictly simulated or empirical model evaluations.
   - The engine explicitly sets is_official_ngcp_alert=False and attaches an official disclaimer
     to prevent misrepresenting model results as actual National Grid Corporation of the
     Philippines (NGCP) operational declarations.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Configuration & Data Containers
# ---------------------------------------------------------------------------

@dataclass
class AlertConfig:
    """
    Configuration for Luzon grid alert classification thresholds and assumptions.

    Parameters:
    -----------
    contingency_reserve_mw : float
        Contingency reserve requirement in MW. Default is 668.0 MW, representing
        the preliminary assumption of the largest single generating unit in Luzon.
    regulating_reserve_pct : float
        Regulating reserve requirement as a percentage of demand. Default is 4.0%.
    yellow_alert_mode : str
        Rule for triggering Yellow Alert:
        - 'contingency_only' (default, NGCP standard): Yellow Alert when OR < Contingency Reserve.
        - 'contingency_plus_regulating': Yellow Alert when OR < (Contingency + Regulating Reserve).
    contingency_source : str
        Documentation of the origin and verification status of the contingency reserve assumption.
    regulating_source : str
        Documentation of the origin and verification status of the regulating reserve assumption.
    """
    contingency_reserve_mw: float = 668.0
    regulating_reserve_pct: float = 4.0
    yellow_alert_mode: str = "contingency_only"
    contingency_source: str = (
        "Preliminary assumption: 668.0 MW based on largest single Luzon generator (e.g. Sual/Dinginin ~668 MW). "
        "Configurable parameter; subject to actual unit dispatch."
    )
    regulating_source: str = (
        "Preliminary assumption: 4.0% of observed demand for frequency regulation. "
        "Configurable parameter based on Philippine Grid Code / ASPP rules."
    )

    def validate(self):
        """Validates configuration parameters."""
        if self.contingency_reserve_mw < 0:
            raise ValueError(f"Contingency reserve cannot be negative: {self.contingency_reserve_mw}")
        if self.regulating_reserve_pct < 0 or self.regulating_reserve_pct > 100:
            raise ValueError(f"Regulating reserve percentage must be between 0 and 100: {self.regulating_reserve_pct}")
        if self.yellow_alert_mode not in {"contingency_only", "contingency_plus_regulating"}:
            raise ValueError(
                f"Invalid yellow_alert_mode: {self.yellow_alert_mode}. "
                f"Choose 'contingency_only' or 'contingency_plus_regulating'."
            )


@dataclass
class AlertAssessment:
    """
    Structured outcome of a grid alert evaluation.
    """
    status: str                                  # 'NORMAL', 'YELLOW ALERT', 'RED ALERT', 'INSUFFICIENT DATA'
    supply_mw: Optional[float]
    demand_mw: Optional[float]
    operating_reserve_mw: Optional[float]
    regulating_reserve_mw: Optional[float]
    contingency_reserve_mw: float
    required_reserve_mw: Optional[float]
    reserve_margin_pct: Optional[float]
    is_official_ngcp_alert: bool = False
    verification_status: str = "UNVERIFIED_ANALYTICAL_MODEL"
    explanation: str = ""
    action_recommendation: str = ""
    timestamp: Optional[str] = None
    disclaimer: str = (
        "Analytical reserve assessment only based on configured assumptions. "
        "This is NOT an official National Grid Corporation of the Philippines (NGCP) "
        "system advisory or operational declaration."
    )

    def to_dict(self) -> Dict:
        """Converts assessment to dictionary for API or UI serialization."""
        return asdict(self)


# ---------------------------------------------------------------------------
# Core Alert Classification Logic
# ---------------------------------------------------------------------------

def _safe_float(val: object) -> Optional[float]:
    """Safely converts any input to float, returning None if invalid or NaN."""
    if val is None:
        return None
    try:
        f = float(val)
        return None if np.isnan(f) else f
    except (ValueError, TypeError):
        return None


def calculate_regulating_reserve(
    demand_mw: Union[float, int, np.number, None, object],
    regulating_pct: float = 4.0
) -> float:
    """
    Calculates required regulating reserve (MW) based on percentage of demand.

    Formula:
        Regulating Reserve (MW) = (regulating_pct / 100.0) * demand_mw

    Parameters:
    -----------
    demand_mw : float or None
        Electricity demand in MW.
    regulating_pct : float
        Configured percentage (default 4.0%).

    Returns:
    --------
    float: Calculated regulating reserve in MW, or np.nan if invalid.
    """
    d = _safe_float(demand_mw)
    if d is None or d <= 0:
        return np.nan
    return (regulating_pct / 100.0) * d


def classify_grid_alert(
    supply_mw: Union[float, int, np.number, None],
    demand_mw: Union[float, int, np.number, None],
    config: Optional[AlertConfig] = None,
    timestamp: Optional[str] = None,
    is_officially_verified: bool = False,
    official_source: Optional[str] = None
) -> AlertAssessment:
    """
    Classifies the Luzon grid operating condition into NORMAL, YELLOW ALERT,
    RED ALERT, or INSUFFICIENT DATA.

    Classification Decision Matrix:
    1. If supply or demand is None, NaN, non-numeric, or demand <= 0:
       -> 'INSUFFICIENT DATA'
    2. If Operating Reserve <= 0 MW:
       -> 'RED ALERT' (Generation deficiency; available supply cannot meet demand)
    3. If Operating Reserve < Required Reserve Threshold:
       -> 'YELLOW ALERT' (Operating reserve is positive but insufficient to withstand
          loss of largest generating unit)
    4. If Operating Reserve >= Required Reserve Threshold:
       -> 'NORMAL' (Reserves meet or exceed grid reliability requirements)

    Parameters:
    -----------
    supply_mw : float or None
        Available or dependable generation capacity in MW.
    demand_mw : float or None
        Observed or peak electricity demand in MW.
    config : Optional[AlertConfig]
        Configured thresholds. If None, uses default preliminary assumptions.
    timestamp : Optional[str]
        Optional timestamp or date of the evaluation.
    is_officially_verified : bool
        Whether this alert record has been verified against an official NGCP advisory.
        Defaults to False.
    official_source : Optional[str]
        Citation or source URL/document if officially verified.

    Returns:
    --------
    AlertAssessment: Structured result with metrics, explanation, and official status.
    """
    if config is None:
        config = AlertConfig()
    config.validate()

    s = _safe_float(supply_mw)
    d = _safe_float(demand_mw)

    # 1. Check for Missing / Invalid Data
    if s is None or d is None or d <= 0:
        return AlertAssessment(
            status="INSUFFICIENT DATA",
            supply_mw=s,
            demand_mw=d,
            operating_reserve_mw=None,
            regulating_reserve_mw=None,
            contingency_reserve_mw=config.contingency_reserve_mw,
            required_reserve_mw=None,
            reserve_margin_pct=None,
            is_official_ngcp_alert=False,
            verification_status="INSUFFICIENT_INPUT_DATA",
            explanation="Supply or demand value is missing, non-numeric, or non-positive. Reserve condition cannot be evaluated.",
            action_recommendation="Verify telemetry, data ingestion pipeline, or input observations.",
            timestamp=str(timestamp) if timestamp else None
        )

    # 2. Arithmetic Computations
    op_reserve = s - d
    reg_reserve = (config.regulating_reserve_pct / 100.0) * d
    contingency_reserve = config.contingency_reserve_mw

    if config.yellow_alert_mode == "contingency_plus_regulating":
        req_reserve = contingency_reserve + reg_reserve
        threshold_desc = (
            f"contingency ({contingency_reserve:.1f} MW) + regulating ({reg_reserve:.1f} MW) = {req_reserve:.1f} MW"
        )
    else:  # 'contingency_only'
        req_reserve = contingency_reserve
        threshold_desc = f"contingency reserve requirement of {contingency_reserve:.1f} MW"

    reserve_margin = (op_reserve / d) * 100.0

    # Official verification tracking
    v_status = (
        f"OFFICIALLY_VERIFIED ({official_source})"
        if is_officially_verified and official_source
        else "UNVERIFIED_ANALYTICAL_MODEL"
    )

    # 3. Decision Matrix
    if op_reserve <= 0:
        status = "RED ALERT"
        explanation = (
            f"Generation Deficiency: Operating reserve is {op_reserve:+.1f} MW (<= 0 MW). "
            f"Available supply ({s:,.1f} MW) cannot satisfy grid demand ({d:,.1f} MW). "
            f"Generation deficiency of {abs(op_reserve):,.1f} MW exists."
        )
        recommendation = (
            "CRITICAL: Immediate grid intervention required. Execute Manual Load Dropping (MLD), "
            "dispatch fast-start emergency diesel/oil units, and enforce maximum Interruptible Load Program (ILP) shedding."
        )
    elif op_reserve < req_reserve:
        status = "YELLOW ALERT"
        explanation = (
            f"Operating Reserve Shortfall: Operating reserve ({op_reserve:,.1f} MW) is positive but below the "
            f"required threshold ({threshold_desc}). "
            f"The grid has enough supply to meet current demand but cannot absorb the sudden tripping of the "
            f"largest generating unit without risking frequency decay."
        )
        recommendation = (
            "CAUTION: Operating reserves compromised. Put ancillary services and peaker units on standby, "
            "alert heavy industrial consumers under ILP, and prepare for potential load shedding if a major plant trips."
        )
    else:
        status = "NORMAL"
        explanation = (
            f"Normal Grid Condition: Operating reserve ({op_reserve:,.1f} MW) meets or exceeds the "
            f"required threshold ({threshold_desc}). Reserve margin is {reserve_margin:+.2f}%."
        )
        recommendation = (
            "OPTIMAL: Reserves are adequate to satisfy demand and cover the single largest contingent plant loss. "
            "Continue standard economic dispatch and reserve scheduling."
        )

    return AlertAssessment(
        status=status,
        supply_mw=s,
        demand_mw=d,
        operating_reserve_mw=op_reserve,
        regulating_reserve_mw=reg_reserve,
        contingency_reserve_mw=contingency_reserve,
        required_reserve_mw=req_reserve,
        reserve_margin_pct=reserve_margin,
        is_official_ngcp_alert=is_officially_verified,
        verification_status=v_status,
        explanation=explanation,
        action_recommendation=recommendation,
        timestamp=str(timestamp) if timestamp else None
    )


# ---------------------------------------------------------------------------
# Batch Processing & Simulation Tools
# ---------------------------------------------------------------------------

def batch_classify_dataframe(
    df: pd.DataFrame,
    supply_col: str,
    demand_col: str,
    config: Optional[AlertConfig] = None,
    timestamp_col: Optional[str] = None
) -> pd.DataFrame:
    """
    Evaluates grid alert status row-by-row across a Pandas DataFrame.

    Parameters:
    -----------
    df : pd.DataFrame
        Input table containing supply and demand columns.
    supply_col : str
        Column name for supply / dependable capacity.
    demand_col : str
        Column name for demand / peak load.
    config : Optional[AlertConfig]
        Configured thresholds.
    timestamp_col : Optional[str]
        Optional column name containing timestamp or date.

    Returns:
    --------
    pd.DataFrame: Copy of input table with added alert columns:
        ['Alert_Status', 'Operating_Reserve_MW', 'Regulating_Reserve_MW',
         'Required_Reserve_MW', 'Reserve_Margin_Pct', 'Alert_Explanation',
         'Is_Official_NGCP_Alert']
    """
    if config is None:
        config = AlertConfig()

    result_df = df.copy()

    statuses = []
    op_reserves = []
    reg_reserves = []
    req_reserves = []
    margins = []
    explanations = []
    is_official = []

    for _, row in result_df.iterrows():
        s = row.get(supply_col)
        d = row.get(demand_col)
        t = row.get(timestamp_col) if timestamp_col else None

        assessment = classify_grid_alert(s, d, config=config, timestamp=t)
        statuses.append(assessment.status)
        op_reserves.append(assessment.operating_reserve_mw)
        reg_reserves.append(assessment.regulating_reserve_mw)
        req_reserves.append(assessment.required_reserve_mw)
        margins.append(assessment.reserve_margin_pct)
        explanations.append(assessment.explanation)
        is_official.append(assessment.is_official_ngcp_alert)

    result_df["Alert_Status"] = statuses
    result_df["Operating_Reserve_MW"] = op_reserves
    result_df["Regulating_Reserve_MW"] = reg_reserves
    result_df["Required_Reserve_MW"] = req_reserves
    result_df["Reserve_Margin_Pct"] = margins
    result_df["Alert_Explanation"] = explanations
    result_df["Is_Official_NGCP_Alert"] = is_official

    return result_df


def simulate_generation_outage(
    base_supply_mw: float,
    demand_mw: float,
    forced_outage_mw: float = 0.0,
    config: Optional[AlertConfig] = None,
    scenario_name: str = "Outage Stress-Test"
) -> Dict[str, Union[str, float, AlertAssessment]]:
    """
    Simulates the operational impact of unforced generator outages (e.g. tripping
    of a 668 MW supercritical coal unit or 1,200 MW gas shortfall) on grid alert state.

    Parameters:
    -----------
    base_supply_mw : float
        Normal available/dependable generation capacity in MW.
    demand_mw : float
        Prevailing peak electricity demand in MW.
    forced_outage_mw : float
        Amount of capacity derated or tripped offline in MW.
    config : Optional[AlertConfig]
        Configured alert parameters.
    scenario_name : str
        Descriptive label for the simulation scenario.

    Returns:
    --------
    dict containing baseline assessment, post-outage assessment, and transition summary.
    """
    if config is None:
        config = AlertConfig()

    # Pre-outage assessment
    pre_assessment = classify_grid_alert(base_supply_mw, demand_mw, config=config)

    # Post-outage supply
    post_supply_mw = max(0.0, base_supply_mw - forced_outage_mw)
    post_assessment = classify_grid_alert(post_supply_mw, demand_mw, config=config)

    reserve_loss_mw = (
        (pre_assessment.operating_reserve_mw or 0.0) -
        (post_assessment.operating_reserve_mw or 0.0)
    )

    state_escalated = (
        (pre_assessment.status == "NORMAL" and post_assessment.status in {"YELLOW ALERT", "RED ALERT"}) or
        (pre_assessment.status == "YELLOW ALERT" and post_assessment.status == "RED ALERT")
    )

    return {
        "scenario_name": scenario_name,
        "base_supply_mw": base_supply_mw,
        "forced_outage_mw": forced_outage_mw,
        "net_available_supply_mw": post_supply_mw,
        "demand_mw": demand_mw,
        "pre_outage_status": pre_assessment.status,
        "post_outage_status": post_assessment.status,
        "state_escalated": state_escalated,
        "reserve_loss_mw": reserve_loss_mw,
        "pre_assessment": pre_assessment,
        "post_assessment": post_assessment
    }


def format_alert_summary(assessment: AlertAssessment) -> str:
    """
    Formats an AlertAssessment into a human-readable text briefing.
    """
    lines = [
        f"===========================================================",
        f"KISLAP GRID ALERT ASSESSMENT: {assessment.status}",
        f"===========================================================",
        f"Verification Status : {assessment.verification_status}",
        f"Official NGCP Alert : {assessment.is_official_ngcp_alert}",
        f"Timestamp           : {assessment.timestamp or 'N/A'}",
        f"Supply (Capacity)   : {f'{assessment.supply_mw:,.1f} MW' if assessment.supply_mw is not None else 'N/A'}",
        f"Demand (Load)       : {f'{assessment.demand_mw:,.1f} MW' if assessment.demand_mw is not None else 'N/A'}",
        f"Operating Reserve   : {f'{assessment.operating_reserve_mw:,.1f} MW' if assessment.operating_reserve_mw is not None else 'N/A'}",
        f"Reserve Margin      : {f'{assessment.reserve_margin_pct:+.2f}%' if assessment.reserve_margin_pct is not None else 'N/A'}",
        f"Required Reserve    : {f'{assessment.required_reserve_mw:,.1f} MW' if assessment.required_reserve_mw is not None else 'N/A'}",
        f"Contingency Reserve : {assessment.contingency_reserve_mw:,.1f} MW (Configurable Preliminary)",
        f"Regulating Reserve  : {f'{assessment.regulating_reserve_mw:,.1f} MW' if assessment.regulating_reserve_mw is not None else 'N/A'}",
        f"-----------------------------------------------------------",
        f"Explanation: {assessment.explanation}",
        f"Recommendation: {assessment.action_recommendation}",
        f"-----------------------------------------------------------",
        f"DISCLAIMER: {assessment.disclaimer}",
        f"==========================================================="
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    print("Testing KISLAP Alert Classification Engine...")

    # Test 1: Normal Condition
    normal_eval = classify_grid_alert(supply_mw=15000.0, demand_mw=13000.0)
    print(format_alert_summary(normal_eval))

    # Test 2: Yellow Alert Condition (Operating reserve = 400 MW < 668 MW)
    yellow_eval = classify_grid_alert(supply_mw=13400.0, demand_mw=13000.0)
    print("\n" + format_alert_summary(yellow_eval))

    # Test 3: Red Alert Condition (Operating reserve = -200 MW <= 0 MW)
    red_eval = classify_grid_alert(supply_mw=12800.0, demand_mw=13000.0)
    print("\n" + format_alert_summary(red_eval))

    # Test 4: Insufficient Data Condition
    null_eval = classify_grid_alert(supply_mw=None, demand_mw=13000.0)
    print("\n" + format_alert_summary(null_eval))

    # Test 5: Outage Simulation
    sim = simulate_generation_outage(
        base_supply_mw=13500.0,
        demand_mw=13000.0,
        forced_outage_mw=668.0,
        scenario_name="Sual 668 MW Unit Trip"
    )
    print(f"\nSimulation Result: Pre={sim['pre_outage_status']} -> Post={sim['post_outage_status']} (Escalated: {sim['state_escalated']})")
    print("Alert Engine verification completed successfully!")
