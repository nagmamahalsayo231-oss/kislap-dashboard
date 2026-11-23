# Comprehensive Data Cleaning & Geographical Filtering Audit Report
**Project Name:** KISLAP (Philippine Power & Energy Data Analytics)  
**Geographical Scope:** **Luzon, Philippines ONLY**  
**Execution Date:** 2026-11-05  

---

## 1. Executive Summary

A comprehensive data cleaning, geographical filtering, and structural standardization pipeline was executed across all prepared datasets within the project repository. In accordance with strict geographical constraints, **all records, sheets, and aggregated figures belonging to Visayas, Mindanao, national aggregates (Total Philippines), or unverified geographical locations were systematically identified, audited, and purged**.

The original datasets have been preserved in a timestamped backup directory (`raw_backup/`), updated in-place with pristine, publication-grade formatting, and additionally compiled into high-performance, tidy CSV formats within `cleaned_datasets/` for direct downstream consumption in statistical pipelines, machine learning models, and interactive Streamlit dashboards.

```
📁 KISLAP Project Workspace
├── 📁 raw_backup/                          <-- Safe copies of original raw unedited datasets
│   ├── Hourly Demand per Grid.xlsx
│   ├── Energy Delivery per Region.xlsx
│   ├── Energy Delivery per Region (1).xlsx
│   ├── System Loss.xlsx
│   └── System Peak.xlsx
├── 📁 cleaned_datasets/                     <-- Cleaned, tidy, analysis-ready CSV formats
│   ├── luzon_hourly_demand_wide_2013_2025.csv
│   ├── luzon_hourly_demand_long_2013_2025.csv
│   ├── luzon_energy_delivery_monthly_2013_2025.csv
│   ├── luzon_energy_delivery_annual_summary_2013_2025.csv
│   ├── luzon_transmission_system_loss_monthly_2013_2026.csv
│   ├── luzon_transmission_system_loss_wide_2013_2026.csv
│   ├── luzon_system_peak_monthly_2008_2026.csv
│   ├── luzon_system_peak_annual_summary_2008_2026.csv
│   └── luzon_generation_capacity_by_technology_2003_2025.csv
├── 📄 Hourly Demand per Grid.xlsx          <-- In-place cleaned (Luzon Grid only)
├── 📄 Energy Delivery per Region.xlsx      <-- In-place cleaned (Luzon regions only)
├── 📄 Energy Delivery per Region (1).xlsx  <-- In-place cleaned synchronized duplicate
├── 📄 System Loss.xlsx                     <-- In-place cleaned (Luzon Grid only)
├── 📄 System Peak.xlsx                     <-- In-place cleaned (Luzon Grid only)
└── 📄 clean_datasets.py                    <-- Fully automated reproducible cleaning pipeline
```

---

## 2. Geographical Boundary & Jurisdiction Matrix

To ensure zero ambiguity during filtering, all Philippine administrative subdivisions and power grids were mapped according to Philippine Standard Geographic Code (PSGC) and National Grid Corporation of the Philippines (NGCP) grid boundaries:

| Status | Geographical Scope | Entities Included / Excluded | Justification |
| :--- | :--- | :--- | :--- |
| **RETAINED** | **Luzon Island Group** | • **Luzon Grid Total**<br>• **National Capital Region (NCR)** (Metro Manila)<br>• **Total Provincial (Non-Meralco)**<br>• **North Luzon Sub-Grid**<br>• **CAR** (Cordillera Administrative Region)<br>• **Region 1** (Ilocos Region)<br>• **Region 2** (Cagayan Valley)<br>• **Region 3** (Central Luzon)<br>• **South Luzon Sub-Grid**<br>• **Region IV-A** (CALABARZON)<br>• **Region V** (Bicol Region) | Strict target jurisdiction: Luzon, Philippines. |
| **EXCLUDED** | **Visayas Island Group** | • Visayas Grid Total<br>• Region VI (Western Visayas)<br>• Region VII (Central Visayas)<br>• Region VIII (Eastern Visayas)<br>• NIR (Negros Island Region)<br>• Sub-Grids: Cebu, Negros, Panay, Leyte-Samar, Bohol | Non-Luzon jurisdiction (Central Philippines). Excluded per mandate. |
| **EXCLUDED** | **Mindanao Island Group** | • Mindanao Grid Total<br>• Region IX (Zamboanga Peninsula)<br>• Region X (Northern Mindanao)<br>• Region XI (Davao Region)<br>• Region XII (SOCCSKSARGEN)<br>• Region XIII (Caraga)<br>• BARMM / ARMM (Bangsamoro Autonomous Region) | Non-Luzon jurisdiction (Southern Philippines). Excluded per mandate. |
| **EXCLUDED** | **National Aggregates** | • TOTAL PHILIPPINES (National Sums) | Confounded data combining Luzon with Visayas and Mindanao. |
| **EXCLUDED** | **Unverified / Blank** | • Blank phantom rows and unassigned cells | Data quality hazard. |

