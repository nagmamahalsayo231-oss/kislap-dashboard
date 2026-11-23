# KISLAP: Electricity Supply Forecasting Feasibility & Architectural Roadmap
## Predictive Modeling Framework, Capacity vs. Generation Dynamics, and Alert Engine Integration for the Luzon Grid

**System:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Document ID:** `SUPPLY_FORECASTING_ROADMAP.md`  
**Geographic Scope:** **LUZON GRID ONLY** (NCR, CAR, Regions I–V, and MIMAROPA)  
**Status:** Architectural Blueprint & Feasibility Study  
**Date:** November 2026  

---

## 1. Executive Feasibility Assessment Across Forecast Horizons

A rigorous power systems engineering review was conducted to evaluate the feasibility of forecasting electricity supply for the Luzon Grid across four time horizons (24 hours, 7 days, 14 days, and 30 days) given the current repository data versus external operational data requirements.

### Feasibility Summary Matrix
| Forecast Horizon | Operational Objective | Feasibility with Current Repository Data | Feasibility with Ingested External Data | Primary Driving Factors & Modeling Method |
| :--- | :--- | :---: | :---: | :--- |
| **24 Hours Ahead** (Day-Ahead / Hourly) | Hourly unit commitment & real-time dispatch availability | **LOW / INFEASIBLE for actual generation**<br>*(Moderate for dependable capacity proxy)* | **HIGH** | WESM Ex-Ante Unit Dispatch, Day-Ahead Market (DAM) nominations, plant hourly tripping logs, short-range solar/wind forecasts. |
| **7 Days Ahead** (Week-Ahead / Daily Peak) | Weekly operating reserve & Yellow/Red Alert risk screening | **MODERATE**<br>*(Using NGCP GOMP Weekly Power Outlook)* | **VERY HIGH** | NGCP Grid Operating and Maintenance Program (GOMP), planned plant shutdowns, historical weekly forced outage rates (FOR). |
| **14 Days Ahead** (Two-Week Lookahead) | Medium-range maintenance scheduling & reserve tracking | **MODERATE**<br>*(Using NGCP GOMP Weekly Power Outlook)* | **VERY HIGH** | Scheduled maintenance windows, hydro reservoir storage elevations, gas supply nomination constraints. |
| **30 Days Ahead** (Month-Ahead / Seasonal) | Monthly capacity adequacy & dry-season peak preparedness | **HIGH for Available Capacity**<br>*(Using GOMP + DOE dependable capacity)* | **EXCELLENT** | Seasonal dependable capacity ratings, GOMP annual schedule, El Niño/La Niña hydro inflow projections. |

> [!IMPORTANT]
> **Key Engineering Distinction:**
> - **Actual Generation Forecasting** (real-time MWh dispatched) across 24h–30d is **technically infeasible with current repository data** because generator dispatch time-series are missing.
> - **Available Supply / Capacity Forecasting** (the maximum dispatchable capacity curve $\hat{S}_{\text{avail}}(t)$) is **already feasible at the weekly/monthly level** by combining DOE dependable capacity baselines with NGCP GOMP scheduled maintenance outages extracted from `raw_backup/Annex 1...2024-2026 LVM Weekly Power Outlook.pdf`.

---

## 2. Fundamental Technical Distinctions: Capacity vs. Generation

In power systems engineering and Philippine Grid Code (PGC) compliance, confusing generation capacity with actual generation leads to catastrophic operational errors. KISLAP maintains strict categorical boundaries between four supply metrics:

```mermaid
flowchart TD
    classDef cap fill:#1a365d,stroke:#3182ce,color:#fff
    classDef dep fill:#2b6cb0,stroke:#63b3ed,color:#fff
    classDef avail fill:#285e61,stroke:#319795,color:#fff
    classDef gen fill:#744210,stroke:#d69e2e,color:#fff

    Installed["1. INSTALLED CAPACITY (Nameplate MW)<br/>Theoretical maximum rating under factory test conditions.<br/>Luzon 2024: 21,399.7 MW | 2025: 22,763.5 MW"]:::cap
    
    Derating["Ambient Temperature Derating,<br/>Equipment Degradation, Fuel Constraints"]
    
    Dependable["2. DEPENDABLE CAPACITY (MW)<br/>Maximum reliable continuous output under actual site conditions.<br/>Luzon 2024: 18,485.4 MW | 2025: 18,970.0 MW"]:::dep
    
    Outages["Minus Planned Maintenance (GOMP)<br/>Minus Unplanned Forced Outages (FOR)"]
    
    Available["3. AVAILABLE SUPPLY / CAPACITY (MW)<br/>Capacity physically synchronized or ready to generate.<br/>Typically 13,000 MW - 16,500 MW depending on outage season."]:::avail
    
    Dispatch["Dispatched by NGCP System Operator<br/>to meet Real-Time Consumer Demand exactly"]
    
    Actual["4. ACTUAL GENERATION (MW / MWh)<br/>Realized electrical energy injected into the grid at generator terminals.<br/>Equals Gross Demand + Transmission Losses."]:::gen

    Installed --> Derating --> Dependable --> Outages --> Available --> Dispatch --> Actual
```

### Definitions & Operational Realities

1. **Installed Capacity (Nameplate Capacity, MW):**
   - The manufacturer-rated gross mechanical/electrical output of the turbine-generator set under standard test conditions ($25^\circ\text{C}$ ambient, clean sea level).
   - *Luzon Status:* 21,399.7 MW (2024), 22,763.5 MW (2025).
   - *Limitation:* Cannot be delivered in practice due to tropical ambient heat, cooling water limitations, and aging equipment.

2. **Dependable Capacity (MW):**
   - The maximum net electrical capacity that a generating unit can reliably sustain over a specified period under actual Philippine site conditions.
   - *Luzon Status:* 18,485.4 MW (2024), 18,970.0 MW (2025).
   - *Limitation:* Does not represent instantaneous supply because plants must undergo regular overhaul and occasionally trip.

3. **Available Capacity / Available Supply ($S_{\text{avail}}$, MW):**
   - The portion of dependable capacity that is physically operable, synchronized, or available for quick start on a given day/hour.
   - Calculated as:
     $$S_{\text{avail}}(t) = C_{\text{dependable}}(t) - \text{Planned Outages}(t) - \text{Forced Outages}(t) - \text{Deratings}(t)$$
   - *Typical Luzon Value:* Ranges from ~12,500 MW during peak summer maintenance/tripping periods to ~16,500 MW during high-reserve months.

4. **Actual Electricity Generation ($G_{\text{actual}}$, MW / MWh):**
   - The realized electrical energy produced by generators to satisfy consumer demand and transmission losses in real time.
   - *Physics Law:* In an alternating current (AC) grid without massive utility-scale storage, generation must instantaneously match demand ($\sum G_{\text{actual}}(t) \equiv D_{\text{system}}(t) + \text{Losses}(t)$).
   - *Forecasting Reality:* Actual generation is an economic and physical consequence of demand dispatch, whereas available capacity is a physical ceiling.

---

## 3. Why Supply Forecasting Differs from Demand Forecasting

Forecasting electricity demand and forecasting electricity supply require fundamentally different mathematical and domain models:

| Dimension | Electricity Demand Forecasting (`src/demand_forecasting.py`) | Electricity Supply Forecasting (`src/supply_forecasting.py`) |
| :--- | :--- | :--- |
| **Underlying Driver** | Human behavior, societal schedules, ambient temperature, industrial operations. | Mechanical reliability, maintenance schedules, fuel logistics, grid stability constraints. |
| **Pattern Characteristics** | Highly cyclical, smooth diurnal (24h) curves, strong weekly periodicity, seasonal temperature trends. | Step-function jumps (sudden 600 MW unit trips), discrete outage blocks, non-smooth binary states (Online/Offline). |
| **Predictability** | High ($R^2 > 0.90$, $\text{MAPE} < 5\%$) using statistical time-series (Holt-Winters, SARIMAX, Prophet, LightGBM). | Stochastic for forced outages (Poisson/Markov processes); Deterministic for planned maintenance (GOMP schedules). |
| **Fuel / External Dependencies** | Air conditioning load, economic GDP growth. | Malampaya offshore gas pipeline supply, hydro reservoir water head, international coal delivery, solar cloud cover. |
| **Primary Risk Factor** | Extreme heat waves causing unexpected cooling spikes. | Cascading tripping of large baseload units (e.g. Dinginin 668 MW + Sual 647 MW). |

