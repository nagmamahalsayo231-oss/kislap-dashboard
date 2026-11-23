# KISLAP DATA RECOVERY AND SOURCE REGISTER
**Step 19.2: Authoritative Energy & Meteorological Institutions, Data Access Roadmaps, and Ingestion Specifications**  
**Project:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Geographic Scope:** Strictly Luzon Grid Only (NCR, CAR, Regions I–V, and MIMAROPA Off-Grid)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid  
**Publication Date:** November 2026

---

## 1. Overview of Data Governance Architecture

KISLAP is engineered to operate on official, auditable, and verified data from Philippine energy regulatory bodies, transmission system operators, market operators, and state meteorological authorities. 

Because the Philippine electricity supply industry operates with distinct confidentiality and institutional boundaries, open-access public REST APIs do not exist for all operational telemetry. This register documents:
1. **The Official Institutional Data Sources** and their publication mechanisms.
2. **Access Roadmaps & Recovery Pathways** for currently offline or manual feeds.
3. **Standardized Ingestion Specifications** for controlled CSV data intake.
4. **Safety, Provenance, and Rollback Procedures** enforcing non-fabrication and automated backups.

---

## 2. Master Institutional Data Source Register

```
+---------------------------------------------------------------------------------------------------------+
|                                PHILIPPINE ENERGY & WEATHER INSTITUTIONS                                 |
+---------------------------------------------------------------------------------------------------------+
|  NGCP      | National Grid Corporation of the Philippines | Transmission System Operator (SO/TO)       |
|  IEMOP     | Independent Electricity Market Operator      | WESM Spot Market Operator                   |
|  DOE       | Department of Energy (EPIMB / TFER)          | National Energy Policy & Power Statistics   |
|  ERC       | Energy Regulatory Commission                 | Industry Regulator & Compliance Audits      |
|  PAGASA    | DOST - PAGASA                                | State Meteorological Agency                 |
|  NEA       | National Electrification Administration      | Electric Cooperative Oversight              |
|  NPC-SPUG  | National Power Corporation - SPUG            | Off-Grid Island & Missionary Electrification|
|  DUs / ECs | Distribution Utilities & Electric Coops      | Retail Metering & Feeder Reliability        |
+---------------------------------------------------------------------------------------------------------+
```

### 2.1 National Grid Corporation of the Philippines (NGCP)
- **Role:** System Operator (SO) and Transmission Network Service Provider (TNSP).
- **Official Portal:** `https://www.ngcp.ph`
- **Target Datasets for KISLAP:**
  - *Luzon Hourly SCADA Demand:* Continuous hourly coincident grid loads ($MW$).
  - *Daily Grid Operations Report (DGOR):* Peak loads, time of peak, system losses, and operational occurrences.
  - *Grid Operating and Maintenance Program (GOMP):* 52-week to 156-week planned generation outages and available capacity envelopes.
  - *Grid Alert Notices:* Official Yellow Alert and Red Alert declaration notices with exact start/end timestamps and shortfall MW.
  - *Significant Incident Reports (SIR):* Tripping of 500kV / 230kV transmission corridors and substation disturbances.
- **Current Integration Mode:** Direct historical archive ingestion (`luzon_hourly_demand_long_2013_2025.csv`, `luzon_weekly_supply_outlook.csv`).
- **Access Protocols & Authentication:** Public daily website advisories and PDF bulletins; live EMS/SCADA streaming is restricted to internal NGCP dispatch centers.

### 2.2 Independent Electricity Market Operator of the Philippines (IEMOP)
- **Role:** Wholesale Electricity Spot Market (WESM) Operator.
- **Official Portal:** `https://www.iemop.ph` | Market Data Portal: `https://www.wesm.ph`
- **Target Datasets for KISLAP:**
  - *Metered Quantities (MQ):* Ex-post 5-minute and hourly metered generation (MWh) by power plant generator resource ID.
  - *Market Clearing Prices & Schedules (MPS):* Regional clearing prices and scheduled dispatch megawatts.
  - *Generator Outage Logs:* Commercial availability declarations and forced derating logs.