---

## 3. Dataset-by-Dataset Audit & Transformation Log

### 3.1. Hourly Demand per Grid (`Hourly Demand per Grid.xlsx`)

* **Primary Source:** National Grid Corporation of the Philippines (NGCP) System Operations
* **Temporal Coverage:** 2013-01-01 to 2025-12-31 (13 Years / 4,748 Consecutive Days)
* **Pre-Cleaning State:**
  * Contained 8 sheets: 1 Luzon sheet, 6 Visayas sheets (`VISAYAS`, `CEBU`, `NEGROS`, `PANAY`, `LEY-SAM`, `BOHOL`), and 1 Mindanao sheet (`MINDANAO`).
  * Column 26 was a completely empty unlabelled artifact.
  * Column 27 contained intermittent `Spot Peak` values starting only in 2021.
* **Cleaning & Filtering Actions:**
  1. **Purged Sheets:** Deleted all 7 Visayas and Mindanao sheets, eliminating over 33,000 non-Luzon daily load records.
  2. **Retained Sheet:** Preserved exclusively `LUZON HOURLY LOAD 2013-2025`.
  3. **Column Standardization:** Dropped empty column 26; renamed hour columns to standard `Hour 1` through `Hour 24` (`H01` to `H24`).
  4. **Derived Analytics:** Engineered daily summary statistics across the 24-hour profile:
     * `Daily_Min_MW` (Base Load)
     * `Daily_Max_MW` (Daily Coincident Peak Load)
     * `Daily_Mean_MW` (Average Operating Demand)
     * `Daily_Total_MWh` (Total Daily Energy Delivered)
     * `Daily_Peak_Hour` (Diurnal Peak Hour index 1–24)
  5. **Tidy Reshaping:** Generated a normalized long-format table with 113,952 hourly records, featuring explicit calendar flags (`Year`, `Month`, `Day`, `Day_Of_Week`, `Hour`).
* **Validation Check:**
  * Total Days: **4,748** (0 missing dates across 13 years)
  * Null Count across H01–H24: **0**
  * Negative / Zero Outliers: **0**
  * Geographical Purity: **100% Luzon Grid**

---

### 3.2. Energy Delivery per Region (`Energy Delivery per Region.xlsx` & `(1)`)

* **Primary Source:** NGCP Billing & Transmission Service Data
* **Temporal Coverage:** 2013 to 2025 (13 Annual Reporting Worksheets)
* **Pre-Cleaning State:**
  * Contained mixed national totals, Luzon regional subdivisions, 4 Visayas regions, and 6 Mindanao regions.
  * Phantom empty rows extended down to Row 178 across all sheets.
  * Sheet `2024` contained unresolvable external workbook formula references (`=[3]RegionalBDE!D$7/1000` and `VLOOKUP`).
