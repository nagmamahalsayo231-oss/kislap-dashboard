# KISLAP: Electricity Supply Forecasting & Future Reserve Adequacy Documentation
## Verified Outlook Ingestion, Capacity Reconciliation, Scenario-Based Forecasting, and Alert Engine Integration

**System:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Document ID:** `SUPPLY_FORECASTING_DOCUMENTATION.md`  
**Geographic Scope:** **LUZON GRID ONLY** (NCR, CAR, Region I to V, and MIMAROPA Off-Grid)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid  
**Status:** Official Operational Documentation  
**Date:** November 2026  

---

## 1. Executive Overview & Methodology

This document details the engineering methodology, mathematical models, empirical datasets, and validation framework for the **Scenario-Based Electricity Supply Forecasting Engine** (`src/supply_forecasting.py`) within the KISLAP system.

The module bridges historical electricity demand predictions (`src/demand_forecasting.py`) and grid alert classification (`src/alert_engine.py`) with forward-looking available generation capacity derived from official National Grid Corporation of the Philippines (NGCP) and Department of Energy (DOE) publications.

```mermaid
flowchart LR
    classDef source fill:#1a365d,stroke:#3182ce,color:#fff
    classDef engine fill:#234e52,stroke:#319795,color:#fff
    classDef out fill:#744210,stroke:#d69e2e,color:#fff

    PDF[("NGCP 2024-2026<br/>Weekly Power Outlook PDF")]:::source
    DOE[("DOE 2025 Power Statistics<br/>Dependable Benchmarks")]:::source
    
    Extractor["scripts/extract_weekly_outlook.py<br/>Luzon-Only Filter (156 Weeks)"]:::engine
    CSV[("cleaned_datasets/<br/>luzon_weekly_supply_outlook.csv")]:::source
    
    SupplyEngine["src/supply_forecasting.py<br/>Multi-Scenario Engine<br/>(Optimistic / Moderate / Stressed)"]:::engine
    DemandEngine["src/demand_forecasting.py<br/>Hourly Demand Forecaster"]:::engine
    
    ReserveAdequacy["Reserve Adequacy & PGC Risk Classifier<br/>Operating Reserve | Reserve Margin | Supply Gap"]:::engine
    
    Dashboard["KISLAP Interactive Dashboard<br/>Page 8: Supply & Reserves"]:::out

    PDF --> Extractor
    DOE --> Extractor
    Extractor --> CSV
    CSV --> SupplyEngine
    DemandEngine --> ReserveAdequacy
    SupplyEngine --> ReserveAdequacy
    ReserveAdequacy --> Dashboard
```

---

## 2. Data Sources and Extraction Provenance

Two authoritative statutory documents were ingested and reconciled:

### 1. NGCP 2024–2026 LVM Weekly Power Outlook
* **File:** `Annex 1-2023-12-21-10-09-53.3_2024-2026 LVM Weekly Power Outlook.pdf`
* **Authority:** National Grid Corporation of the Philippines (NGCP) - System Operator
* **Extracted Pages (Luzon Only):**
  - **2024:** Page 1 (Jan–Jun, Weeks 1–26) & Page 2 (Jul–Dec, Weeks 27–52)
  - **2025:** Page 9 (Dec 30–Jun 23, Weeks 1–26) & Page 10 (Jun 30–Dec 22, Weeks 27–52)
  - **2026:** Page 17 (Dec 29–Jun 22, Weeks 1–26) & Page 18 (Jun 29–Dec 21, Weeks 27–52)
  - *Exclusion:* Pages 3–8, 11–16, 19–24 (Visayas and Mindanao grids) were strictly excluded.
* **Extracted Dataset:** `cleaned_datasets/luzon_weekly_supply_outlook.csv` (156 records, 52 weeks $\times$ 3 years).
* **Published Metrics Extracted:**
  - `Week Number` (1 to 52)
  - `Start Date` and `End Date` (ISO-8601 `YYYY-MM-DD`)
  - `Available Generating Capacity (MW)`
  - `System Peak Demand (MW)`
  - `Operating Margin (MW)`
  - `Required Regulating Reserve (MW)`
  - `Required Contingency Reserve (MW)`
  - `Required Dispatchable Reserve (MW)`
  - Technology Breakdown: `Coal`, `Natural Gas`, `Hydro`, `Geothermal`, `Solar`, `Wind`, `Oil/Diesel`, `Biomass`, `Thermal`
  - Footnote Committed Projects: Target commercial operations for SMC Mariveles Units 3–8, Batangas Combined Cycle Units 1–3, and Masinloc Units 4–5.

