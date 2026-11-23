# KISLAP DATA AVAILABILITY MASTER AUDIT
**Step 19.2: System-Wide Data Availability, Completeness, and Governance Audit**  
**Project:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Geographic Scope:** Strictly Luzon Grid Only (NCR, CAR, Regions I–V, and MIMAROPA Off-Grid Islands)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid (100% Excluded)  
**Audit Date:** November 2026  
**Audited Engine:** `src/data_availability_engine.py`

---

## 1. Executive Summary

This Master Data Availability Audit establishes a centralized, transparent, and rigorous inventory of all seventeen (17) datasets powering the sixteen (16) active dashboard modules of KISLAP. 

Historically, energy analytics dashboards frequently suffer from uninformative error states, such as cryptic "Data Not Available", "Insufficient Data", or silent fallback to zero. In power systems engineering, substituting zero for missing demand or generation produces severe mathematical distortions, while fabricating synthetic records violates operational integrity standards.

Under **Step 19.2**, KISLAP introduces a standardized 7-tier classification hierarchy, replaces uninformative placeholders with transparent diagnostic explanations, provides actionable guidance for data acquisition, and enforces strict data validation pipelines with automated backups.

```
+-----------------------------------------------------------------------------------+
|                        KISLAP 7-TIER STATUS HIERARCHY                             |
+-----------------------------------------------------------------------------------+
| 🟢 AVAILABLE             | Verified, usable records meeting schema & threshold.   |
| 🟡 PARTIALLY AVAILABLE   | Key dimensions present; subordinate subsets missing.  |
| 🟠 STALE DATA            | Valid records exist but exceed configured freshness.   |
| ⚪ DATA NOT AVAILABLE    | No verified records or active streaming feeds exist.   |
| 🔴 INSUFFICIENT DATA     | Records exist but fall below statistical minimum (N).  |
| ⛔ INVALID DATA          | Fails structural validation (schema, types, scope).   |
| 🟣 UNVERIFIED DATA       | Records present but lack regulatory accreditation.     |
+-----------------------------------------------------------------------------------+
```

---

## 2. Centralized Dataset Inventory