* **Cleaning & Filtering Actions:**
  1. **External Dependency Removal:** Cached and locked evaluated floating-point numeric values, eliminating all external file reference breakage.
  2. **Geographical Pruning:** In every annual worksheet from 2013 to 2025:
     * Excluded Row 5 (`TOTAL PHILIPPINES`).
     * Excluded Rows 19+ (`VISAYAS`, `Region VI`, `Region VII`, `Region VIII`, `NIR`, `MINDANAO`, `Region IX`, `Region X`, `Region XI`, `Region XII`, `Region XIII`, `BARMM/ARMM`).
     * Excluded Rows 32 to 178 (147 phantom empty rows).
     * Retained strictly the 11 verified Luzon administrative entities.
  3. **Structural Classification:** Enriched each record with an explicit hierarchical schema:
     * `LUZON`: Top-Level Grid Total (Level 1)
     * `NCR`: Metropolitan Area under Luzon (Level 2)
     * `Total Provincial (Non-Meralco)`: Provincial Total under Luzon (Level 2)
     * `North Luzon` & `South Luzon`: Sub-Grid Totals (Level 3)
     * `CAR`, `Region 1`, `Region 2`, `Region 3`, `Region IV-A`, `Region V`: Administrative Regions (Level 4)
  4. **Duplicate Synchronization:** Mirrored identical cleaned content to `Energy Delivery per Region (1).xlsx`.
* **Validation Check:**
  * Cleaned Monthly Records: **1,716 observations**
  * Cleaned Annual Records: **143 observations**
  * Math Consistency Check: $\text{NCR} + \text{Total Provincial} \equiv \text{LUZON}$ (Verified across all 13 years).

---

### 3.3. Transmission System Loss (`System Loss.xlsx`)

* **Primary Source:** NGCP System Operations Transmission Loss Summary
* **Temporal Coverage:** 2013 to 2026 (Monthly Percentage Series)
* **Pre-Cleaning State:**
  * Sheet `SL Summary 2013-2026` stacked 4 separate geographical sections: Luzon (Rows 6–20), Visayas (Rows 21–34), Mindanao (Rows 35–48), and Philippines National Total (Rows 49–62).
  * Trailing columns 17 and 18 contained empty layout artifacts.
* **Cleaning & Filtering Actions:**
  1. **Geographical Exclusion:** Purged Visayas (Rows 21–34), Mindanao (Rows 35–48), and Philippines Total (Rows 49–62).
  2. **Retained Section:** Extracted strictly Rows 6 to 20 representing the Luzon Transmission System Loss.
  3. **Table Standardization:**
     * Formatted header years: 2013 through 2026.
     * Retained monthly series (Jan to Dec) plus Annual Average System Loss.
     * Calculated clean long-format dataset (`luzon_transmission_system_loss_monthly_2013_2026.csv`).
* **Validation Check:**
  * Total Monthly Observations: **162**
  * System Loss % Range: **1.860% to 2.839%** (Average: ~2.27%)
  * Non-Luzon Records: **0**

---

### 3.4. System Peak Demand (`System Peak.xlsx`)

* **Primary Source:** NGCP System Operator Peak Demand Monitoring
* **Temporal Coverage:** 2008 to 2026 (Monthly Coincident Peaks, Dates, and Timestamps)
* **Pre-Cleaning State:**
  * Contained 3 stacked geographical tables: Luzon (Rows 4–21), Visayas (Rows 25–42), and Mindanao (Rows 46–63).
  * Header layout featured 3 interleaved columns per year (`Demand MW`, `Date of Occurrence`, `Time of Occurrence`).
  * Times were stored as concatenated military strings (e.g. `'1323H'`).
* **Cleaning & Filtering Actions:**
  1. **Geographical Exclusion:** Deleted Rows 22 to 65 containing Visayas and Mindanao peak statistics.
  2. **Timestamp Normalization:** Standardized military time notation into formal ISO-8601 time strings (e.g., `'1323H'` $\rightarrow$ `'13:23:00'`) and concatenated complete datetime timestamps (`YYYY-MM-DD HH:MM:SS`).
  3. **Relational Decomposition:**
     * Exported `luzon_system_peak_monthly_2008_2026.csv` (225 monthly peak records).
     * Exported `luzon_system_peak_annual_summary_2008_2026.csv` (19 annual historical records including annual peak MW, exact occurrence timestamp, annual MW increase/decrease, and YoY growth rate %).