---

## 4. Current Modeling Feasibility vs. Required External Data

### What KISLAP Can Realistically Model Today
Without inventing data, KISLAP can construct a **Scenario-Based Available Capacity Model**:
1. **Baseline Capacity:** Baseline dependable capacity by technology from `cleaned_datasets/luzon_generation_capacity_by_technology_2003_2025.csv`.
2. **Planned Maintenance Curves:** Scheduled weekly generator maintenance deductions from `raw_backup/Annex 1...2024-2026 LVM Weekly Power Outlook.pdf` (covering weeks 1 to 52 across 2024–2026).
3. **Stochastic Forced Outage Derating:** Applying empirical technology-specific Equivalent Forced Outage Rates ($\text{EFOR}$):
   - Coal: $6.0\% - 9.0\%$
   - Natural Gas Combined-Cycle: $4.0\% - 6.5\%$
   - Geothermal: $3.5\% - 5.0\%$
   - Hydro: $2.5\% - 4.0\%$
   - Oil-Based / Peaking: $8.0\% - 12.0\%$

### What Requires External Ingestion for Plant-Level Precision
To achieve true 24-hour day-ahead plant dispatch forecasting:
- **IEMOP WESM Metered Quantity (MQ) Files:** Hourly plant-by-plant injection records.
- **NGCP Daily Outage Reports:** Exact plant outage commencement, reason, and estimated time of restoration (ETOR).
- **NPC Hydrology Bulletins:** Angat, Magat, San Roque, and Ambuklao/Binga reservoir elevations and spillway discharges.
- **PAGASA Solar Irradiance & Wind Forecasts:** Surface solar radiation and 100m hub-height wind speeds for RE forecasting.

---

## 5. Analytical Architecture: Integrating Supply, Demand, and Alerts

KISLAP will connect future supply predictions directly with the existing demand forecaster and grid alert engine:

```mermaid
flowchart TD
    subgraph DemandSide["Demand Forecasting Engine (src/demand_forecasting.py)"]
        HistDemand[("Historical Hourly Demand<br/>2013-2025")] --> DFModel["Trained Demand Forecaster<br/>(SARIMAX / Prophet / Ensemble)"]
        DFModel --> PeakDemandForecast["Forecasted Peak Demand (MW)<br/>D_peak(t) [P10, P50, P90]"]
    end

    subgraph SupplySide["Future Supply Forecasting Engine (src/supply_forecasting.py)"]
        BaseCap[("DOE Dependable Capacity<br/>by Fuel (18,970 MW)")] --> CapModel["Available Supply Simulator<br/>(GOMP Outages + EFOR Monte Carlo)"]
        GOMP[("NGCP 2024-2026 Outlook<br/>Weekly Maintenance Schedule")] --> CapModel
        ForcedOutage["Stochastic Forced Outage<br/>Generator Tripping Distributions"] --> CapModel
        CapModel --> AvailSupplyForecast["Forecasted Available Supply (MW)<br/>S_avail(t) [Min, Expected, Max]"]
    end

    subgraph Integration["KISLAP Core Supply-Demand & Alert Engine"]
        AvailSupplyForecast --> ReserveCalc["src/supply_demand.py<br/>Reserve Margin Calculator"]
        PeakDemandForecast --> ReserveCalc
        
        ReserveCalc --> OperatingReserve["Forecasted Operating Reserve (MW):<br/>R_operating = S_avail - D_peak"]
        ReserveCalc --> ReserveMargin["Forecasted Reserve Margin (%):<br/>RM = ((S_avail - D_peak) / D_peak) * 100"]
        
        OperatingReserve --> AlertEngine["src/alert_engine.py<br/>Philippine Grid Code Thresholds"]
        ReserveMargin --> AlertEngine
    end

    subgraph OutputStatus["Forecasted Grid Alert Status"]
        AlertEngine --> Normal["NORMAL GRID<br/>R_operating >= 1,200 MW<br/>RM >= 25%"]
        AlertEngine --> Yellow["YELLOW ALERT<br/>R_operating < 668 MW (N-1)<br/>Reserve margin critically thin"]
        AlertEngine --> Red["RED ALERT<br/>R_operating <= 0 or below Regulating<br/>Manual Load Dropping Required"]
        AlertEngine --> Shortage["SHORTAGE / DEFICIT<br/>S_avail < D_peak<br/>Unserved Energy (MWh)"]
    end
```