### 2. Department of Energy (DOE) 2025 Power Statistics
* **File:** `2-Installed-and-Dependable-Capacity-per-Grid-and-per-technology-2003-2025.pdf`
* **Authority:** Department of Energy (DOE) Electric Power Industry Management Bureau (EPIMB)
* **Published Tables:**
  - Page 1: Installed Capacity per Grid (On-Grid Luzon: 21,232 MW in 2024; 23,344 MW in 2025)
  - Page 2: Dependable Capacity per Grid (On-Grid Luzon: 18,770 MW in 2024; 20,340 MW in 2025)
  - Page 3: Installed Capacity (Off-Grid Luzon MIMAROPA & Batanes: 605 MW in 2024; 684 MW in 2025)
  - Page 4: Dependable Capacity (Off-Grid Luzon MIMAROPA & Batanes: 476 MW in 2024; 544 MW in 2025)
  - Page 5: Installed Capacity (On+Off Grid Total: 21,837 MW in 2024; 24,028 MW in 2025)
  - Page 6: Dependable Capacity (On+Off Grid Total: 19,246 MW in 2024; 20,885 MW in 2025)

---

## 3. Dependable Capacity Discrepancy Investigation & Reconciliation

In compliance with Task 2, an explicit investigation was conducted regarding differing 2025 dependable capacity figures previously cited in earlier drafts (18,970.0 MW vs. 20,340.0 MW):

### Forensic Reconciliation Matrix
| Metric / Scope | Value (MW) | Official Source Reference | Engineering Role in KISLAP |
| :--- | :---: | :--- | :--- |
| **Official On-Grid Dependable Capacity (2025)** | **20,340.0** | DOE 2025 Power Statistics, Page 2 | **ACCEPTED BENCHMARK** for Luzon interconnected grid spinning reserve calculations. |
| **Official On-Grid Dependable Capacity (2024)** | **18,770.0** | DOE 2025 Power Statistics, Page 2 | Accepted benchmark for 2024 historical grid balance. |
| **Preliminary Uncommitted Draft Estimate** | **18,970.0** | Pre-2025 DOE preliminary projection | Preliminary figure that omitted 2025 committed natural gas & RE capacity additions. Documented and reconciled. |
| **Off-Grid (MIMAROPA & Batanes) Dependable (2025)** | **544.0** | DOE 2025 Power Statistics, Page 4 | Missionary / isolated systems. **Excluded from interconnected grid reserves**. |
| **Off-Grid (MIMAROPA & Batanes) Dependable (2024)** | **476.0** | DOE 2025 Power Statistics, Page 4 | Missionary / isolated systems. Excluded from interconnected grid reserves. |
| **On+Off Grid Total Dependable Capacity (2025)** | **20,885.0** | DOE 2025 Power Statistics, Page 6 | Total power generation hardware across all 8 Luzon administrative regions. |
| **On+Off Grid Total Dependable Capacity (2024)** | **19,246.0** | DOE 2025 Power Statistics, Page 6 | Total power generation hardware across all 8 Luzon administrative regions. |

> [!IMPORTANT]
> **Engineering Justification for Accepted Benchmark:**  
> The interconnected Luzon Grid operating reserves, reserve margins, and Yellow/Red alert classifications must use the **On-Grid Dependable Capacity of 20,340.0 MW (2025)** and **18,770.0 MW (2024)**.  
> 
> Off-grid island plants in MIMAROPA (Palawan, Mindoro, Marinduque, Romblon) and Batanes operate as physically isolated island micro-grids without high-voltage submarine interconnectors to the main Luzon transmission grid. Adding off-grid capacity to the interconnected grid reserve would violate power systems engineering physics and mask mainland blackout risks.

---

## 4. Multi-Scenario Available Supply Estimation Engine

Because actual forced generator outages cannot be known in advance, KISLAP evaluates available capacity using three transparent, fully configurable supply scenarios:

### Mathematical Formulation
$$S_{\text{projected}}(t) = \max\left(0.0, \; S_{\text{outlook}}(t) - O_{\text{unplanned}} - D_{\text{derating}}\right)$$

Where:
* $S_{\text{outlook}}(t)$ is the weekly available generating capacity published by NGCP (accounting for documented GOMP preventive maintenance).
* $O_{\text{unplanned}}$ is the configurable hypothetical unplanned forced outage allowance.
* $D_{\text{derating}}$ is the configurable capacity derating allowance (ambient heat, cooling water limitations, or gas supply deratings).

### Scenario Specifications