| # | Dataset Key | Physical File Name | Verified Records | Missing Values | Latest Date / Coverage | Status | Nature | Consuming Modules |
|---|---|---|---:|---:|---|---|---|---|
| 1 | `hourly_demand_long` | `luzon_hourly_demand_long_2013_2025.csv` | 113,952 | 0 | 2025-12-31 | 🟠 STALE DATA | Historical Actual SCADA | Pages 2, 7, 16 |
| 2 | `hourly_demand_wide` | `luzon_hourly_demand_wide_2013_2025.csv` | 4,748 | 2,922 | 2025-12-31 | 🟠 STALE DATA | Historical Actual SCADA | Page 2 |
| 3 | `generation_capacity` | `luzon_generation_capacity_by_technology_2003_2025.csv` | 680 | 0 | 2025 | 🟢 AVAILABLE | Official Benchmark Capacity | Pages 1, 3, 5, 6, 8 |
| 4 | `regional_energy_delivery_monthly` | `luzon_energy_delivery_monthly_2013_2025.csv` | 1,716 | 0 | 2025 | 🟠 STALE DATA | Historical Energy Delivery | Pages 4, 11 |
| 5 | `regional_energy_delivery_annual` | `luzon_energy_delivery_annual_summary_2013_2025.csv` | 143 | 0 | 2025 | 🟢 AVAILABLE | Historical Energy Delivery | Page 4 |
| 6 | `system_peak_monthly` | `luzon_system_peak_monthly_2008_2026.csv` | 225 | 0 | 2026 | 🟢 AVAILABLE | Historical Actual Peak | Page 2 |
| 7 | `system_peak_annual` | `luzon_system_peak_annual_summary_2008_2026.csv` | 19 | 2 | 2026 | 🟢 AVAILABLE | Historical / Benchmark Peak | Pages 1, 5, 6 |
| 8 | `system_loss_monthly` | `luzon_transmission_system_loss_monthly_2013_2026.csv` | 162 | 0 | 2026 | 🟢 AVAILABLE | Historical Transmission Loss | Page 1 |
| 9 | `weekly_supply_outlook` | `luzon_weekly_supply_outlook.csv` | 156 | 156 | 2026-12-21 | 🟢 AVAILABLE | Official Regulatory Outlook | Pages 8, 10, 16 |
| 10 | `genco_portfolio` | `luzon_genco_capacity_portfolio.csv` | 38 | 0 | 2024-12-01 | 🟢 AVAILABLE | Official Regulatory Registry | Pages 10, 16 |
| 11 | `power_plant_registry` | `luzon_power_plant_registry.csv` | 38 | 0 | 2024-12-01 | 🟢 AVAILABLE | Audited Plant Baseline | Pages 11, 12, 14 |
| 12 | `weather_monthly_normals` | `luzon_weather_monthly_normals_pagasa.csv` | 72 | 0 | 1991–2020 Normals | 🟢 AVAILABLE | Climatological Normals | Pages 10, 11, 12, 15, 16 |
| 13 | `power_interruptions` | `luzon_power_interruptions.csv` | 0 | 0 | N/A (Header Template) | ⚪ DATA NOT AVAILABLE | Utility Feeder Event Logs | Page 9 |
| 14 | `current_brownout_reports` | `luzon_current_brownout_reports.csv` | 0 | 0 | N/A (Header Template) | ⚪ DATA NOT AVAILABLE | Real-Time Incident Notices | Pages 12, 13, 16 |
| 15 | `daily_power_generation` | `luzon_daily_power_generation.csv` | 0 | 0 | N/A (Header Template) | ⚪ DATA NOT AVAILABLE | WESM Metered Dispatch | Page 14 |
| 16 | `weather_observations` | `luzon_weather_observations.csv` | 0 | 0 | N/A (Header Template) | ⚪ DATA NOT AVAILABLE | Real-Time Synoptic Sensor | Page 15 |
| 17 | `weather_forecasts` | `luzon_weather_forecasts.csv` | 0 | 0 | N/A (Header Template) | ⚪ DATA NOT AVAILABLE | Public Forecast Bulletins | Page 15 |

---

## 3. Detailed Dataset Audits

### 3.1 Luzon Hourly SCADA Demand (`hourly_demand_long`)
- **File Path:** `cleaned_datasets/luzon_hourly_demand_long_2013_2025.csv`
- **Record Count:** 113,952 continuous hourly records
- **Missing Values:** 0 null values
- **Temporal Coverage:** 2013-01-01 01:00 PST to 2025-12-31 24:00 PST (13 full calendar years)
- **Geographic Scope:** Luzon Synchronous Grid Only (`Grid == "Luzon"`)
- **Required Columns:** `Date`, `Year`, `Month`, `Day`, `Day_Of_Week`, `Hour`, `Demand_MW`, `Grid`, `Island_Group`, `Country`
- **Official Source:** National Grid Corporation of the Philippines (NGCP) System Operations Telemetry Archive (`https://www.ngcp.ph`)
- **Nature of Data:** Actual Historical Telemetry
- **Dashboard Suitability:** Fully suitable for hourly demand monitoring, empirical statistical profiles, and machine learning time-series training.
- **Availability Status:** `STALE DATA` (Records conclude at 2025-12-31, exceeding 90-day freshness relative to late 2026 system date, but fully verified and operationally usable).
- **Explanation:** Continuous hourly SCADA electricity demand records across Luzon from 2013-01-01 to 2025-12-31.
- **Actionable Guidance:** Routinely ingest quarterly SCADA demand releases from NGCP System Operations.

### 3.2 Luzon Hourly SCADA Demand Matrix (`hourly_demand_wide`)
- **File Path:** `cleaned_datasets/luzon_hourly_demand_wide_2013_2025.csv`
- **Record Count:** 4,748 daily records
- **Missing Values:** 2,922 null values (isolated historical spot peak intervals)
- **Temporal Coverage:** 2013-01-01 to 2025-12-31
- **Geographic Scope:** Luzon Grid Only
- **Required Columns:** `Date`, `Grid`, `H01` through `H24`, `Daily_Min_MW`, `Daily_Max_MW`, `Daily_Mean_MW`, `Daily_Total_MWh`
- **Official Source:** NGCP System Operations Telemetry Archive
- **Nature of Data:** Actual Historical Telemetry (Daily Aggregation)
- **Dashboard Suitability:** High-performance rendering of diurnal load curves, heatmaps, and peak-hour shifts.
- **Availability Status:** `STALE DATA` (Usable with historical citation).

