# KISLAP DAILY GENERATION COMPANY & POWER PLANT MONITORING DOCUMENTATION

**System Name:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Module Delivered:** Page 14 — Daily Generation Company & Power Plant Monitoring (Project Step 15)  
**Navigation Title:** `🏭 Daily GenCo & Power Plant Monitoring`  
**Engine Implementation:** [`src/generation_monitoring.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/src/generation_monitoring.py)  
**Plant Registry Repository:** [`cleaned_datasets/luzon_power_plant_registry.csv`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/cleaned_datasets/luzon_power_plant_registry.csv) (38 verified plants)  
**Live Daily Generation Repository:** [`cleaned_datasets/luzon_daily_power_generation.csv`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/cleaned_datasets/luzon_daily_power_generation.csv) (0 active records — clean operational repository)  
**Benchmark Scenarios Repository:** [`cleaned_datasets/sample_luzon_daily_power_generation.csv`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/cleaned_datasets/sample_luzon_daily_power_generation.csv) (448 quarantined demonstration records)  
**Geographic Coverage:** **Strictly Luzon Only** (NCR, CAR, Region I to V, and MIMAROPA Off-Grid). *Visayas and Mindanao are 100% excluded.*  
**Compliance Standard:** ERC Philippine Grid Code, DOE EPIMB List of Existing Power Plants, NGCP Grid Operating and Maintenance Program (GOMP), and KISLAP Anti-Data Fabrication Mandate.

---

## 1. Module Overview & Operational Architecture

Page 14 introduces dedicated generation fleet and daily dispatch monitoring for Luzon. It transitions KISLAP from macroscopic grid supply adequacy forecasting (Page 3 and Page 8) into granular power plant asset and generating company (GenCo) performance tracking.

> [!IMPORTANT]
> **Page Numbering Alignment in KISLAP:**  
> The dashboard implements a standardized 14-page master navigation registry (`NAVIGATION_PAGES`). Project Step 15 delivers **Page 14 (`🏭 Daily GenCo & Power Plant Monitoring`)** because Step 11 was an algorithmic in-place enhancement to forecasting models on Pages 7 & 8 rather than a new standalone navigation page.

```mermaid
flowchart TD
    subgraph RegulatoryData["Authoritative Regulatory Baselines"]
        D1["DOE EPIMB 2024 List of Existing Power Plants (Luzon)"]
        D2["ERC IPPA Registry & Certificates of Compliance (COC)"]
        D3["NGCP Grid Operating and Maintenance Program (GOMP)"]
    end

    subgraph Registries["Normalized Datasets"]
        R1["cleaned_datasets/luzon_power_plant_registry.csv (38 Plants, 22 Fields)"]
        R2["cleaned_datasets/luzon_daily_power_generation.csv (Live Operational: 0 Records)"]
        R3["cleaned_datasets/sample_luzon_daily_power_generation.csv (Quarantined Benchmark: 448 Records)"]
    end

    subgraph Engine["Generation Monitoring Engine (src/generation_monitoring.py)"]
        E1["Strict Luzon Bounding Box & Coordinate Validator"]
        E2["Energy (MWh) vs Power (MW) Physics Verifier"]
        E3["On-Grid vs Off-Grid Capacity Sorter"]
        E4["Zero-Fabrication Live KPI Evaluator"]
        E5["Dark Cybernetic Geospatial Map Builder"]
        E6["CSV Intake & Staging Gateway with Deduplication"]
    end

    subgraph UISections["Page 14 User Interface"]
        S1["Section A: Generation Fleet Overview (8 Standardized KPIs)"]
        S2["Section B: Generation Company Portfolio Monitoring"]
        S3["Section C: Individual Power Plant Fleet Inspector"]
        S4["Section D: Daily Generation & Dispatch Analytics"]
        S5["Section E: Power Plant Fleet Geospatial Cartography"]
        S6["Section F: Data Availability & Quality Matrix"]
        S7["Section G: Verified Generation Log CSV Intake Portal"]
    end

    RegulatoryData --> Registries
    Registries --> Engine
    Engine --> UISections
```

---

## 2. Strict Scientific Distinction Between Energy & Capacity Metrics

To prevent analytical distortion or data fabrication, KISLAP strictly enforces the technical and mathematical boundaries between power capacity and electrical energy generation:

$$\text{Actual Energy Generated (MWh)} = \int_{0}^{24} P(t) \, dt$$

$$\text{Average Power Output (MW)} = \frac{\text{Actual Energy Generated (MWh)}}{24\text{ hours}}$$

$$\text{Capacity Factor (\%)} = \left( \frac{\text{Actual Energy Generated (MWh)}}{\text{Dependable Capacity (MW)} \times 24\text{ h}} \right) \times 100$$

$$\text{Available Capacity (MW)} = \text{Dependable Capacity (MW)} - \text{Planned Outages} - \text{Forced Outages} - \text{Deratings}$$

### Operational Definitions:
1. **Installed Capacity (MW):** The maximum rated design output specified by the manufacturer nameplate under standard laboratory/test conditions.
2. **Dependable Capacity (MW):** The maximum net continuous output that a generating unit can reliably deliver to the transmission grid under prevailing ambient temperature, cooling water conditions, and fuel characteristics, as verified by the ERC and DOE.
3. **Available Capacity (MW):** The dependable capacity minus scheduled maintenance outages, unscheduled forced trips, and active ambient deratings. Represents physical synchronization capability on a given day.
4. **Average Generation (MW):** The total electrical energy delivered over 24 hours divided by 24.
5. **Peak Generation (MW):** The highest instantaneous electrical power output recorded during a 24-hour dispatch cycle.
6. **Actual Generation (MWh):** The measured integral of electrical energy delivered at the substation boundary.
   - **MANDATORY RULE:** Installed or dependable capacity **must NEVER be substituted** for daily generation. If daily generation is not reported, the field must remain `Data Not Available`.

---

## 3. Separation of Demonstration Data & Zero-Fabrication Mandate

In the Philippines, commercial generation telemetry (5-minute and hourly dispatch from IEMOP/WESM Market Resource IDs, and NGCP Daily Generation Operations Reports) is restricted to market participants and grid dispatchers via secure, authenticated VPN/token portals. There is no open-access public REST API streaming daily generator MWh for all Luzon plants.

### KISLAP Integrity Protocol:
1. **Live Operational Dataset (`cleaned_datasets/luzon_daily_power_generation.csv`):**
   - Maintained with **0 records** until verified daily logs are imported.
   - When loaded in Live Mode:
     - Total Actual Generation displays `Data Not Available`.
     - Plants with Verified Generation displays `0 / 38`.
     - Displays informational status container: `⚠️ ACTUAL DAILY GENERATION DATA NOT AVAILABLE`.
     - Explains that public live dispatch feeds are not exposed, and falls back to **Verified Capacity Distribution Analytics**.
2. **Quarantined Benchmark Scenarios (`cleaned_datasets/sample_luzon_daily_power_generation.csv`):**
   - 448 benchmark rows across 32 key on-grid plants and 14 days (2026-11-01 to 2026-11-14).
   - Every record is permanently tagged: `record_id` starting with `SAMPLE-`, `is_sample_record = True`, `verification_status = "SAMPLE DATA — NOT REAL GENERATION RECORDS"`.
   - Accessible only when the user explicitly toggles `🔬 Demonstration / Benchmark View (Sample Scenarios)`.
   - Accompanied by a persistent prominent red warning banner.

---

## 4. Dashboard Sections & Core Features

### Section A: Generation Fleet Overview
Displays 8 standardized operational KPI cards:
1. **Total Registered Plants:** Count of verified generating stations (38 plants).
2. **Registered GenCos:** Number of commercial power producers (16 companies).
3. **Total Installed Capacity:** 14,702.8 MW (Nameplate rated capacity).
4. **Total Dependable Capacity:** 13,799.8 MW (On-Grid: 13,334.8 MW | Off-Grid: 465.0 MW).
5. **Total Available Capacity:** 13,799.8 MW (Baseline net dependable capacity).
6. **Total Actual Generation:** Metered MWh for selected date (or `Data Not Available`).
7. **Plants with Verified Generation:** Count and percentage of reporting plants.
8. **Plants Missing Generation:** Plants requiring capacity-only tracking.

### Section B: Generation Company Portfolio Monitoring
- Aggregates portfolio capacity by GenCo.
- Searchable and sortable summary table with installed, dependable, and available capacities.
- GenCo drill-down expander: Select any company (e.g., San Miguel Global Power, Aboitiz Power, First Gen Corporation) to inspect all its operating facilities, host municipalities, and unit status.

### Section C: Individual Power Plant Monitoring
- Searchable plant fleet table across all 38 facilities.
- Multi-dimensional filters: Administrative Region, Province, GenCo, Technology, and Grid Connection.
- Plant Technical Dossier Inspector: Select any plant to view its registered unit codes, operating company vs asset owner, exact GPS coordinates, location resolution, technology, fuel, and source documents.

### Section D: Daily Generation & Dispatch Analytics
- **When Actual Generation Data Exists (or in Demonstration Mode):**
  1. Daily generation time-series trend line chart (grouped by Technology or GenCo).
  2. Generation by company horizontal bar chart.
  3. Top 10 generating power stations bar chart.
  4. Generator Output vs Dependable Capacity comparison table (with calculated Capacity Factors).
- **When Daily Generation is Unavailable (Live Operational Default):**
  1. Displays clear disclaimer that daily time-series dispatch is unavailable.
  2. Renders verified **Capacity Distribution Analytics**:
     - Dependable Capacity by Fuel Technology bar chart.
     - Grid Topology Breakdown (Interconnected Luzon Grid vs Off-Grid SPUG) donut chart.

### Section E: Power Plant Fleet Geospatial Cartography
- Dark-navy cybernetic Scattergeo map centered on Luzon ($7.5^\circ\text{N} - 21.5^\circ\text{N}$, $116.5^\circ\text{E} - 125.0^\circ\text{E}$).
- Marker styling: High-contrast neon colors mapped to generation technologies.
- Marker scaling: Proportional to $\sqrt{\text{Dependable MW}}$.
- Hover dossiers: Full plant name, GenCo, operator, location, technology, installed MW, dependable MW, operational status, and source publication.
- Off-grid island mini-grids (Palawan, Mindoro, Marinduque, Romblon, Batanes) are mapped to verified island municipal centroids and explicitly labeled `Municipal Centroid (Multi-Site Portfolio)`.

### Section F: Generation Data Availability & Quality Matrix
- Audits all 16 generation companies against the 6 standardized availability classifications:
  - `Verified Actual Generation Data`
  - `Verified Capacity Data Only`
  - `Historical Data`
  - `Incomplete Data`
  - `Outdated Data`
  - `No Verified Data Available`
- Clearly discloses missing fields and source documents.

### Section G: Verified Generation Log CSV Intake Portal
Provides a structured intake pipeline for authorized grid monitors:
- Accepts `.csv` files matching `DAILY_GENERATION_COLUMNS`.
- Validates date formats (`YYYY-MM-DD`).
- Validates `plant_id` against the master 38-plant registry.
- Enforces energy-power physics ($P_{\text{avg}} = E_{\text{actual}} / 24$).
- Rejects generation exceeding theoretical physical limits ($> 105\%$ of dependable capacity $\times$ 24).
- Detects duplicate `(date, plant_id)` records with an optional overwrite toggle.
- Provides a one-click downloadable ingestion CSV template.

---

## 5. Standardized Database Schemas

### 1. Master Plant Registry Schema (`luzon_power_plant_registry.csv`)

| Column Name | Data Type | Description | Example |
|:---|:---:|:---|:---|
| `plant_id` | String | Unique permanent plant identifier | `PLANT-001` |
| `plant_name` | String | Full registered station name | `Sual Coal-Fired Thermal Power Station` |
| `generation_company` | String | Corporate asset owner / holding company | `San Miguel Global Power` |
| `plant_operator` | String | Operating company / IPPA entity | `San Miguel Global Power (Sual Power Inc.)` |
| `province` | String | Host province (strictly Luzon) | `Pangasinan` |
| `region` | String | Official administrative region | `Region I` |
| `municipality` | String | Host municipality or city | `Sual` |
| `latitude` | Float | WGS 84 latitude coordinate | `16.1242` |
| `longitude` | Float | WGS 84 longitude coordinate | `120.1011` |
| `location_resolution` | String | Spatial precision indicator | `Exact Facility Coordinates` |
| `technology` | String | Generation technology category | `Coal` |
| `fuel_type` | String | Detailed fuel category | `Imported Bituminous Coal` |
| `grid_connection` | String | Grid topology category | `Grid-Connected` |
| `installed_capacity_mw` | Float | Nameplate design rating | `1294.0` |
| `dependable_capacity_mw` | Float | Verified dependable continuous output | `1218.0` |
| `available_capacity_mw` | Float | Net baseline available capacity | `1218.0` |
| `operational_status` | String | Operational status descriptor | `Operational (Major Baseload)` |
| `source_name` | String | Authoritative regulatory source | `DOE EPIMB 2024 Existing Power Plants` |
| `source_url` | String | Authoritative URL | `https://www.doe.gov.ph` |
| `source_date` | String | Source publication date | `2024-12` |
| `last_verified` | String | Date of audit verification | `2026-11-11` |
| `verification_status` | String | Audit compliance status | `Officially verified` |

### 2. Daily Generation Schema (`luzon_daily_power_generation.csv`)

| Column Name | Data Type | Description | Example |
|:---|:---:|:---|:---|
| `record_id` | String | Unique generation log identifier | `GEN-20261111-PLANT-001` |
| `date` | ISO-8601 | Dispatch date (`YYYY-MM-DD`) | `2026-11-11` |
| `plant_id` | String | Foreign key to plant registry | `PLANT-001` |
| `plant_name` | String | Plant name | `Sual Coal-Fired Thermal Power Station` |
| `generation_company` | String | Operating GenCo | `San Miguel Global Power` |
| `province` | String | Host province | `Pangasinan` |
| `technology` | String | Technology | `Coal` |
| `actual_generation_mwh` | Float | Total electrical energy generated (MWh) | `24500.0` |
| `average_generation_mw` | Float | 24-hour average power (MW) | `1020.83` |
| `peak_generation_mw` | Float | Maximum instantaneous dispatch (MW) | `1150.0` |
| `available_capacity_mw` | Float | Available capacity for that date | `1218.0` |
| `dependable_capacity_mw`| Float | Benchmark dependable capacity | `1218.0` |
| `data_source` | String | Reporting authority or desk | `Official Utility Dispatch Notice` |
| `source_url` | String | Bulletin reference URL | `https://www.doe.gov.ph` |
| `retrieval_timestamp` | ISO-8601 | Timestamp of record retrieval/intake | `2026-11-11T09:00:00` |
| `verification_status` | String | Verification classification | `Officially verified` |
| `is_sample_record` | Boolean | True if demonstration/benchmark record | `False` |

---

## 6. Verification and Regression Testing Summary

- **Unit Test Suite:** [`tests/test_generation_monitoring.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/tests/test_generation_monitoring.py)
  - 16 comprehensive unit tests covering:
    - 22-column plant registry schema validation (38 plants).
    - 17-column daily generation schema validation.
    - Zero duplicate plant ID or plant name detection.
    - Luzon geographic boundary enforcement (rejection of non-Luzon points).
    - Coordinate validation against Luzon archipelago bounds.
    - Missing daily generation data handling (`None` / `Data Not Available`, zero-substitution refusal).
    - Energy ($MWh$) vs Power ($MW$) mathematical consistency ($P_{\text{avg}} = E / 24$).
    - Dependable $\le$ Installed capacity derating checks.
    - Off-grid island mini-grids vs on-grid synchronous capacity separation.
    - Sample data quarantine isolation from live operational queries.
    - Generation company summary aggregation correctness.
    - CSV intake validation, duplicate skip logic, and error reporting.
    - Data availability matrix classifications.
    - Generation trend and company bar chart figure generation.
    - Plotly dark cybernetic geospatial map builder.
    - Theoretical capacity exceedance physics rejection.
  - **Result:** **16 of 16 tests passed (100%)**.
- **Master Test Runner:** [`tests/run_tests.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/tests/run_tests.py)
  - Full backend test discovery across all 12 analytical test suites.
  - **Result:** **156 of 156 tests passed (Zero Failures, Zero Errors)** in 67.6s.
- **Dynamic Multi-Page Clean Verification:** [`scripts/verify_all_pages_clean.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/scripts/verify_all_pages_clean.py)
  - Executed end-to-end Python rendering and computation for all 14 active operational pages.
  - **Result:** **14 of 14 pages verified clean with 0 runtime exceptions**.
