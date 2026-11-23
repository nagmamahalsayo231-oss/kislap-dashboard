# KISLAP: Power Interruption Analytics & Predictive Risk Modeling Documentation
## Historical Disturbance Auditing, Relational Event Schema, Data Sufficiency Governance, and Reserve-Based Vulnerability Indexing

**System:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Document ID:** `INTERRUPTION_ANALYTICS_DOCUMENTATION.md`  
**Geographic Scope:** **LUZON ONLY** (NCR, CAR, Region I to V, and MIMAROPA Off-Grid)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid  
**Status:** Official Engineering & Governance Specification  
**Date:** November 2026  

---

## 1. Executive Summary & Core Engineering Principles

This document specifies the scientific methodology, relational data architecture, statistical diagnostics, and predictive modeling governance for the **Power Interruption Analytics & Risk Modeling Engine** within the KISLAP system.

### Core Architectural Mandates
1. **Zero-Fabrication Integrity:** Because an exhaustive forensic audit confirmed that zero (0) historical customer power interruption event logs exist in the repository, **no synthetic or simulated blackout logs have been created**.
2. **Predictive Modeling Restraint:** In strict compliance with data science ethics and power systems engineering principles, machine learning models will **not** be trained on empty, simulated, or fabricated outage data. When evaluated, the predictive system formally reports:
   ```text
   INSUFFICIENT HISTORICAL INTERRUPTION DATA FOR MODEL TRAINING
   ```
3. **Categorical Boundary Separation:** The system enforces strict categorical separation between:
   - **Forecasted Demand** (consumer load trajectory in MW)
   - **Scenario-Based Available Supply** (dispatchable generation capacity in MW)
   - **Projected Reserve Adequacy** (operating reserve MW and reserve margin %)
   - **Historical Interruption Occurrence** (verified realized blackout logs)
   - **Analytical Interruption Risk** (heuristic vulnerability score $0.0 - 1.0$)
4. **Physical Reality Rule:** A generation supply deficit or thin operating reserve increases grid vulnerability to frequency instability and rotational shedding, but is **not** definitive physical proof that an interruption will occur (as emergency demand response, voltage reductions, or industrial interruptible load programs may avert feeder tripping).

---

## 2. Standardized Relational Interruption Schema

To ensure that incoming external disturbance reports can be normalized seamlessly upon acquisition, KISLAP defines the **13-column standardized schema** in [`cleaned_datasets/luzon_power_interruptions.csv`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/cleaned_datasets/luzon_power_interruptions.csv):

| Column Name | Data Type | Nullable | Units / Allowed Values | Validation Rule & Engineering Description |
| :--- | :--- | :---: | :--- | :--- |
| `Event_ID` | `VARCHAR(32)` | No | Alphanumeric (e.g. `LZO-2024-001`) | Unique event identifier assigned by reporting authority. Primary key. |
| `Start_DateTime` | `DATETIME` | No | ISO-8601 `YYYY-MM-DD HH:MM:SS` | Timestamp when electrical interruption commenced. |
| `End_DateTime` | `DATETIME` | Yes | ISO-8601 `YYYY-MM-DD HH:MM:SS` | Timestamp when electrical service was fully restored. Must be $\ge \text{Start\_DateTime}$. |
| `Duration_Minutes` | `FLOAT` | Yes | Minutes ($\ge 0.0$) | Elapsed interrupted duration. Derived as $(\text{End} - \text{Start})$ in minutes if null. |
| `Province` | `VARCHAR(64)` | No | Recognized Luzon Province | Must belong to one of 38 Luzon provinces across the 8 regions. |
| `Municipality` | `VARCHAR(64)` | Yes | Text string | Local government unit or city affected. |
| `Region` | `VARCHAR(32)` | No | `NCR`, `CAR`, `Region I` to `V`, `Region IV-B` | Administrative region in Luzon. |
| `Distribution_Utility` | `VARCHAR(64)` | No | Text string | Operating utility (e.g. `Meralco`, `BATELEC I/II`, `BENECO`, `PENELCO`, `CASURECO`). |
| `Affected_Customers` | `INTEGER` | Yes | Count ($\ge 0$) | Total metered customer accounts disconnected during the incident. |
| `Interruption_Cause` | `VARCHAR(128)` | No | Text description | Root cause (e.g. `Generator Trip`, `Transmission Line Fault`, `Typhoon`, `Feeder Fault`). |
| `Grid_or_Distribution_Level` | `VARCHAR(32)` | No | `Bulk Grid (Generation)`, `Bulk Grid (Transmission)`, `Distribution Level` | Electrical topology layer where fault originated. |
| `Source` | `VARCHAR(64)` | No | Text string | Authoritative source identifier (e.g. `NGCP_SIR`, `DOE_EPIMB`, `ERC_RDWR`, `NEA_MIR`). |
| `Verification_Status` | `VARCHAR(32)` | No | `Verified Official`, `Preliminary Advisory`, `Unverified` | Data credibility classification. |