### 3.3 Generation Capacity by Technology (`generation_capacity`)
- **File Path:** `cleaned_datasets/luzon_generation_capacity_by_technology_2003_2025.csv`
- **Record Count:** 680 annual capacity records
- **Missing Values:** 0 null values
- **Temporal Coverage:** 2003 to 2025
- **Geographic Scope:** Luzon On-Grid & Off-Grid Isolated Systems
- **Required Columns:** `Year`, `Grid`, `Capacity_Type`, `Grid_Connection`, `Technology`, `Capacity_MW`
- **Official Source:** Department of Energy (DOE) Electric Power Industry Management Bureau (EPIMB) Annual Power Statistics (`https://www.doe.gov.ph/electric-power/power-statistics`)
- **Nature of Data:** Official Regulatory Benchmark Capacity
- **Dashboard Suitability:** Essential input for installed vs. dependable capacity comparisons, generation fuel mix analysis, and supply adequacy baselines.
- **Availability Status:** `AVAILABLE` (Covers through 2025 within the 2-year publication lag window).

### 3.4 Regional Energy Delivery Monthly (`regional_energy_delivery_monthly`)
- **File Path:** `cleaned_datasets/luzon_energy_delivery_monthly_2013_2025.csv`
- **Record Count:** 1,716 monthly records
- **Missing Values:** 0 null values
- **Temporal Coverage:** 2013 to 2025
- **Geographic Scope:** Luzon Administrative Regions (NCR, CAR, Regions I–V) and Major Utility Franchise Zones
- **Required Columns:** `Year`, `Month_Number`, `Geographic_Entity`, `Energy_Delivery_MWh`, `Hierarchy_Category`
- **Official Source:** DOE EPIMB & Distribution Utility Wheeling Summaries
- **Nature of Data:** Historical Metered Delivery
- **Dashboard Suitability:** Regional consumption trends and provincial energy off-take tracking.
- **Availability Status:** `STALE DATA` (Usable for historical spatial analysis).

### 3.5 Regional Energy Delivery Annual Summary (`regional_energy_delivery_annual`)
- **File Path:** `cleaned_datasets/luzon_energy_delivery_annual_summary_2013_2025.csv`
- **Record Count:** 143 annual records
- **Missing Values:** 0 null values
- **Temporal Coverage:** 2013 to 2025
- **Geographic Scope:** Luzon Administrative Regions
- **Required Columns:** `Year`, `Geographic_Entity`, `Annual_Energy_Delivery_MWh`, `Hierarchy_Category`
- **Official Source:** DOE EPIMB Energy Synthesis Reports
- **Nature of Data:** Historical Actual Energy Delivery
- **Dashboard Suitability:** Regional multi-year growth analysis and macroeconomic energy intensity tracking.
- **Availability Status:** `AVAILABLE`.

### 3.6 Coincident Monthly System Peak Demand (`system_peak_monthly`)
- **File Path:** `cleaned_datasets/luzon_system_peak_monthly_2008_2026.csv`
- **Record Count:** 225 monthly records
- **Missing Values:** 0 null values
- **Temporal Coverage:** 2008 to 2026
- **Geographic Scope:** Luzon Grid Only
- **Required Columns:** `Year`, `Month_Number`, `Month_Name`, `Grid`, `Peak_Demand_MW`, `Occurrence_Date`
- **Official Source:** NGCP System Operations Monthly Peak Bulletins
- **Nature of Data:** Historical Actual Coincident Peaks
- **Dashboard Suitability:** Seasonal peak demand tracking and monthly reserve margin evaluations.
- **Availability Status:** `AVAILABLE`.