### Mathematical Formulation of Forecasted System Metrics

1. **Forecasted Operating Reserve ($\hat{R}_{\text{operating}}(t)$):**
   $$\hat{R}_{\text{operating}}(t) = \hat{S}_{\text{avail}}(t) - \hat{D}_{\text{peak}}(t)$$

2. **Forecasted Reserve Margin ($\hat{\text{RM}}(t)$):**
   $$\hat{\text{RM}}(t) = \left( \frac{\hat{S}_{\text{avail}}(t) - \hat{D}_{\text{peak}}(t)}{\hat{D}_{\text{peak}}(t)} \right) \times 100\%$$

3. **Philippine Grid Code (PGC) Alert Classification Criteria:**
   - **Contingency Reserve ($C_R$):** Capacity equal to the largest single contingency in Luzon ($N-1$ unit, typically **668 MW** for GNPower Dinginin or **647 MW** for Sual Unit 1).
   - **Regulating Reserve ($R_R$):** Approximately **$4\%$** of instantaneous system demand (~500–600 MW).
   - **Dispatchable Reserve ($D_R$):** Equal to the second largest generating unit (~**600 MW**).
   - **Total Spinning Reserve Requirement ($T_{\text{spin}}$):**
     $$T_{\text{spin}} = C_R + R_R \approx 668\text{ MW} + 550\text{ MW} \approx 1,218\text{ MW}$$

| Alert Level | Technical Condition | Operating Reserve Criterion | System Operational Action |
| :--- | :--- | :--- | :--- |
| **NORMAL (Green)** | Operating reserves sufficient | $\hat{R}_{\text{operating}} \ge T_{\text{spin}}$ ($\approx 1,200\text{ MW}$) and $\hat{\text{RM}} \ge 25\%$ | Standard economic dispatch. |
| **YELLOW ALERT** | Operating reserves below contingency requirement | $0 < \hat{R}_{\text{operating}} < 668\text{ MW}$ (or $< 1,200\text{ MW}$) | Ancillary services dispatched; interruptible load program (ILP) activated. |
| **RED ALERT** | Operating reserves insufficient to maintain frequency | $\hat{R}_{\text{operating}} \le 0$ or below regulating reserve | Manual Load Dropping (MLD) / rotational brownouts imminent. |
| **POWER SHORTAGE** | Supply deficit (Demand exceeds available capacity) | $\hat{S}_{\text{avail}} < \hat{D}_{\text{peak}}$ | Widespread shedding of firm power load. |

---

## 6. Proposed Software Architecture: `src/supply_forecasting.py`

Below is the design specification for the future analytical supply forecasting module:

```python
"""
src/supply_forecasting.py - KISLAP Electricity Supply Availability & Outage Forecasting Engine
Geographic Scope: LUZON GRID ONLY
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, Optional

class SupplyForecaster:
    """
    Simulates and forecasts future electricity supply availability for the Luzon Grid
    using baseline dependable capacity, scheduled maintenance (GOMP), and forced outage modeling.
    """
    
    def __init__(self, capacity_data_path: str, outlook_pdf_path: Optional[str] = None):
        """Initialize capacity tables and NGCP GOMP maintenance curves."""
        self.capacity_df = self._load_baseline_capacity(capacity_data_path)
        self.gomp_outages = self._load_gomp_schedule(outlook_pdf_path)
        
    def _load_baseline_capacity(self, path: str) -> pd.DataFrame:
        """Load annual dependable capacity by fuel technology."""
        pass

    def _load_gomp_schedule(self, path: Optional[str]) -> pd.DataFrame:
        """Extract weekly scheduled planned outage deductions (MW)."""
        pass

    def estimate_available_supply(
        self,
        horizon_days: int = 7,
        target_year: int = 2025,
        target_week: Optional[int] = None,
        forced_outage_scenario: str = "moderate"
    ) -> Dict[str, Any]:
        """
        Calculates projected available supply (MW) under specified outage scenarios:
        - 'optimistic': Low forced outages (3% system EFOR)
        - 'moderate': Expected historical forced outages (6.5% system EFOR)
        - 'stressed': High unplanned tripping / heat wave deratings (12% system EFOR)
        """
        pass

    def evaluate_future_reserves(
        self,
        forecasted_peak_demand_mw: float,
        horizon_days: int = 7,
        forced_outage_scenario: str = "moderate"
    ) -> Dict[str, Any]:
        """
        Merges demand forecast with projected available supply to compute:
        - Forecasted Operating Reserve (MW)
        - Forecasted Reserve Margin (%)
        - Forecasted Grid Alert Level (Normal / Yellow / Red / Shortage)
        """
        pass
```

---

## 7. Phased Implementation Roadmap

```mermaid
gantt
    title KISLAP Supply Forecasting & Provincial Generation Roadmap
    dateFormat  YYYY-MM-DD
    section Phase 1: Capacity & GOMP
    Extract Weekly GOMP Outages from PDF     :active, p1_1, 2026-11-06, 3d
    Build Scenario-Based Supply Forecaster   :p1_2, after p1_1, 4d
    Integrate Supply Forecaster with Alert   :p1_3, after p1_2, 3d
    section Phase 2: External Ingestion
    Define IEMOP WESM Ingestion Pipelines    :p2_1, after p1_3, 5d
    Map Plant-to-Province Georeference Master:p2_2, after p2_1, 4d
    Test Provincial Daily Generation Tables  :p2_3, after p2_2, 4d
    section Phase 3: Plant Dispatch ML
    Unit Commitment & Merit-Order Simulation :p3_1, after p2_3, 7d
    Solar & Wind Intermittency Modeling      :p3_2, after p3_1, 5d
    section Phase 4: UI & Operations
    Implement Dashboard Supply Forecast Page :p4_1, after p3_2, 5d
    Real-Time Shortage Early Warning Engine  :p4_2, after p4_1, 4d
```

### Phase Details

* **Phase 1: Scenario-Based Available Capacity & GOMP Modeling (Immediate - Next Step)**
  - Fully parse the 52-week 2024–2026 Luzon available capacity and planned outage curves from `raw_backup/Annex 1...Weekly Power Outlook.pdf`.
  - Implement `src/supply_forecasting.py` using dependable capacity minus scheduled maintenance and stochastic forced outage allowances.
  - Connect with `src/demand_forecasting.py` and `src/alert_engine.py` to yield predictive Reserve Margin and Early Warning Alerts.

* **Phase 2: External IEMOP WESM & NGCP Data Acquisition (Medium-Term)**
  - Acquire IEMOP WESM Metered Quantity (MQ) public datasets and NGCP Daily Grid Operations Reports (DGOR).
  - Ingest plant-by-plant hourly/daily dispatch records into `cleaned_datasets/luzon_provincial_daily_generation.csv`.
  - Georeference all generation units across the 38 Luzon provinces.

* **Phase 3: Machine Learning Dispatch & Renewable Intermittency (Advanced)**
  - Train machine learning models (LightGBM / Random Forest) on plant dispatch factors based on spot market prices, fuel costs, and merit order.
  - Implement solar radiation and wind speed regressive forecasting for renewable plants in Ilocos Norte, Central Luzon, and Bicol.

* **Phase 4: Dashboard Integration & Real-Time Early Warning System (Deployment)**
  - Introduce Page 8 in the Streamlit application: **"Electricity Supply Forecasting & Reserve Adequacy"**.
  - Provide interactive scenario toggles (e.g., "Simulate Sual 647 MW Tripping", "Simulate Malampaya Gas Restriction", "High Ambient Heat Derating").
  - Render dual-axis predictive supply-demand ribbons with automated PGC Yellow/Red Alert flags.
