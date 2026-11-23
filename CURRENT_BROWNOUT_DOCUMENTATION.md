# KISLAP CURRENT BROWNOUT MONITORING DOCUMENTATION

**System Name:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Module Delivered:** Page 13 — Current Brownout Monitoring (Delivered in Project Step 14)  
**Navigation Title:** `⚡ Current Brownout Monitoring`  
**Engine Implementation:** [`src/current_brownout_engine.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/src/current_brownout_engine.py)  
**Live Operational Repository:** [`cleaned_datasets/luzon_current_brownout_reports.csv`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/cleaned_datasets/luzon_current_brownout_reports.csv) (0 active records — strictly verified real data)  
**Benchmark Scenarios Repository:** [`cleaned_datasets/sample_luzon_brownout_reports.csv`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/cleaned_datasets/sample_luzon_brownout_reports.csv) (10 quarantined demonstration records)  
**Geographic Coverage:** **Strictly Luzon Only** (NCR, CAR, Regions I–V, MIMAROPA Off-Grid). *Visayas and Mindanao are 100% excluded.*  
**Compliance Standard:** Philippine Distribution Code (PDC), ERC Reliability Standards, and KISLAP Anti-Data Fabrication Mandate.

---

## 1. Architectural Architecture & Module Overview

Page 13 introduces real-time and operational monitoring of verified electricity interruptions across Luzon. It establishes a rigorous boundary between bulk transmission supply adequacy (system reserves) and retail customer service interruptions (distribution feeder outages).

> [!IMPORTANT]
> **Page Numbering Alignment:**  
> The KISLAP dashboard implements a master 13-page navigation structure (`NAVIGATION_PAGES`). Project Step 14 delivers Page 13 (`⚡ Current Brownout Monitoring`) because Step 11 was an algorithmic in-place enhancement to forecasting models on Pages 7 & 8 rather than a new standalone navigation page.

```mermaid
flowchart TD
    subgraph DataIngestion["Authoritative Outage Intake"]
        I1["Official Utility Feeder Bulletins (Meralco, ECs)"]
        I2["Government Resiliency Notices (NEA, DOE, NGCP)"]
        I3["Manual Intake Portal / CSV Upload"]
        I4["Quarantined Benchmark Scenarios (sample_luzon_brownout_reports.csv)"]
    end

    subgraph Engine["Current Brownout Engine (src/current_brownout_engine.py)"]
        E1["Geographic Bounding Box Validator (Strictly Luzon)"]
        E2["Sample Quarantine & Operational Isolation Logic"]
        E3["5-Tier Visual Status Classifier"]
        E4["Zero-Data-Fabrication KPI Evaluator"]
        E5["Plotly Dark-Navy Geographic Map Builder"]
    end

    subgraph OperationalModes["Dashboard Operational Modes"]
        M1["🟢 Live Operational Mode (Verified Real Data Only)"]
        M2["🔬 Demonstration / Benchmark View (Sample Scenarios)"]
    end

    subgraph UISections["Page 13 User Interface"]
        S1["Section A: Current Outage Situation Overview (6 KPI Metrics)"]
        S2["Section B: Current Brownout Geographic Map (5 Visual Categories)"]
        S3["Section C: Active Interruption Table & Incident Detail Inspector"]
        S4["Section D: Interruption Cause Classification Analytics"]
        S5["Section E: Manual Incident Intake & Staging Portal"]
    end

    DataIngestion --> Engine
    Engine --> OperationalModes
    OperationalModes --> UISections
```

---

## 2. Quarantining Demonstration Data & Zero-Fabrication Enforcement

To eliminate any risk of synthetic or benchmark data being mistaken for real-world grid incidents, KISLAP strictly segregates demonstration records from the live operational database:

1. **Quarantined Storage:** Benchmark records reside exclusively in [`cleaned_datasets/sample_luzon_brownout_reports.csv`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/cleaned_datasets/sample_luzon_brownout_reports.csv). Every sample record is permanently stamped with:
   - `report_id` starting with `SAMPLE-`
   - `is_sample_record = True`
   - `verification_status = "SAMPLE DATA — NOT REAL OUTAGE REPORTS"`
   - `location_resolution = "Municipal Centroid (Approximate)"`
2. **Operational Database Cleanliness:** [`cleaned_datasets/luzon_current_brownout_reports.csv`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/cleaned_datasets/luzon_current_brownout_reports.csv) contains only verified operational records (currently 0 records, faithfully reflecting the absence of public authenticated live distribution utility OMS streaming APIs in the Philippines).
3. **Engine-Level Filtering:** The primary loader `load_current_brownout_reports(include_samples=False)` strictly filters out any record with `is_sample_record == True` or IDs prefixed with `SAMPLE-`.
4. **Live Zero-Report State:** When zero verified operational records exist:
   - Headline banner renders: `🟢 NO VERIFIED CURRENT OUTAGE REPORTS AVAILABLE`
   - Subtext: `No verified active or recently reported power interruptions are currently filed in the KISLAP database for Luzon. This reflects current available reports and does not guarantee uninterrupted service across all unmonitored local feeders.`
   - Active Interruption count: `0`
   - Affected Provinces: `0`
   - Affected Municipalities: `0`
   - Affected Customers: `Data Not Available`
5. **Demonstration Mode Transparency:** When the user switches the toggle to `🔬 Demonstration / Benchmark View (Sample Scenarios)`, a persistent prominent red warning banner is displayed:
   `⚠️ SAMPLE DATA — NOT REAL OUTAGE REPORTS: You are viewing simulated benchmark scenarios for system demonstration. These records do not represent actual ongoing power interruptions.`
   All hover cards and table rows explicitly state `[DEMONSTRATION SAMPLE]`.

---

## 3. The 5-Tier Visual Status Classification System

Every interruption record is classified into one of five strictly defined status categories:

| Status Tier | Color Code | Map Symbol | Operational Definition | Public Health / Grid Implication |
|:---|:---:|:---:|:---|:---|
| **VERIFIED ACTIVE INTERRUPTION** | `#EF4444` (Vibrant Coral Red) | Circle (Size 15) | Authoritatively confirmed ongoing retail power interruption reported by utility dispatch, cooperative bulletin, or DOE advisory. | Critical service disruption; customers actively without electricity; repair teams on-site. |
| **UNDER INVESTIGATION** | `#F59E0B` (Amber Gold) | Diamond (Size 13) | Interruption reported and logged; technical line patrol, substation tap changer testing, or diagnostic inspection currently in progress. | Unconfirmed cause; preliminary restoration estimate under technical formulation. |
| **RESOLVED INTERRUPTION** | `#10B981` (Emerald Green) | Square (Size 11) | Feeder circuit re-energized, protection relays reset, and full customer service restored within the current reporting cycle. | Service restored safely; historical record preserved for reliability index analysis. |
| **UNVERIFIED REPORT** | `#A855F7` (Purple Violet) | Cross (Size 12) | Citizen, community, or local government submission pending cross-referencing against official utility dispatch records. | Pending validation; prevents false alarms while ensuring crowd-sourced intelligence is not discarded. |
| **NO CURRENT VERIFIED REPORT** | `#64748B` (Muted Slate Grey) | Open Circle (Size 8) | Jurisdictions where no verified outage report has been filed with official channels in the current reporting period. | **Disclaimer:** Must NOT be construed as proof that zero outages exist in unmonitored feeders. |

---

## 4. Section Details & Core Dashboard Features

### Section A: Current Outage Situation Overview
Displays 6 standardized operational KPI cards:
1. **Total Verified Active Interruption Reports:** Count of confirmed ongoing outages.
2. **Affected Provinces:** Number of distinct Luzon provinces with active or investigating incidents.
3. **Affected Cities & Municipalities:** Number of distinct cities/municipalities experiencing power cuts.
4. **Affected Customers (Meters):** Total customer meters impacted across reports that specify customer counts. If customer counts are unstated, explicitly renders `Data Not Available (Under Assessment)` with footnote disclosures.
5. **Resolved Interruptions:** Number of incidents restored within the active cycle.
6. **Latest Verified Report Timestamp:** Date and time of the most recent authoritative utility notice in Philippine Standard Time (PST).

### Section B: Current Brownout Geographic Map
- **Projection & Framing:** Natural Earth projection centered on Luzon ($8.0^\circ\text{N} - 19.8^\circ\text{N}$, $118.0^\circ\text{E} - 124.6^\circ\text{E}$) with cybernetic dark-navy styling (`#080E21`, `#0C142A`).
- **Interactive Multi-Category Display:** Renders distinct traces for all active categories with interactive legend filtering.
- **Location Resolution Disclosure:** Hovercards explicitly disclose `Location Resolution: Municipal Centroid (Approximate)` or `Substation Coordinate (Precise)`.
- **Rich Hover Dossiers:** Each marker displays:
  - Province, City/Municipality, Barangay
  - Distribution Utility / Electric Cooperative
  - Interruption Type (Scheduled vs. Unscheduled)
  - Interruption Cause
  - Affected Customers (or explicit `Data Not Available`)
  - Affected Area / Specific Feeders
  - Start Time & Estimated Restoration Time (ETR)
  - Report Source & Official URL
  - Verification Status & Engineering Notes

### Section C: Active Interruption Table & Incident Inspector
- **Searchable and Filterable Table:** Comprehensive view supporting multi-column sorting.
- **Dynamic Multi-Level Filters:** Filter by Administrative Region, Province, Distribution Utility, Status Category, Interruption Type, and Date.
- **Incident Detail Inspector:** Drill-down expander rendering full audit documentation, original source URLs, verification notes, location resolution, and chronological lifecycle timeline for any selected report ID.

### Section D: Interruption Cause Classification
Implements the standardized cause classification taxonomy:
- `Scheduled Maintenance`
- `Distribution-Related Interruption`
- `Transmission-Related Interruption`
- `Generation-Related Interruption`
- `Weather-Related Interruption`
- `Third-Party Accident`
- `Cause Not Yet Confirmed`
*Strict Rule:* Causes are never inferred from weather or location alone. When unstated in utility notices, `Cause Not Yet Confirmed` is mandatory.

### Section E: Manual Incident Intake & Staging Portal
Provides a structured intake form allowing grid monitors and authorized dispatchers to submit or update outage reports:
- Validates latitude and longitude strictly within Luzon bounds using `validate_luzon_coordinates`.
- Automatically assigns initial status as `UNVERIFIED REPORT` for crowd submissions.
- Allows administrative promotion to `VERIFIED ACTIVE INTERRUPTION` upon cross-referencing with official utility bulletins.
- Updates existing records in-place without generating phantom duplicate incidents.
- Saves directly to [`cleaned_datasets/luzon_current_brownout_reports.csv`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/cleaned_datasets/luzon_current_brownout_reports.csv).

---

## 5. Standardized 25-Column Database Schema

The database schema has been standardized across both operational and benchmark repositories to 25 fields:

| Column Name | Data Type | Description | Example |
|:---|:---:|:---|:---|
| `report_id` | String | Unique identifier for the outage notice | `LBO-2026-001` (or `SAMPLE-001`) |
| `source_id` | String | Identifier of reporting authority | `SRC-MER-01` |
| `source_name` | String | Official organization or desk name | `Meralco Network Operations` |
| `source_url` | String | Official bulletin URL or reference | `https://www.meralco.com.ph/advisory` |
| `report_timestamp` | ISO-8601 | Datetime notice was published | `2026-11-10T06:30:00` |
| `last_updated` | ISO-8601 | Datetime record was last modified | `2026-11-10T08:00:00` |
| `start_datetime` | ISO-8601 | Datetime outage commenced | `2026-11-10T07:00:00` |
| `end_datetime` | ISO-8601 | Datetime service was restored (empty if ongoing) | `2026-11-10T14:30:00` |
| `region` | String | Official Philippine administrative region | `Region III` |
| `province` | String | Official Luzon province (or NCR) | `Bulacan` |
| `municipality` | String | City or municipality | `Malolos City` |
| `barangay` | String | Specific barangay or feeder zone | `San Gabriel & Guinhawa` |
| `latitude` | Float | WGS 84 latitude coordinate | `14.8527` |
| `longitude` | Float | WGS 84 longitude coordinate | `120.8161` |
| `location_resolution` | String | Spatial precision indicator | `Municipal Centroid (Approximate)` |
| `distribution_utility` | String | Operating distribution utility or electric cooperative | `Meralco` |
| `interruption_type` | String | Scheduled Maintenance / Unscheduled Interruption | `Scheduled Maintenance` |
| `interruption_cause` | String | Verified technical cause category | `Scheduled Maintenance` |
| `affected_customers` | Float/String | Number of customer meters affected (empty if unstated) | `3420` |
| `affected_area` | String | Feeders, substations, or streets affected | `Feeder Malolos 44YX` |
| `restoration_estimate` | String | Estimated time of restoration (ETR) | `2026-11-10T15:00:00` |
| `interruption_status` | String | One of the 5 visual status tiers | `VERIFIED ACTIVE INTERRUPTION` |
| `verification_status` | String | Status label (Officially Verified, etc.) | `Officially Verified` |
| `verification_notes` | String | Technical notes and audit documentation | `Feeder reconductoring verified.` |
| `is_sample_record` | Boolean | True if synthetic/demonstration record | `False` |

---

## 6. Verification & Testing Summary

- **Unit Test Suite:** [`tests/test_current_brownout.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/tests/test_current_brownout.py)
  - 13 comprehensive unit tests covering:
    - 25-column standardized schema verification
    - Geographic bounding enforcement strictly within Luzon
    - Missing customer handling (`np.nan` preserved without zero-substitution)
    - 5-tier status classification logic
    - Cause taxonomy standardization
    - Deduplication and in-place update integrity
    - Plotly dark-navy geographic map generation
    - Sample quarantine isolation and filtering
    - Sample benchmark loading validation
    - Empty operational repository zero-report KPI handling
    - Demonstration mode sample warning validation
    - Location resolution validation
    - Authoritative data source registry completeness
  - **Result:** **13 of 13 tests passed (100%)**.
- **Master Test Runner:** [`tests/run_tests.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/tests/run_tests.py)
  - Full backend test discovery across all 11 analytical test suites.
  - **Result:** **140 of 140 tests passed (Zero Failures, Zero Errors)**.
- **Dynamic Multi-Page Clean Verification:** [`scripts/verify_all_pages_clean.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/scripts/verify_all_pages_clean.py)
  - Dynamically imports `NAVIGATION_PAGES` and executes clean mock rendering of all 13 operational pages.
  - **Result:** **13 of 13 pages verified clean with 0 runtime exceptions**.
- **Anti-Fabrication Protocol:** Fully certified. Zero synthetic outages in live mode, zero assumed customer numbers, zero Visayas/Mindanao leakage, strict separation of benchmark scenarios.