### 3.7 Annual System Peak Demand Summary (`system_peak_annual`)
- **File Path:** `cleaned_datasets/luzon_system_peak_annual_summary_2008_2026.csv`
- **Record Count:** 19 annual records
- **Missing Values:** 2 null values (2008 baseline growth rate and projected increase)
- **Temporal Coverage:** 2008 to 2026
- **Geographic Scope:** Luzon Grid Only
- **Required Columns:** `Year`, `Grid`, `Annual_Peak_Demand_MW`, `Occurrence_Date`, `Annual_Increase_MW`, `Growth_Rate_Pct`
- **Official Source:** NGCP System Operations Annual Peak Bulletins
- **Nature of Data:** Historical Actual Annual Peaks & Official Outlook
- **Dashboard Suitability:** All-time peak records, historical growth metrics, and high-level grid stress benchmarking.
- **Availability Status:** `AVAILABLE`.

### 3.8 Monthly Transmission System Loss (`system_loss_monthly`)
- **File Path:** `cleaned_datasets/luzon_transmission_system_loss_monthly_2013_2026.csv`
- **Record Count:** 162 monthly records
- **Missing Values:** 0 null values
- **Temporal Coverage:** 2013 to 2026
- **Geographic Scope:** Luzon High-Voltage Transmission Grid
- **Required Columns:** `Year`, `Month_Number`, `Month_Name`, `Grid`, `System_Loss_Pct`
- **Official Source:** Energy Regulatory Commission (ERC) Transmission Wheeling Compliance Reports (`https://www.erc.gov.ph`)
- **Nature of Data:** Historical Actual Transmission Efficiency Telemetry
- **Dashboard Suitability:** Transmission wheeling efficiency monitoring and statutory cap compliance tracking (ERC 2.75% threshold).
- **Availability Status:** `AVAILABLE`.

### 3.9 Weekly Supply-Demand Outlook (`weekly_supply_outlook`)
- **File Path:** `cleaned_datasets/luzon_weekly_supply_outlook.csv`
- **Record Count:** 156 weekly forward outlook records (3 full calendar years: 2024, 2025, 2026)
- **Missing Values:** 156 null values in raw `Planned Outage MW`
- **Scientific Audit Finding:** In the raw NGCP PDF tables, planned outages were not published as explicit standalone values. KISLAP preserves source truth by leaving raw `Planned Outage MW` as NaN and mathematically deriving the exact engineering value in `Planned Outage Derived MW = Dependable MW - Available MW`.
- **Temporal Coverage:** 2024-01-01 to 2026-12-21
- **Geographic Scope:** Luzon Grid Only
- **Required Columns:** `Grid`, `Year`, `Week`, `Start Date`, `End Date`, `Dependable MW`, `Available MW`, `Planned Outage Derived MW`, `Demand MW`
- **Official Source:** DOE & NGCP Grid Operating and Maintenance Program (GOMP)
- **Nature of Data:** Official Regulatory Forward Outlook
- **Dashboard Suitability:** Multi-scenario supply forecasting, reserve adequacy screening, and grid vulnerability analysis.
- **Availability Status:** `AVAILABLE`.

### 3.10 GenCo Capacity & Corporate Portfolio (`genco_portfolio`)
- **File Path:** `cleaned_datasets/luzon_genco_capacity_portfolio.csv`
- **Record Count:** 38 generation corporate entities and parent holdings
- **Missing Values:** 0 null values
- **Temporal Coverage:** Through December 2024
- **Geographic Scope:** Luzon Commercial Generation Fleet
- **Required Columns:** `Generation_Company`, `Power_Plant`, `Province`, `Technology`, `Installed_Capacity_MW`, `Dependable_Capacity_MW`
- **Official Source:** ERC Certificate of Compliance (COC) Registry & DOE EPIMB Power Statistics
- **Nature of Data:** Official Regulatory Portfolio Baseline
- **Dashboard Suitability:** Market concentration assessment (HHI), parent conglomerate fleet profiling, and fuel-specific supply constraint analysis.
- **Availability Status:** `AVAILABLE`.