- **Current Integration Mode:** Plant baseline registered (`luzon_power_plant_registry.csv`). Real-time metered daily generation is template-ready (`luzon_daily_power_generation.csv`).
- **Access Protocols & Barriers:** Metered commercial quantities require authorized WESM Market Participant (MP) credentials via the Market Participant Management System (MPMS). Aggregated historical market summaries are published quarterly.

### 2.3 Department of Energy (DOE) — Electric Power Industry Management Bureau (EPIMB)
- **Role:** Policy formulation, national energy planning, and power sector statistics compilation.
- **Official Portal:** `https://www.doe.gov.ph`
- **Target Datasets for KISLAP:**
  - *DOE Annual Power Statistics Bulletins:* Installed nameplate vs. accredited dependable capacity by fuel technology across on-grid and off-grid missionary systems.
  - *Registered Existing Power Plants Master List:* Comprehensive plant inventory including unit ratings, COD dates, grid connection buses, and operator companies.
  - *Task Force on Energy Resiliency (TFER) Bulletins:* Emergency post-typhoon damage and restoration situation reports.
- **Current Integration Mode:** Fully integrated and verified (`luzon_generation_capacity_by_technology_2003_2025.csv`, `luzon_power_plant_registry.csv`).
- **Access Protocols:** Public annual bulletins, Power Development Plan (PDP) annexes, and official department circulars.

### 2.4 DOST — PAGASA (Climatology and Agrometeorology Division)
- **Role:** National meteorological, climatological, and hydrological service.
- **Official Portal:** `https://www.pagasa.dost.gov.ph`
- **Target Datasets for KISLAP:**
  - *1991–2020 Climatological Standard Normals:* 30-year decadal baselines for dry-bulb temperature, max/min temperature, relative humidity, and rainfall.
  - *Synoptic Station Hourly Observations:* Ground surface observations from accredited stations (Science Garden, Clark, Subic, Sangley, Infanta, Legazpi).
  - *5-Day Regional Weather Outlooks & Severe Weather Bulletins:* Tropical cyclone track charts, heavy rainfall warnings, and public heat index forecasts.
- **Current Integration Mode:** 30-year decadal normals verified and active (`luzon_weather_monthly_normals_pagasa.csv`). Real-time observation template prepared (`luzon_weather_observations.csv`, `luzon_weather_forecasts.csv`).
- **Access Protocols:** CAD publishes official decadal tables. Real-time synoptic telemetry is disseminated through public website bulletins without an authenticated open REST API.

### 2.5 Energy Regulatory Commission (ERC)
- **Role:** Economic regulation, utility rate-setting, and service reliability compliance enforcement.
- **Official Portal:** `https://www.erc.gov.ph`
- **Target Datasets for KISLAP:**
  - *Certificate of Compliance (COC) Registry:* Authoritative operational ratings, licensed dependable capacities, and parent conglomerate ownership.
  - *Distribution Utility Reliability Filings:* Annual and monthly SAIFI, SAIDI, and CAIDI submissions mandated under ERC Resolution No. 12 (Series of 2020).
  - *Transmission System Loss Wheeling Compliance:* Monthly high-voltage transmission wheeling loss filings compared against the 2.75% statutory ceiling.
- **Current Integration Mode:** Transmission loss filings fully ingested (`luzon_transmission_system_loss_monthly_2013_2026.csv`); GenCo corporate market shares verified (`luzon_genco_capacity_portfolio.csv`).

### 2.6 National Electrification Administration (NEA)
- **Role:** Technical and financial oversight over rural Electric Cooperatives (ECs).
- **Official Portal:** `https://www.nea.gov.ph`
- **Target Datasets for KISLAP:**
  - *Electric Cooperative Monthly Interruption Reports (MIR):* Feeder-level customer outages, outage durations, and categorized causes (tree contact, weather, animal, equipment failure).
  - *Disaster Incident Monitoring Reports:* Post-disaster energized status of EC franchises in Northern, Central, and Southern Luzon.
- **Recovery Pathway:** Periodic intake of NEA MIR spreadsheets to populate `luzon_power_interruptions.csv`.

### 2.7 Distribution Utilities (DUs) & Electric Cooperatives (ECs)
- **Primary Entities:** Meralco (NCR and surrounding Region IV-A/III), BATELEC I & II (Batangas), PELCO I–III (Pampanga), BENECO (Benguet), CAGELCO I & II (Cagayan), INEC (Ilocos Norte).
- **Target Datasets for KISLAP:**
  - *Real-Time Outage Incident Feeds:* Active brownout notices, circuit trip locations, and Estimated Time of Restoration (ETR).
  - *Substation Feeder Demand Logs:* Hourly delivery to retail franchised areas.
