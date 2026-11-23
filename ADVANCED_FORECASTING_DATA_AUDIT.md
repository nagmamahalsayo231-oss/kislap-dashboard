# KISLAP ADVANCED ELECTRICITY FORECASTING DATA AUDIT
## Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts
**Geographic Scope: LUZON ONLY (NCR, CAR, Regions I–V, MIMAROPA Off-Grid)**  
**Target Milestone: Step 11 — Advanced Demand & Supply Forecasting Engine**  
**Audit Date:** November 8, 2026  

---

## 1. Executive Summary & Core Data Boundary Findings

This audit establishes the empirical foundations, temporal coverage, data frequencies, and methodological boundaries for future electricity demand and supply forecasting in KISLAP.

> [!CRITICAL]
> ### The 2025 vs. 2026 Data Boundary Rule
> - **Historical Hourly Demand Telemetry (`luzon_hourly_demand_long_2013_2025.csv`):** Spans exactly **13 full calendar years (2013–2025)**, comprising **113,952 continuous hourly records**. The latest verified actual observation is **December 31, 2025 at 24:00 PST**.
> - **Zero Synthetic Real-Time Telemetry:** No official hourly SCADA dispatch records for 2026 are published in the open archives. **KISLAP will NOT pretend that 2025 historical data represents live 2026 demand.**
> - **Methodological Distinction:**
>   1. **Model Projections:** Hourly forward-looking projections for 2026 are generated using validated time-series models (Harmonic Fourier Regression, Holt-Winters Exponential Smoothing, Adaptive Hybrid, Seasonal Naive) trained on verified 2013–2025 historical series.
>   2. **Official Forward Outlooks:** Official NGCP Weekly Power Outlook records (`luzon_weekly_supply_outlook.csv`) provide weekly peak demand and available capacity envelopes extending through **Week 52 of 2026 (December 27, 2026)**.
>   3. **Monthly Peak Archive:** Official monthly system peaks (`luzon_system_peak_monthly_2008_2026.csv`) provide audited coincident monthly peak observations through **September 2026**.

---

## 2. Dataset-by-Dataset Forensic Audit

| Dataset Filename | Frequency | Earliest Date | Latest Observation | Total Records | Missing / Nulls | Duplicate Keys | Data Source | Forecast Variables Available |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---|:---|
| `luzon_hourly_demand_long_2013_2025.csv` | Hourly | 2013-01-01 01:00 | 2025-12-31 24:00 | 113,952 | 0 (0.0%) | 0 | NGCP System Operations / TransCo | `Demand_MW`, `Hour`, `Day_Of_Week`, `Month`, `Year` |
| `luzon_hourly_demand_wide_2013_2025.csv` | Daily (24h vector) | 2013-01-01 | 2025-12-31 | 4,748 | 0 (0.0%) | 0 | NGCP / TransCo | `H01`–`H24`, `Daily_Min_MW`, `Daily_Max_MW`, `Daily_Mean_MW`, `Daily_Total_MWh`, `Daily_Peak_Hour` |
| `luzon_system_peak_monthly_2008_2026.csv` | Monthly | January 2008 | September 2026 | 225 | 0 (0.0%) | 0 | NGCP System Peak Bulletins | `Peak_Demand_MW`, `Occurrence_Date`, `Occurrence_Time` |
| `luzon_weekly_supply_outlook.csv` | Weekly | 2024-01-01 (W01 2024) | 2026-12-27 (W52 2026) | 156 | 0 (0.0%) | 0 | NGCP Grid Operating & Maintenance Program (GOMP) Annex 1 | `Dependable MW`, `Available MW`, `Planned Outage Derived MW`, `Demand MW`, `Operating Margin MW`, Technology Breakdown |
| `luzon_weather_monthly_normals_pagasa.csv` | Monthly Normals | Climatological Normal Period (1991–2020) | 72 rows (6 stations × 12 months) | 72 | 0 (0.0%) | 0 | PAGASA Climatology & Agrometeorology Division (CAD) | `Mean_Temp_C`, `Max_Temp_C`, `Min_Temp_C`, `Relative_Humidity_Pct`, `Rainfall_mm`, `Heat_Index_C` |
| `luzon_genco_capacity_portfolio.csv` | Plant Portfolio Snapshot | 2024–2025 Verified Benchmark | Current Operational Snapshot | 38 | 0 (0.0%) | 0 | DOE EPIMB & Verified GenCo Annual Disclosures | `Installed_Capacity_MW`, `Dependable_Capacity_MW`, `Technology`, `Primary_Fuel`, `Province` |