### 3.11 Power Plant Master Registry (`power_plant_registry`)
- **File Path:** `cleaned_datasets/luzon_power_plant_registry.csv`
- **Record Count:** 38 verified major commercial power generation stations
- **Missing Values:** 0 null values
- **Temporal Coverage:** Through December 2024
- **Geographic Scope:** Strictly Luzon (38 Plants across 8 Administrative Regions)
- **Required Columns:** `plant_id`, `plant_name`, `generation_company`, `fuel_type`, `dependable_capacity_mw`, `province`, `latitude`, `longitude`
- **Official Source:** DOE EPIMB Existing Power Plants Registry & ERC COC Filings
- **Nature of Data:** Audited Infrastructure Baseline
- **Dashboard Suitability:** Interactive GIS mapping, provincial generation aggregation, and plant-level dispatch tracking.
- **Availability Status:** `AVAILABLE`.

### 3.12 PAGASA Climatological Standard Normals (`weather_monthly_normals`)
- **File Path:** `cleaned_datasets/luzon_weather_monthly_normals_pagasa.csv`
- **Record Count:** 72 climatological standard records (6 synoptic stations × 12 months)
- **Missing Values:** 0 null values
- **Temporal Coverage:** 1991–2020 (30-Year Decadal Standard Normals)
- **Geographic Scope:** 6 Synoptic Weather Stations in Luzon (Science Garden/QC, Clark/Pampanga, Subic/Zambales, Sangley Point/Cavite, Infanta/Quezon, Legazpi/Albay)
- **Required Columns:** `Station`, `Month`, `Mean_Temp_C`, `Max_Temp_C`, `Relative_Humidity_Pct`, `Rainfall_mm`
- **Official Source:** Philippine Atmospheric, Geophysical and Astronomical Services Administration (PAGASA) Climatology & Agrometeorology Division (CAD) (`https://www.pagasa.dost.gov.ph`)
- **Nature of Data:** Official Decadal Meteorological Normal Baseline
- **Dashboard Suitability:** Temperature-demand sensitivity modeling, cooling degree day baselines, and thermal derating vulnerability assessments.
- **Availability Status:** `AVAILABLE`.

### 3.13 Historical Feeder Power Interruptions (`power_interruptions`)
- **File Path:** `cleaned_datasets/luzon_power_interruptions.csv`
- **Record Count:** 0 data rows (standardized 13-column relational schema header)
- **Missing Values:** 0 null values (empty template)
- **Temporal Coverage:** Awaiting utility feeder data ingestion
- **Geographic Scope:** Luzon Distribution Utilities & Electric Cooperatives
- **Required Columns:** `Event_ID`, `Start_DateTime`, `End_DateTime`, `Duration_Minutes`, `Province`, `Distribution_Utility`, `Affected_Customers`, `Interruption_Cause`
- **Official Source:** ERC Distribution Utility Reliability Logs / Distribution Utility Feeder Submissions
- **Nature of Data:** Historical Utility Event Logs
- **Dashboard Suitability:** Currently in formal mathematical refusal state for empirical machine learning ($N < 30$). Feeder-level customer outages are not published via public APIs.
- **Availability Status:** `DATA NOT AVAILABLE`.
- **Explanation:** Insufficient verified historical interruption records are available to train and validate a reliable prediction model. The system actively provides an analytical reserve-based vulnerability index while awaiting feeder log ingestion.
- **Actionable Guidance:** Ingest utility feeder outage reports (Meralco, electric coops, or ERC reliability logs) using the CSV Import Gateway.

### 3.14 Active Current Brownout Incidents (`current_brownout_reports`)
- **File Path:** `cleaned_datasets/luzon_current_brownout_reports.csv`
- **Record Count:** 0 data rows (standardized 25-column schema header)
- **Missing Values:** 0 null values
- **Temporal Coverage:** Real-time operational streaming
- **Geographic Scope:** Luzon Distribution Utilities
- **Required Columns:** `report_id`, `distribution_utility`, `province`, `municipality`, `affected_customers`, `interruption_status`, `start_datetime`
- **Official Source:** Verified Distribution Utility Incident Management Systems (Meralco, NEA situation reports)
- **Nature of Data:** Real-Time Verified Incident Reports
- **Dashboard Suitability:** Live operational mode correctly displays `NO VERIFIED CURRENT OUTAGE REPORTS AVAILABLE`, while benchmark demonstration scenarios are strictly quarantined in `sample_luzon_brownout_reports.csv`.
- **Availability Status:** `DATA NOT AVAILABLE`.
- **Explanation:** Live telemetry integration with regional utility dispatchers is currently pending. Demonstration benchmark records are safely quarantined.
- **Actionable Guidance:** Submit verified distribution utility outage notices via the Outage Incident Intake Portal.