- **Recovery Pathway:** Integration via KISLAP Controlled Incident Intake Form and structured CSV intake.

---

## 3. CSV Ingestion Gateways & Intake Specifications

To ensure scientific integrity, every external dataset submitted to KISLAP must pass through the `validate_csv_intake` engine before physical ingestion.

```mermaid
flowchart TD
    A["Raw External CSV Upload"] --> B["CSV Parser & Format Check"]
    B -->|Parse Failure| Err1["❌ Rejection: Malformed Delimiter / Encoding"]
    B -->|Parse Success| C["Schema Verification"]
    C -->|Missing Required Columns| Err2["❌ Rejection: Schema Mismatch"]
    C -->|Columns Verified| D["Strict Luzon Boundary Check"]
    D -->|Non-Luzon Rows Detected| Err3["❌ Rejection: Strict Luzon Scope Violation"]
    D -->|Luzon Only| E["Duplicate Record Detection"]
    E -->|Duplicates Found| W1["⚠️ Warning: Deduplicate Rows"]
    E -->|Clean Rows| F["Atomic Backup Creation (.bak)"]
    F --> G["Safe Atomic File Write"]
    G --> H["🟢 Production Dataset Updated"]
```

### 3.1 Specification 1: Power Interruption Logs (`power_interruptions`)
- **Target File:** `cleaned_datasets/luzon_power_interruptions.csv`
- **Minimum Training Threshold ($N$):** $\ge 30$ verified records for exploratory modeling; $\ge 100$ records for supervised machine learning.
- **Schema Specification:**

| Column Name | Data Type | Required | Allowed Values / Format | Description |
|---|---|---|---|---|
| `Event_ID` | String | Yes | Unique ID (e.g. `INT-2026-001`) | Unique interruption identifier |
| `Start_DateTime` | String | Yes | ISO 8601 (`YYYY-MM-DDTHH:MM:SS`) | Exact outage inception timestamp |
| `End_DateTime` | String | Yes | ISO 8601 or Empty | Outage restoration timestamp |
| `Duration_Minutes` | Float | Yes | $\ge 0.0$ | Total outage duration in minutes |
| `Province` | String | Yes | Valid Luzon Province / NCR | Geographic location (strictly Luzon) |
| `Municipality` | String | No | Valid Municipality | City or municipality name |
| `Region` | String | No | Valid Luzon Region | NCR, CAR, Region I–V, MIMAROPA |
| `Distribution_Utility`| String | Yes | Regulated Utility / EC | Name of franchised distributor |
| `Affected_Customers` | Integer | Yes | $\ge 0$ | Number of meters interrupted |
| `Interruption_Cause` | String | Yes | Standard Cause Category | Weather, Equipment, Transmission, Scheduled |
| `Grid_or_Distribution_Level` | String | No | `Transmission` or `Distribution` | Interruption voltage tier |
| `Source` | String | Yes | Utility Dispatch / ERC Report | Documented provenance reference |
| `Verification_Status` | String | Yes | `Verified` or `Pending` | Audit accreditation status |

### 3.2 Specification 2: Current Brownout Incident Notices (`current_brownout_reports`)
- **Target File:** `cleaned_datasets/luzon_current_brownout_reports.csv`
- **Schema Specification:**

| Column Name | Data Type | Required | Allowed Values / Format | Description |
|---|---|---|---|---|
| `report_id` | String | Yes | Unique ID (e.g. `LBO-2026-001`) | Primary incident key |
| `distribution_utility`| String | Yes | Regulated Utility / EC | Reporting utility |
| `province` | String | Yes | Valid Luzon Province / NCR | Host province (strictly Luzon) |
| `municipality` | String | Yes | City / Municipality | Municipality name |
| `affected_customers` | Integer / Blank | No | Integer $\ge 0$ or Blank | Number of impacted customers |
| `interruption_status` | String | Yes | `ACTIVE`, `INVESTIGATING`, `RESOLVED`, `RESTORED` | Current operational state |
| `start_datetime` | String | Yes | ISO 8601 (`YYYY-MM-DDTHH:MM:SS`) | Timestamp of trip |
| `restoration_estimate`| String | No | Timestamp or `Under Assessment`| ETR published by utility |
| `latitude` | Float | Yes | $12.0^\circ\text{N} \le \text{Lat} \le 19.5^\circ\text{N}$ | Coordinates in Luzon |
| `longitude` | Float | Yes | $119.5^\circ\text{E} \le \text{Lon} \le 124.5^\circ\text{E}$| Coordinates in Luzon |

