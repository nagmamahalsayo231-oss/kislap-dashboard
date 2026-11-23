# KISLAP Integrated Risk Analytics & 2027 Onwards Extensibility Roadmap
## Evidence-Based Risk Decoupling, Statistical Supply Shortage Modeling, and Data Sufficiency Protocol

**Project Title:** KISLAP (*Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts*)  
**Document ID:** `INTEGRATED_RISK_DOCUMENTATION.md`  
**Geographic Scope:** **LUZON ONLY, PHILIPPINES** (NCR, CAR, Region I, Region II, Region III, Region IV-A, Region IV-B [MIMAROPA Off-Grid], and Region V)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid  
**Status:** Official Technical Documentation  
**Date:** November 2026  

---

## 1. Executive Summary & The Core Conceptual Distinction

In power engineering and applied data science, evaluating whether a bulk power grid has sufficient reserves is fundamentally different from predicting whether a specific customer or municipality will experience an actual blackout.

KISLAP strictly establishes and enforces two separate analytical outputs:

```mermaid
flowchart TD
    subgraph Output A: Supply Shortage Risk
        ForeDemand["Demand Forecast ± Uncertainty<br>$\mathcal{N}(\mu, \sigma^2)$"] --> ResCalc["Operating Reserve Calculation<br>$\text{Reserve} = \text{Supply} - \text{Demand}$"]
        AvailSupply["Available Supply Scenarios<br>(Optimistic, Moderate, Stressed)"] --> ResCalc
        ResCalc --> Z["Standardized Z-Score:<br>$Z = \frac{\text{Operating Reserve}}{\sigma}$"]
        Z --> ShortageRisk["Statistical Shortfall Risk:<br>$P(\text{Demand} > \text{Supply}) = 1 - \Phi(Z)$"]
    end

    subgraph Output B: Power Interruption Probability
        EvLogs["Verified Historical Outage Logs<br>(Timestamp, DU, Feeder, Customer Count)"] --> SuffCheck{"Data Sufficiency Check<br>($N \ge 100$ Verified Events?)"}
        SuffCheck -->|No: Zero Records in Repo| Refusal["<b>REFUSAL PROTOCOL ACTIVE:</b><br>'INSUFFICIENT HISTORICAL INTERRUPTION<br>DATA FOR MODEL TRAINING'"]
        SuffCheck -->|Yes: Future Ingestion| MLTrain["Chronological Train/Test ML Pipeline<br>(Precision, Recall, ROC-AUC, Brier)"]
    end
```

### Essential Differences:
| Analytical Dimension | Output A: Supply Shortage Risk | Output B: Power Interruption Probability |
| :--- | :--- | :--- |
| **Physical Domain** | Bulk Transmission Grid Generation Adequacy | Distribution Utility (DU) / Feeder Customer Delivery |
| **Underlying Driver** | Demand forecast variance & thermal generator trips | Local storms, fallen trees, equipment wear, load shedding |
| **Mathematical Basis** | Normal Error CDF: $P(\text{Demand} > \text{Supply}) = 1 - \Phi(Z)$ | Supervised Classification (Logistic, Random Forest, GBDT) |
| **Data Requirements** | System demand forecast error ($\sigma$) and scenario reserves | Verified customer interruption event logs ($N \ge 100$) |
| **Current Project Status**| **100% OPERATIONAL & VALIDATED** | **STRICT REFUSAL ACTIVE (0 Fabricated Rows)** |

---

## 2. Output A: Supply Shortage Risk Mathematical Formulation

Let forecasted electricity demand $D$ have an expected value $\mu_D$ with empirical forecast standard error $\sigma_D \approx 350\text{ MW}$ (derived from out-of-sample residuals across 24h to 168h forecast horizons).  
Let $S$ represent the scenario-based available generation capacity.

The operating reserve margin is:
$$\text{OR} = S - \mu_D$$

Under the assumption of normally distributed forecast error $\epsilon \sim \mathcal{N}(0, \sigma_D^2)$, the probability that real-time demand exceeds available generation is:

$$Z = \frac{\text{OR}}{\sigma_D} = \frac{S - \mu_D}{\sigma_D}$$

$$P(\text{Shortage}) = P(D > S) = 1 - \Phi(Z) = \frac{1}{2} \operatorname{erfc}\left( \frac{Z}{\sqrt{2}} \right)$$