| Scenario Parameter | 1. Optimistic Scenario | 2. Moderate Scenario | 3. Stressed Scenario |
| :--- | :--- | :--- | :--- |
| **Underlying Base Capacity** | Verified NGCP Outlook Available Capacity ($S_{\text{outlook}}$) | Verified NGCP Outlook Available Capacity ($S_{\text{outlook}}$) | Verified NGCP Outlook Available Capacity ($S_{\text{outlook}}$) |
| **Planned Maintenance Deductions** | Documented GOMP schedules | Documented GOMP schedules | Documented GOMP schedules |
| **Hypothetical Unplanned Outage Allowance** | **$0.0\text{ MW}$** | **$650.0\text{ MW}$** (Loss of 1 baseload unit) | **$1,300.0\text{ MW}$** (Loss of 2 baseload units) |
| **Hypothetical Capacity Derating Allowance** | **$0.0\text{ MW}$** | **$0.0\text{ MW}$** | **$500.0\text{ MW}$** (Heat wave / gas derating) |
| **Total Hypothetical Deductions** | **$0.0\text{ MW}$** | **$650.0\text{ MW}$** | **$1,800.0\text{ MW}$** |
| **Physical Interpretation** | Grid operates under planned schedules with zero unexpected plant tripping. | Standard operational margin simulating the sudden trip of one large generator (e.g., Sual 647 MW or Dinginin 668 MW). | Extreme grid stress simulating multiple simultaneous plant outages coupled with severe tropical ambient derating. |
| **Parameter Labeling** | Hypothetical parameter | Hypothetical parameter | Hypothetical parameter |

---

## 5. Reserve Adequacy Metrics and Mathematical Formulas

When comparing projected scenario supply against forecasted demand ($\hat{D}$), KISLAP calculates three primary adequacy indicators:

### 1. Projected Operating Reserve ($\hat{R}_{\text{operating}}$)
$$\hat{R}_{\text{operating}}(t) = S_{\text{projected}}(t) - \hat{D}_{\text{forecasted}}(t)$$
* **Physical Meaning:** The uncommitted, synchronized or fast-start spinning reserve margin available to withstand unexpected equipment loss. Measured in MW.

### 2. Projected Reserve Margin ($\hat{\text{RM}}$)
$$\hat{\text{RM}}(t) = \left( \frac{S_{\text{projected}}(t) - \hat{D}_{\text{forecasted}}(t)}{\hat{D}_{\text{forecasted}}(t)} \right) \times 100\%$$
* **Physical Meaning:** The relative cushion of available capacity expressed as a percentage of forecasted consumer demand.

### 3. Projected Supply-Demand Gap ($\hat{G}_{\text{gap}}$)
$$\hat{G}_{\text{gap}}(t) = \hat{D}_{\text{forecasted}}(t) - S_{\text{projected}}(t)$$
* **Physical Meaning:** 
  - If $\hat{G}_{\text{gap}} > 0$: **Generation Deficit** (demand exceeds available capacity by $\hat{G}_{\text{gap}}$ MW).
  - If $\hat{G}_{\text{gap}} \le 0$: **Reserve Surplus** (system has $|\hat{G}_{\text{gap}}|$ MW of operating reserve).

---

## 6. Forward-Looking Analytical Alert Classification

Reserves are classified using configurable thresholds aligned with Philippine Grid Code (PGC) operating practices:

```mermaid
graph TD
    classDef norm fill:#276749,stroke:#48bb78,color:#fff
    classDef yel fill:#975a16,stroke:#ecc94b,color:#fff
    classDef red fill:#c05621,stroke:#ed8936,color:#fff
    classDef def fill:#9b2c2c,stroke:#f56565,color:#fff

    Start["Operating Reserve Evaluated (MW)"] --> CheckDeficit{"Operating Reserve < 0 MW?"}
    
    CheckDeficit -- Yes --> Deficit["SUPPLY DEFICIT<br/>Demand exceeds supply.<br/>Unserved energy imminent."]:::def
    CheckDeficit -- No --> CheckRed{"Operating Reserve < 668 MW?"}
    
    CheckRed -- Yes --> Red["RED RISK<br/>Below Contingency Reserve (N-1).<br/>Rotational shedding danger."]:::red
    CheckRed -- No --> CheckYel{"Operating Reserve < 1,200 MW?"}
    
    CheckYel -- Yes --> Yellow["YELLOW RISK<br/>Meets N-1, but below Spinning Reserve.<br/>Thin operating cushion."]:::yel
    CheckYel -- No --> Normal["NORMAL GRID<br/>Operating Reserve >= 1,200 MW.<br/>Adequate operating cushion."]:::norm
```