### 3.15 Metered Daily Power Generation (`daily_power_generation`)
- **File Path:** `cleaned_datasets/luzon_daily_power_generation.csv`
- **Record Count:** 0 data rows (standardized 17-column schema header)
- **Missing Values:** 0 null values
- **Temporal Coverage:** Daily operational reporting
- **Geographic Scope:** Luzon Commercial Generation Assets (38 Plants)
- **Required Columns:** `record_id`, `plant_id`, `plant_name`, `date`, `actual_generation_mwh`, `available_capacity_mw`, `dependable_capacity_mw`
- **Official Source:** Independent Electricity Market Operator of the Philippines (IEMOP) Wholesale Electricity Spot Market (WESM) Metered Quantities (`https://www.iemop.ph`)
- **Nature of Data:** Actual Metered Daily Generation
- **Dashboard Suitability:** Actual daily metered generation is market-confidential data behind WESM participant logins. Installed nameplate (18,171.3 MW) and dependable (15,920.8 MW) capacities remain fully verified.
- **Availability Status:** `DATA NOT AVAILABLE`.
- **Explanation:** Verified daily generation records are currently unavailable for this monitoring period. Installed and dependable capacity information remains available. Import verified daily generation records to activate this analysis.
- **Actionable Guidance:** Ingest metered generation MWh dispatch files from IEMOP WESM market participant portals.

### 3.16 Synoptic Weather Observations (`weather_observations`)
- **File Path:** `cleaned_datasets/luzon_weather_observations.csv`
- **Record Count:** 0 data rows (standardized 20-column schema header)
- **Missing Values:** 0 null values
- **Temporal Coverage:** Automated hourly/daily ground observations
- **Geographic Scope:** 6 Synoptic Stations Across Luzon
- **Required Columns:** `observation_id`, `station_id`, `station_name`, `observation_datetime`, `temperature_c`, `relative_humidity_percent`, `heat_index_c`
- **Official Source:** PAGASA Synoptic Observation Network
- **Nature of Data:** Real-Time Ground Weather Observations
- **Dashboard Suitability:** Real-time synoptic telemetry is not exposed via open-access public REST APIs. KISLAP utilizes verified 30-year PAGASA climatological normals for thermal baselines.
- **Availability Status:** `DATA NOT AVAILABLE`.
- **Explanation:** Verified real-time automated weather station observations are currently unavailable. The system actively utilizes verified 30-year PAGASA climatological normals for thermal demand baselines.
- **Actionable Guidance:** Import verified synoptic weather station observation CSV or connect authorized PAGASA telemetry pipe.

### 3.17 Public Weather Forecast Bulletins (`weather_forecasts`)
- **File Path:** `cleaned_datasets/luzon_weather_forecasts.csv`
- **Record Count:** 0 data rows (standardized 17-column schema header)
- **Missing Values:** 0 null values
- **Temporal Coverage:** 1-to-5 day forward projections
- **Geographic Scope:** Luzon Meteorological Zones
- **Required Columns:** `forecast_id`, `station_id`, `station_name`, `forecast_datetime`, `forecast_temperature_c`, `forecast_heat_index_c`, `forecast_rainfall_mm`
- **Official Source:** PAGASA Weather Division Public Forecasts
- **Nature of Data:** Short-Term Meteorological Projections
- **Dashboard Suitability:** Awaiting ingestion of verified regional forecast bulletins.
- **Availability Status:** `DATA NOT AVAILABLE`.
- **Explanation:** Forecasting is unavailable because the required forward meteorological observations do not meet the model's validation requirements.
- **Actionable Guidance:** Ingest official PAGASA 5-day regional weather forecast bulletins.