---

## 3. Supported Forecasting Horizons & Granularity Alignment

| Horizon Category | Forecast Horizon | Output Granularity | Underlying Model Methodology | Primary Supply Data Baseline | Temporal Compatibility Status |
|:---|:---|:---:|:---|:---|:---:|
| **Short-Term** | **Next 24 Hours** | Hourly (1–24h) | Adaptive Hybrid / Fourier Harmonic Regression | Weekly Available Capacity Ceiling / Peak Envelope | Supported with Structural Limitation *(No hourly unit commitment published)* |
| **Short-Term** | **Next 48 Hours** | Hourly (1–48h) | Adaptive Hybrid / Multi-Seasonal Harmonic | Weekly Available Capacity Ceiling | Supported with Structural Limitation |
| **Short-Term** | **Next 72 Hours** | Hourly (1–72h) | Adaptive Hybrid / Holt-Winters Exponential Smoothing | Weekly Available Capacity Ceiling | Supported with Structural Limitation |
| **Medium-Term** | **Next 7 Days (Week-Ahead)** | Hourly (1–168h) & Daily Peak | Adaptive Hybrid & Seasonal Naive (168h cycle) | NGCP GOMP Week-Ahead Available Capacity Envelope | **Fully Supported** |
| **Medium-Term** | **Next 14 Days (Two-Week)** | Hourly (336h) & Daily Aggregates | Multi-Seasonal Harmonic + Weather-Cooling Adjustment | Bi-Weekly Scheduled Capacity Envelope | **Fully Supported** |
| **Medium-Term** | **Next 30 Days (Month-Ahead)** | Daily Peak / Mean / Min & Hourly Cycle | Harmonic Regression + Trend Decomposition | 4-Week Moving GOMP Maintenance Capacity | **Fully Supported** |
| **Longer-Term** | **Next Calendar Month** | Daily Peak / Mean / Monthly Total | Seasonal Decomposition + Climatological Heat Normal | Monthly GOMP Planned Capacity | **Fully Supported** |
| **Longer-Term** | **Next 3 Months (Quarter)** | Weekly Peak & Monthly Aggregates | Monthly Peak Autoregression + Seasonal Normal | Quarterly GOMP Maintenance Envelope (13 weeks) | **Fully Supported** |
| **Longer-Term** | **Next 6 Months** | Monthly Peak & Total Energy (TWh) | Monthly Peak Autoregression / Growth Trend | Semi-Annual GOMP Maintenance Envelope (26 weeks) | **Fully Supported** |
| **Longer-Term** | **Next 12 Months (Annual)** | Monthly Coincident Peaks (MW) | Macro Peak Trend (CAGR) + Monthly Peak Historical Model | Annual GOMP Maintenance Envelope (52 weeks) | **Fully Supported** |

---

## 4. Methodological Guardrails & Scientific Integrity Commitments

1. **No Hourly Supply Fabrication:** The official NGCP Weekly Power Outlook publishes weekly capacity envelopes (MW) and scheduled GOMP planned maintenance outages (MW), not hourly unit commitment or generator dispatch curves. KISLAP will **never fabricate an hourly generator dispatch curve** for supply. For short-term horizons (24h–72h), the weekly available capacity ceiling is evaluated against the hourly demand trajectory.
2. **Explicit Prediction Intervals:** Point forecasts must always be accompanied by statistically derived confidence bands:
   - **80% Prediction Interval:** $\pm 1.28 \times \text{RMSE}_{\text{oos}}$
   - **95% Prediction Interval:** $\pm 1.96 \times \text{RMSE}_{\text{oos}}$
3. **Decoupling Supply Shortage from Customer Outages:** A projected supply deficit ($\text{Demand} > \text{Available Supply}$) indicates **bulk grid generation deficit**, triggering simulated rotational load-shedding (Manual Load Dropping / MLD). It is **not** an empirical prediction of a localized distribution blackout.
4. **MIMAROPA & Batanes Off-Grid Isolation:** Off-grid island mini-grids (Palawan, Mindoro, Marinduque, Romblon, Batanes) operate isolated 60 Hz diesel/hybrid networks and are strictly segregated from interconnected Luzon Grid reserves.