---

## 3. Physical Distinction Between Interruption Classes

KISLAP strictly segregates interruption records according to grid topology and causality:

```mermaid
flowchart TD
    classDef bulk fill:#1a365d,stroke:#3182ce,color:#fff
    classDef dist fill:#234e52,stroke:#319795,color:#fff
    classDef plan fill:#744210,stroke:#d69e2e,color:#fff
    classDef unplan fill:#9b2c2c,stroke:#e53e3e,color:#fff

    All["Luzon Interruption Event Universe"]
    
    All --> Topo{"Grid Level / Topology"}
    Topo --> Bulk["1. Bulk Grid Disturbances<br/>(Generation Loss & 500kV/230kV Grid Tripping)"]:::bulk
    Topo --> Dist["2. Distribution Network Outages<br/>(Feeder Level 13.8kV/34.5kV / Pole Damage)"]:::dist

    Bulk --> NatureB{"Nature"}
    Dist --> NatureD{"Nature"}

    NatureB --> PlanB["Planned Transmission Maintenance<br/>(Advance statutory customer advisory)"]:::plan
    NatureB --> UnplanB["Unplanned Bulk Emergencies<br/>(Unit trips, under-frequency load shedding)"]:::unplan

    NatureD --> PlanD["Planned Distribution Maintenance<br/>(Pole replacement, transformer servicing)"]:::plan
    NatureD --> UnplanD["Unplanned Local Faults<br/>(Vehicular accident, tree contact, transformer blow)"]:::unplan
```

### Operational Differences
1. **Bulk Grid Disturbances:** Involve the high-voltage transmission backbone (NGCP) or major centralized generating stations ($>100\text{ MW}$). May cause frequency dips below $59.4\text{ Hz}$, triggering automatic Under-Frequency Load Shedding (UFLS) or Manual Load Dropping (MLD).
2. **Distribution-Level Interruptions:** Localized to specific distribution substations or feeders. Affects local customers without threatening grid frequency or transmission synchronism.
3. **Planned Maintenance:** Subject to statutory 3 to 7-day advance public notifications under ERC guidelines.
4. **Unplanned Outages:** Sudden, stochastic events caused by equipment failure, lightning strikes, severe weather, or supply shortfalls.

---

## 4. Analytical Metrics & Reliability Formulas

Implemented in [`src/interruption_analytics.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/src/interruption_analytics.py), the engine computes standard power systems reliability indices aligned with the Philippine Distribution Code (PDC) and ERC guidelines:

### 1. Interruption Frequency & Duration
* **Total Event Count ($N$):** $N = \sum_{i=1}^{k} 1$
* **Total Interrupted Duration ($D_{\text{total}}$):**
  $$D_{\text{total}} = \sum_{i=1}^{k} \text{Duration}_i \quad \text{(minutes)}$$
* **Mean Interruption Duration (MID):**
  $$\text{MID} = \frac{1}{k} \sum_{i=1}^{k} \text{Duration}_i \quad \text{(minutes)}$$
  *(Returns `NaN` if $k = 0$, preventing division-by-zero).*

### 2. Standard Reliability Indices (ERC / IEEE 1366 Standards)
* **System Average Interruption Frequency Index (SAIFI):**
  $$\text{SAIFI} = \frac{\sum_{i=1}^{k} N_i}{N_T} \quad \left[\frac{\text{customer interruptions}}{\text{customer}}\right]$$
  Where $N_i$ is the number of interrupted customers in event $i$, and $N_T$ is the total customer base of the grid/utility (~12,500,000 customers in Luzon).
* **System Average Interruption Duration Index (SAIDI):**
  $$\text{SAIDI} = \frac{\sum_{i=1}^{k} (r_i \times N_i)}{N_T} \quad \left[\frac{\text{customer minutes}}{\text{customer}}\right]$$
  Where $r_i$ is the restoration duration of event $i$ in minutes.
* **Customer Average Interruption Duration Index (CAIDI):**
  $$\text{CAIDI} = \frac{\text{SAIDI}}{\text{SAIFI}} = \frac{\sum (r_i \times N_i)}{\sum N_i} \quad \text{(minutes per interrupted customer)}$$
  Represents the average outage restoration time experienced by interrupted customers.

---

## 5. Machine Learning Modeling Framework & Data Sufficiency Governance

Implemented in [`src/interruption_forecasting.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/src/interruption_forecasting.py), the predictive modeling module strictly enforces data validation prior to allowing model training:

```mermaid
flowchart TD
    classDef check fill:#1a365d,stroke:#3182ce,color:#fff
    classDef refuse fill:#9b2c2c,stroke:#e53e3e,color:#fff
    classDef train fill:#234e52,stroke:#319795,color:#fff

    Start["check_training_data_sufficiency()"]:::check
    CountCheck{"Verified Historical Records >= 100?"}:::check
    
    Start --> CountCheck
    CountCheck -- No (Current Repo State: 0 Records) --> Refuse["REFUSAL STATE EMITTED:<br/>'INSUFFICIENT HISTORICAL INTERRUPTION DATA FOR MODEL TRAINING'<br/>Model Training Halted"]:::refuse
    CountCheck -- Yes (Future Ingestion) --> Split["Chronological Train/Test Split (80/20)<br/>Zero Temporal Leakage"]:::train
    Split --> Baseline["Baseline Classifier Evaluation"]:::train
    Split --> MLModel["Candidate ML Classification<br/>(Logistic Regression / Random Forest)"]:::train
    MLModel --> Metrics["Evaluate Precision, Recall, F1, ROC-AUC"]:::train
```

### Chronological Train-Test Partitioning Rule
* Time-series records must **never be randomly shuffled**, as random k-fold cross-validation causes future event leakage into past training slices.
* Partitioning is strictly chronological:
  $$\text{Train Set} = \{e(t) \mid t \le T_{\text{split}}\}, \quad \text{Test Set} = \{e(t) \mid t > T_{\text{split}}\}$$

---

## 6. Analytical Grid Vulnerability Risk Scorer (Heuristic Reserve-Risk Index)

To bridge the gap while empirical interruption records are being acquired, KISLAP provides an **Analytical Grid Vulnerability Risk Scorer** that evaluates forward-looking reserve margins from Step 6:

### Mathematical Formulation
$$\text{Risk Score} = f\left(\hat{R}_{\text{operating}}, \; \hat{\text{RM}}, \; \hat{D}_{\text{peak}}, \; C_R, \; R_R\right) \in [0.0, \; 1.0]$$

| Risk Tier | Operating Reserve Condition | Reserve Margin (%) | Risk Score | Status Color | Physical Grid Operational Reality |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **🟢 LOW RISK** | $\hat{R}_{\text{operating}} \ge 1,200.0\text{ MW}$ | $\ge 20\%$ | **$0.05 - 0.20$** | `#38A169` | Total spinning reserve requirement met ($N-1$ contingency + regulating reserve). Standard economic dispatch; very low interruption risk. |
| **🟡 MODERATE / ELEVATED** | $668.0\text{ MW} \le \hat{R}_{\text{operating}} < 1,200.0\text{ MW}$ | $5\% - 19\%$ | **$0.25 - 0.55$** | `#D69E2E` | Meets single largest contingency ($N-1 \approx 668\text{ MW}$), but spinning reserve is thin. High probability of NGCP Yellow Alert. |
| **🔴 HIGH RISK** | $0.0\text{ MW} \le \hat{R}_{\text{operating}} < 668.0\text{ MW}$ | $0\% - 4.9\%$ | **$0.60 - 0.85$** | `#DD6B20` | Operating reserve is less than largest unit. Grid is highly vulnerable to unit tripping and sudden frequency collapse. NGCP Red Alert expected. |
| **⚠️ CRITICAL DEFICIT** | $\hat{R}_{\text{operating}} < 0.0\text{ MW}$ | $< 0\%$ | **$0.90 - 1.00$** | `#E53E3E` | Supply shortfall; peak demand exceeds available generation capacity. Rotational Manual Load Dropping (MLD) is physically required to prevent total blackout. |

> [!WARNING]
> **Operational Attribution Notice:** The Analytical Risk Score is an engineering indicator of grid margin tightness, **not** an official NGCP grid advisory, legal declaration, or confirmed brownout announcement.

---

## 7. Master Test Suite Verification (64 Tests, 100% Passing)

All analytical functions, geographic filters, schema validators, sufficiency checks, and reserve-risk calculators are validated by [`tests/run_tests.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/tests/run_tests.py):

| Test Suite Module | Test Domain | Tests Run | Pass Rate |
| :--- | :--- | :---: | :---: |
| `tests/test_supply_demand.py` | Supply-Demand Engine | 10 | 10/10 (100%) |
| `tests/test_alert_engine.py` | Grid Alert Engine | 11 | 11/11 (100%) |
| `tests/test_demand_forecasting.py` | Demand Forecasting Engine | 11 | 11/11 (100%) |
| `tests/test_supply_forecasting.py` | Scenario Supply Forecasting | 12 | 12/12 (100%) |
| `tests/test_interruption_analytics.py` | Interruption Analytics Engine (Step 7) | 10 | 10/10 (100%) |
| `tests/test_interruption_forecasting.py` | Predictive Interruption Risk (Step 7) | 10 | 10/10 (100%) |
| **TOTAL KISLAP MASTER TEST SUITE** | **All 5 Core Analytical Engines** | **64** | **64/64 (100%)** |