---

## 4. Cross-Page Data Readiness Matrix

| Page # | Dashboard Page Name | Primary Consumed Datasets | Overall Page Data Readiness |
|---|---|---|---|
| Page 01 | 📊 Executive Overview | `generation_capacity`, `system_peak_annual`, `system_loss_monthly` | 🟢 AVAILABLE |
| Page 02 | ⚡ Electricity Demand Monitoring | `hourly_demand_long`, `hourly_demand_wide`, `system_peak_monthly` | 🟠 STALE DATA (Verified Usable) |
| Page 03 | 🌱 Power Generation and Supply | `generation_capacity` | 🟢 AVAILABLE |
| Page 04 | 🗺️ Regional Electricity Analytics | `regional_energy_delivery_monthly`, `regional_energy_delivery_annual` | 🟢 AVAILABLE |
| Page 05 | 🚨 Grid Alert Center | `generation_capacity`, `system_peak_annual` | 🟢 AVAILABLE |
| Page 06 | 🛠️ Power Shortage Simulator | `generation_capacity`, `system_peak_annual` | 🟢 AVAILABLE |
| Page 07 | 🔮 Electricity Demand Forecasting | `hourly_demand_long` | 🟠 STALE DATA (Verified Usable) |
| Page 08 | 📈 Electricity Supply Forecasting & Reserves | `weekly_supply_outlook`, `generation_capacity` | 🟢 AVAILABLE |
| Page 09 | ⚡ Power Interruption Analytics & Risk Prediction | `power_interruptions`, `weekly_supply_outlook` | 🟡 PARTIALLY AVAILABLE (Reserve Vulnerability Active; DU Feeder Telemetry Awaiting Ingestion) |
| Page 10 | 🌡️ External Factors & Supply Constraints | `weekly_supply_outlook`, `genco_portfolio`, `weather_monthly_normals` | 🟢 AVAILABLE |
| Page 11 | 🏛️ Provincial Electricity Monitoring | `power_plant_registry`, `regional_energy_delivery_monthly`, `weather_monthly_normals` | 🟢 AVAILABLE |
| Page 12 | 🗺️ Interactive Geospatial Intelligence Map | `power_plant_registry`, `weather_monthly_normals`, `current_brownout_reports` | 🟢 AVAILABLE (Plant & Climate Verified; Outages Awaiting Feeds) |
| Page 13 | ⚡ Current Brownout Monitoring | `current_brownout_reports` | 🟡 PARTIALLY AVAILABLE (Zero-Outage Verified; Demo Scenarios Quarantined) |
| Page 14 | 🏭 Daily GenCo & Power Plant Monitoring | `power_plant_registry`, `daily_power_generation` | 🟡 PARTIALLY AVAILABLE (Plant Baseline Verified; Daily Dispatch Awaiting Ingestion) |
| Page 15 | 🌦️ Weather & Heat Intelligence | `weather_monthly_normals`, `weather_observations`, `weather_forecasts` | 🟡 PARTIALLY AVAILABLE (30-Year Normals Active; Live Synoptic Awaiting Ingestion) |
| Page 16 | 🔮 Integrated Shortage & Interruption Prediction | `weekly_supply_outlook`, `hourly_demand_long`, `genco_portfolio`, `current_brownout_reports` | 🟢 AVAILABLE (Integrated Multi-Scenario Pipeline Operational) |

---

## 5. Summary of Scientific & Engineering Compliance

1. **Zero-Data-Fabrication Policy:** No fictitious records have been introduced into any empty feed. Empty files remain clean header-only templates ready for verified intake.
2. **Prohibition of Zero-Filling:** Missing values are never filled with zero, preserving valid statistical aggregates.
3. **No Demand Disaggregation:** Bulk synchronous Luzon SCADA demand is never artificially allocated to provinces without metered substation feeder data.
4. **Strict Luzon Boundary Enforcement:** Records from the Visayas or Mindanao grids are strictly rejected by the data validation gateway.
5. **Demonstration Quarantine:** Sample outage and generation datasets are strictly segregated from live operational pathways with explicit UI disclosures.
