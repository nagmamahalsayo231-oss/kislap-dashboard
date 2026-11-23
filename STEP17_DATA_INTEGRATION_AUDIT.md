# KISLAP STEP 17 — DATA INTEGRATION AUDIT

**System:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Document:** Step 17 Data Integration and Provenance Audit  
**Date:** 2026-11-12  
**Geographic Scope:** Luzon Grid Only (NCR, CAR, Region I, Region II, Region III, Region IV-A, Region V, MIMAROPA Off-Grid)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid

---

## 1. Data Provenance and Lineage Framework

Step 17 integrates telemetry, model outputs, official regulatory registries, and climatological baselines across 8 core KISLAP domains:

```
                                +-------------------------------------------+
                                | KISLAP INTEGRATED RISK ENGINE (STEP 17)   |
                                +-------------------------------------------+
                                                      |
         +--------------------+-----------------------+---------------------+--------------------+
         |                    |                       |                     |                    |
         v                    v                       v                     v                    v
[Demand Forecasting]  [Supply Forecasting]   [GenCo Monitoring]    [Weather Intel]      [Brownout Tracking]
113,952 Hours         156 Outlook Weeks      38 Audited Plants     6 Synoptic Stations  Active Feeder Intake
2013-2025 Telemetry   2024-2026 Grid Data    16,929 MW Dependable  PAGASA 1991-2020     Sample Quarantine
         |                    |                       |                     |                    |
         +--------------------+-----------------------+---------------------+--------------------+
                                                      |
                                                      v
                                      [Deterministic Balance & Margins]
                                      Supply-Demand Balance = Avail - Demand
                                      Reserve Margin (%) = (Bal / Dem) * 100
                                                      |
                                                      v
                                      [Decoupled Assessment Outputs]
                                  Output 1: Grid Shortage Risk (Bulk Level)
                                  Output 2: Interruption Risk (Feeder Level)
```

---

## 2. Integrated Dataset Lineage Table

| Dataset Identifier | Physical Path | Source Authority | Temporal Range | Verification Status | Role in Step 17 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `luzon_hourly_demand_long_2013_2025.csv` | `cleaned_datasets/` | DOE / NGCP System Operations | 2013-01-01 to 2025-12-31 | Audited Official | Historical load profile training, diurnal cycle baselines |
| `luzon_weekly_supply_outlook.csv` | `cleaned_datasets/` | DOE / NGCP 2024-2026 Outlook | 2024 Week 1 to 2026 Week 52 | Audited Official | Dependable supply, available capacity, planned/forced deratings |
| `luzon_power_plant_registry.csv` | `cleaned_datasets/` | DOE EPIMB Power Statistics | 2025 Official List | Audited Official | 38 audited power plants, coordinates, dependable MW ratings |
| `luzon_genco_capacity_portfolio.csv` | `cleaned_datasets/` | DOE / ERC Market Monitoring | 2024-2025 Portfolio | Audited Official | Corporate concentration, capacity ownership shares |
| `luzon_weather_monthly_normals_pagasa.csv`| `cleaned_datasets/` | PAGASA Climatology Division | 1991–2020 (30-Yr Normals) | Audited Official | Monthly temperature baselines, relative humidity, CDD |
| `luzon_current_brownout_reports.csv` | `cleaned_datasets/` | Distribution Utility Dispatch Desks| Real-Time Intake Feed | Audited Operational | Active feeder outage monitoring (empty by default) |
| `sample_luzon_brownout_reports.csv` | `cleaned_datasets/` | KISLAP Test Harness | Benchmark Scenarios | Quarantined Demo | Benchmark testing (`is_sample_record=True`, isolated) |
| `luzon_power_interruptions.csv` | `cleaned_datasets/` | Historical Outage Records | Empty Template (0 rows) | Pending Ingestion | Formal ML refusal: `INSUFFICIENT HISTORICAL DATA` |
| `luzon_weather_observations.csv` | `cleaned_datasets/` | PAGASA Synoptic Observations | Active Intake Feed | Pending Live API | Displays `DATA NOT AVAILABLE` until CSV ingested |
| `luzon_weather_forecasts.csv` | `cleaned_datasets/` | PAGASA Public Weather Forecasts | Active Intake Feed | Pending Live API | Displays `DATA NOT AVAILABLE` until CSV ingested |

---

## 3. Strict Distinction of Capacity Metrics

Step 17 strictly enforces the scientific definitions of capacity according to Philippine Grid Code and DOE standards:

```
[Installed Capacity: ~23,500 MW Nameplate Maximum]
         |
         v (Prudent derating under local ambient temperature & environmental conditions)
[Dependable Capacity: 20,340 MW DOE 2025 Benchmark / 16,929 MW Audited Plants]
         |
         v (Deduction of scheduled maintenance and forced mechanical outages: ~1,800 to ~4,000 MW)
[Available Capacity: 14,800 to 16,700 MW Projected Dependable Supply]
         |
         v (Subtracted by Synchronous Peak Demand: ~11,847 to 13,000 MW)
[Operating Reserve: 2,500 to 3,500 MW Regulating + Contingency + Dispatchable Headroom]
```

### Prohibited Operations:
1. **Installed Capacity Substitution:** Installed capacity is never used as available generation in shortage equations.
2. **Double-Counting Outages:** Outages already accounted for in `Available Capacity` are never subtracted a second time from `Operating Reserve`.
3. **Temporal Smearing:** Weekly outlook numbers are never mathematically sliced into fabricated hourly generation figures.
4. **Spatial Disaggregation:** Synchronous Luzon-wide peak demand is never divided arbitrarily across provinces.

---

## 4. Off-Grid and Interconnected Boundary Separation

- **Interconnected Grid:** Synchronous Luzon transmission grid (500 kV, 230 kV, 115 kV, 69 kV) connecting NCR, CAR, Region I, Region II, Region III, Region IV-A, and Region V.
- **Off-Grid Systems:** Island grids in MIMAROPA (Palawan, Mindoro, Marinduque, Romblon) and Batanes (Basco) powered by National Power Corporation Small Power Utilities Group (NPC-SPUG).
- **Separation Rule:** Off-grid dependable capacity (544.0 MW) is tracked and displayed separately and is strictly excluded from Luzon interconnected spinning reserve calculations.

---

## 5. Anti-Data-Fabrication Audit Checklist

- [x] Zero Synthetic Generation: When real-time generation logs are absent, system reports `ACTUAL DAILY GENERATION DATA NOT AVAILABLE`.
- [x] Zero Mock Weather: Climatological normals are labeled as 30-year baselines and never substituted for live weather.
- [x] Zero Fabricated Outages: Current brownout feed displays `0 Active Reports` with zero invented customer counts or outage pins.
- [x] Quarantined Benchmarks: Benchmark/sample files are isolated via `is_sample_record` and never enter operational totals.
- [x] Decoupled Outage Prediction: Predictive ML refuses training on empty datasets with `INSUFFICIENT HISTORICAL DATA`.
- [x] Decoupled Probabilistic Risk: Probabilistic shortage models declare `PROBABILITY MODEL NOT VALIDATED` unless sample size $\ge 30$.