* **Validation Check:**
  * Historic Luzon All-Time High Peak in Dataset: **14,534 MW (Recorded on May 28, 2026 at 14:33H)**
  * Non-Luzon Records: **0**

---

### 3.5. Generation Capacity by Plant Type & Technology (`PDF Extraction`)

* **Primary Source:** Department of Energy (DOE) Power Statistics
* **Temporal Coverage:** 2003 to 2025
* **Extraction & Filtering Actions:**
  * Filtered out Visayas, Mindanao, and Philippines national aggregate blocks present on Pages 1–6 of `2-Installed-and-Dependable-Capacity-per-Grid-and-per-technology-2003-2025.pdf`.
  * Parsed On-Grid, Off-Grid, and Combined Installed and Dependable Capacities specifically for the **Luzon Grid**.
  * Technologies extracted: Coal, Oil Based, Natural Gas, Renewable Energy (Geothermal, Hydro, Biomass, Solar, Wind), Battery Energy Storage Systems (BESS), and Total Capacity.
  * Exported to: `cleaned_datasets/luzon_generation_capacity_by_technology_2003_2025.csv` (680 observations).

---

## 4. Verification & Integrity Checklist

```mermaid
flowchart TD
    A["Raw Datasets in Project Folder"] --> B["Automated Pipeline (clean_datasets.py)"]
    B --> C["Geographical Filtering"]
    C -->|Retain Only| D["Luzon Grid & Admin Regions"]
    C -->|Exclude| E["Visayas, Mindanao, National & Unknowns"]
    D --> F["Data Type & Value Validation"]
    F --> G["In-Place Excel Updates"]
    F --> H["Tidy CSV Export (cleaned_datasets/)"]
    G --> I["Final Verification Audit: PASSED (100% Luzon)"]
    H --> I
```

| Verification Parameter | Target Requirement | Audit Result | Status |
| :--- | :--- | :--- | :---: |
| **Geographical Filtering** | Exclude Visayas, Mindanao, unverified locations | 0 non-Luzon records in all output files | **PASSED** |
| **National Total Exclusion** | Exclude confounded "Total Philippines" records | All national aggregate rows removed | **PASSED** |
| **Data Completeness** | Continuous daily hourly load (2013–2025) | Exactly 4,748 consecutive dates verified | **PASSED** |
| **Numeric Validity** | No negative values or calculation artifacts | All demand, delivery, and capacity values $> 0$ | **PASSED** |
| **External Formulas** | No `#REF!` or unresolved external links | 100% self-contained static numeric values | **PASSED** |
| **Duplicate Sync** | Synchronize `Energy Delivery per Region (1).xlsx` | Exact identical byte/structure match | **PASSED** |
| **Backup Verification** | Safe preservation of pre-cleaned state | 5 raw files stored intact in `raw_backup/` | **PASSED** |

---

## 5. Recommended Usage for Downstream Analytics

All files in `cleaned_datasets/` can now be loaded directly into Python without custom Excel range slicing:

```python
import pandas as pd

# Load Luzon hourly load demand (2013-2025)
df_hourly = pd.read_csv('cleaned_datasets/luzon_hourly_demand_long_2013_2025.csv')

# Load Luzon monthly regional energy delivery (2013-2025)
df_delivery = pd.read_csv('cleaned_datasets/luzon_energy_delivery_monthly_2013_2025.csv')

# Load Luzon transmission system loss (2013-2026)
df_loss = pd.read_csv('cleaned_datasets/luzon_transmission_system_loss_monthly_2013_2026.csv')

# Load Luzon system peak demand (2008-2026)
df_peak = pd.read_csv('cleaned_datasets/luzon_system_peak_monthly_2008_2026.csv')

# Load Luzon generation capacity by fuel technology (2003-2025)
df_capacity = pd.read_csv('cleaned_datasets/luzon_generation_capacity_by_technology_2003_2025.csv')
```