### 3.3 Specification 3: Daily Power Plant Generation (`daily_power_generation`)
- **Target File:** `cleaned_datasets/luzon_daily_power_generation.csv`
- **Schema Specification:**

| Column Name | Data Type | Required | Allowed Values / Format | Description |
|---|---|---|---|---|
| `record_id` | String | Yes | `GEN-{plant_id}-{YYYYMMDD}` | Unique daily plant record ID |
| `date` | String | Yes | `YYYY-MM-DD` | Calendar dispatch date |
| `plant_id` | String | Yes | Valid Plant ID in Registry | Matches `power_plant_registry` |
| `plant_name` | String | Yes | Registered Station Name | Official plant name |
| `generation_company` | String | Yes | Registered GenCo | Operating power producer |
| `actual_generation_mwh`| Float | Yes | $0.0 \le \text{MWh} \le \text{Cap} \times 24$ | Physical 24h energy output |
| `available_capacity_mw`| Float | Yes | $\le \text{Installed Capacity}$ | Declared available capacity |
| `dependable_capacity_mw`| Float | Yes | $\le \text{Installed Capacity}$ | Accredited dependable capacity |
| `is_sample_record` | Boolean | Yes | `False` for real records | Anti-fabrication quarantine flag |

### 3.4 Specification 4: Weather Observations (`weather_observations`)
- **Target File:** `cleaned_datasets/luzon_weather_observations.csv`
- **Schema Specification:**

| Column Name | Data Type | Required | Allowed Values / Format | Description |
|---|---|---|---|---|
| `observation_id` | String | Yes | Unique ID (e.g. `OBS-98429-2026111512`) | Unique observation key |
| `station_id` | String | Yes | Official WMO / PAGASA ID | Science Garden: `98429`, etc. |
| `station_name` | String | Yes | Verified Station Name | One of 6 synoptic stations |
| `observation_datetime`| String | Yes | ISO 8601 (`YYYY-MM-DDTHH:MM:SS`) | Timestamp of reading |
| `temperature_c` | Float | Yes | $15.0^\circ\text{C} \le T \le 45.0^\circ\text{C}$ | Ambient dry-bulb temperature |
| `relative_humidity_percent` | Float | Yes | $20.0\% \le \text{RH} \le 100.0\%$ | Relative humidity percentage |
| `heat_index_c` | Float | Yes | Calculated via Rothfusz equation | Apparent heat exposure |
| `rainfall_mm` | Float | Yes | $\ge 0.0$ | Cumulative rainfall (mm) |

---

## 4. Automated Backup & Rollback Protocols

In accordance with project safety standards, no physical dataset in `cleaned_datasets/` may be replaced or overwritten without an automated atomic backup.

1. **Pre-Save Backup Trigger:** `safe_save_csv_intake()` inspects the target file. If it already exists, a timestamped snapshot is archived to:
   ```
   cleaned_datasets/backups/{filename}_{YYYYMMDD_HHMMSS}.bak
   ```
2. **Atomic Write Pipeline:** New records are written to a temporary staging file (`{filepath}.tmp`). Only upon successful write and integrity verification is the file atomically moved to `{filepath}`.
3. **Rollback Execution:** In the event of an unexpected schema mismatch or data corruption, an administrator can immediately restore any previous state:
   ```powershell
   Copy-Item "cleaned_datasets/backups/luzon_power_interruptions_20261115_093000.bak" "cleaned_datasets/luzon_power_interruptions.csv"
   ```
4. **Demonstration Isolation:** Sample scenario files (`sample_luzon_*.csv`) must remain strictly isolated in their dedicated benchmark files and must NEVER be copied or merged into production CSV feeds.