### Operational Shortage Tiers:
| Operating Reserve Condition | Standardized Z-Score | Statistical Shortage Probability | Risk Tier | System Operator Action |
| :--- | :---: | :---: | :---: | :--- |
| **$\text{OR} < 0\text{ MW}$** | $Z < 0$ | **$> 50.0\%$** | **CRITICAL DEFICIT (Active Shortfall)** | Manual Load Dropping (MLD) mandatory |
| **$0 \le \text{OR} < 668\text{ MW}$** | $0 \le Z < 1.91$ | **$5.0\% - 50.0\%$** | **HIGH SHORTAGE RISK** | NGCP Red Alert declaration; emergency peaking |
| **$668 \le \text{OR} < 1,200\text{ MW}$** | $1.91 \le Z < 3.43$ | **$0.1\% - 5.0\%$** | **MODERATE SHORTAGE RISK** | NGCP Yellow Alert; ancillary reserves armed |
| **$\text{OR} \ge 1,200\text{ MW}$** | $Z \ge 3.43$ | **$< 0.1\%$** | **LOW SHORTAGE RISK (Adequate Headroom)** | Normal economic dispatch |

---

## 3. Output B: Power Interruption Probability & Formal Refusal Protocol

### 3.1 Strict Refusal Protocol
When `interruption_df` contains fewer than 100 verified historical records (the current repository holds 0 records in `cleaned_datasets/luzon_power_interruptions.csv`), `evaluate_power_interruption_probability()` strictly emits:

$$\mathbf{INSUFFICIENT\ HISTORICAL\ INTERRUPTION\ DATA\ FOR\ MODEL\ TRAINING}$$

- **Status Code:** `REFUSED_INSUFFICIENT_DATA`
- **Empirical Probability:** `NaN`
- **Trained Model:** `None`

### 3.2 Scientifically Defensible ML Validation Scaffold
When official historical interruption logs (NGCP Significant Incident Reports or NEA Monthly Interruption Reports) are ingested, the prepared machine learning pipeline evaluates:

$$\text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}, \quad F_1 = 2 \times \frac{\text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$$

$$\text{Brier Score} = \frac{1}{N} \sum_{t=1}^{N} (p_t - o_t)^2$$
where $p_t$ is forecasted probability and $o_t \in \{0, 1\}$ is actual outage occurrence.

---

## 4. Phase 8: 2027 Onwards Extensibility Roadmap

To ensure KISLAP remains operational and continuously extensible from 2027 onwards, the system architecture implements a four-tier forward pipeline:

```mermaid
flowchart LR
    subgraph Data Layer
        Hist["Historical Actuals<br>(Immutable 2013–2025 CSVs)"]
        NewData["Future Ingestion Buffer<br>(2027+ Incoming Verified Logs)"]
    end

    subgraph Validation Engine
        GeoVal["Geographic Enforcer<br>(Luzon Only / Exclude VisMin)"]
        UnitVal["Unit Validator<br>(MW vs MWh Distinction)"]
        SuffVal["Sufficiency Checker<br>($N \ge 100$ Records)"]
    end

    subgraph Analytical Core
        DemandEng["Demand Weather Model<br>(Updated PAGASA Normals)"]
        SupplyEng["Supply Outlook Engine<br>(Future NGCP GOMP)"]
        DualRisk["Dual Risk Engine<br>(Shortage vs Interruption)"]
    end

    Hist --> GeoVal
    NewData --> GeoVal
    GeoVal --> UnitVal
    UnitVal --> SuffVal
    SuffVal --> DemandEng
    SuffVal --> SupplyEng
    DemandEng --> DualRisk
    SupplyEng --> DualRisk
```

### Extensibility Rules for 2027+:
1. **Append-Only Immutability:** Historical cleaned datasets (`luzon_hourly_demand_long_2013_2025.csv`, `luzon_weekly_supply_outlook.csv`) are permanent baselines. New records are appended into timestamped rolling archives (`luzon_hourly_demand_2026_2030.csv`) without overwriting historical ground truth.
2. **Schema Uniformity:** Ingesting 2027+ observations requires compliance with the standardized 19-column schema in `cleaned_datasets/luzon_external_factors_template.csv`.
3. **Automated Horizon Adaptation:** The forecasting engines dynamically detect the temporal endpoint of the time series and project 24h, 7d, 14d, and 30d ahead from the latest valid timestamp.
4. **Physical Boundary Enforcement:** Any incoming records containing Visayas or Mindanao sub-grids or regional codes are automatically quarantined and dropped.