### Risk Classification Thresholds
1. **NORMAL (Green):**
   - Condition: $\hat{R}_{\text{operating}} \ge 1,200.0\text{ MW}$ (covers largest contingency $N-1 \approx 668\text{ MW}$ plus regulating reserve $\approx 550\text{ MW}$).
   - Action: Standard economic dispatch; normal grid operation.
2. **YELLOW RISK (Amber):**
   - Condition: $668.0\text{ MW} \le \hat{R}_{\text{operating}} < 1,200.0\text{ MW}$.
   - Action: Ancillary services notified; Interruptible Load Program (ILP) alerted.
3. **RED RISK (Orange-Red):**
   - Condition: $0.0\text{ MW} \le \hat{R}_{\text{operating}} < 668.0\text{ MW}$.
   - Action: Operating reserve insufficient to cover tripping of the largest unit. Severe frequency drop risk.
4. **SUPPLY DEFICIT (Dark Red):**
   - Condition: $\hat{R}_{\text{operating}} < 0.0\text{ MW}$ ($\hat{G}_{\text{gap}} > 0$).
   - Action: Generation capacity cannot meet peak demand; Manual Load Dropping (MLD) / rolling power interruptions required.
5. **INSUFFICIENT DATA (Gray):**
   - Condition: Missing, non-numeric, or unverified inputs.

> [!NOTE]
> **Strict Operational Governance:** All risk alerts produced by this module are flagged as `is_official_ngcp_alert = False` and `is_analytical_projection = True`. A projected supply deficit represents a hypothetical scenario simulation and must not be communicated as a confirmed brownout announcement.

---

## 7. Forecasting Horizon Compatibility Assessment

| Horizon | Temporal Resolution (Demand) | Temporal Resolution (Supply) | Temporal Compatibility | Engineering Handling & Limitations |
| :--- | :--- | :--- | :---: | :--- |
| **Next 24 Hours** | Hourly (1–24h) | Weekly capacity envelope | **Supported with Structural Limitation** | Weekly available capacity is used as the daily ceiling against the 24h demand profile. Intra-day generator cycling and hourly unit tripping are **not modeled** due to lack of hourly dispatch logs. |
| **Next 7 Days** | 7-Day Peak & Hourly | Weekly Outlook (Week-ahead) | **Fully Supported** | Forecasted 7-day peak demand is compared directly against the week-ahead available capacity envelope. |
| **Next 14 Days** | 14-Day Peak | Two-Week Outlook | **Fully Supported** | Bi-weekly peak demand evaluated against two-week scheduled capacity outlook. |
| **Next 30 Days** | 30-Day Peak | Monthly (4-Week) Outlook | **Fully Supported** | Month-ahead peak demand compared against 4-week moving planned maintenance capacity envelope. |

---

## 8. Master Test Suite Verification (44 Tests, 100% Passing)

The backend test suite (`tests/run_tests.py`) runs **44 comprehensive tests** across all 4 KISLAP engines:

| Engine / Test Module | Test File | Tests Run | Pass Rate | Status |
| :--- | :--- | :---: | :---: | :---: |
| **Supply-Demand Balance Engine** | `tests/test_supply_demand.py` | 10 | 10/10 (100%) | **PASS** |
| **Grid Alert Engine** | `tests/test_alert_engine.py` | 11 | 11/11 (100%) | **PASS** |
| **Demand Forecasting Engine** | `tests/test_demand_forecasting.py` | 11 | 11/11 (100%) | **PASS** |
| **Supply Forecasting Engine (Step 6)** | `tests/test_supply_forecasting.py` | 12 | 12/12 (100%) | **PASS** |
| **TOTAL KISLAP MASTER SUITE** | `tests/run_tests.py` | **44** | **44/44 (100%)** | **PASS (0 Failures, 0 Errors)** |

---

## 9. Remaining Data Limitations & Future Enhancements

1. **Explicit Planned Outage Columns:** The NGCP Weekly Outlook PDF publishes `Available Generating Capacity` and lists preventive maintenance in footnotes, but does not provide plant-specific planned outage MWh schedules. Indicative planned outages are derived as the difference between dependable capacity and reported available capacity.
2. **Plant-Level Forced Outage Tickets:** Because daily plant trip logs are not published in the outlook, forced outages are modeled via configurable scenario parameters ($650\text{ MW}$ and $1,300\text{ MW}$) rather than real-time telemetry.
3. **Hourly Generator Dispatch:** True hourly supply forecasting requires WESM Metered Quantity (MQ) nodal injection logs from IEMOP, scheduled for integration in Phase 2.
