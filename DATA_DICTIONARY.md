# KISLAP Data Dictionary: Luzon Electricity System Datasets

**Project Title:** KISLAP (*Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts*)  
**Geographic Scope:** **LUZON ONLY, PHILIPPINES**  
- **Interconnected Grid:** National Capital Region (NCR), Cordillera Administrative Region (CAR), Region I (Ilocos), Region II (Cagayan Valley), Region III (Central Luzon), Region IV-A (CALABARZON), Region V (Bicol).
- **Off-Grid Jurisdictions:** MIMAROPA (Region IV-B: Oriental & Occidental Mindoro, Marinduque, Romblon, Palawan) recorded under Luzon Off-Grid generation capacity.
- **Excluded Jurisdictions:** All entities in Visayas, Mindanao, and unverified/offshore locations.

---

## 1. Generation Capacity by Technology (`luzon_generation_capacity_by_technology_2003_2025.csv`)

- **Primary Source:** Department of Energy (DOE) Electric Power Industry Management Bureau (EPIMB) Capacity Bulletin (2003–2025).
- **Time Horizon:** 2003 – 2025 (Annual frequency).
- **Record Count:** 680 rows.

| Column Name | Data Type | Units / Format | Description & Allowed Values | Provenance / Role |
| :--- | :---: | :---: | :--- | :--- |
| `Year` | Integer | `YYYY` | Calendar year of capacity snapshot (2003 to 2025). | DOE Annual EPIMB Bulletin |
| `Grid` | String | String | Electricity transmission grid identifier. Must be strictly `"Luzon"`. | Geographic Boundary Enforcement |
| `Island_Group` | String | String | Major Philippine island group. Must be strictly `"Luzon"`. | National Geographic Standard |
| `Country` | String | String | Sovereign territory. Must be strictly `"Philippines"`. | ISO 3166-1 |
| `Capacity_Type` | String | Category | Classification of power capacity: `"Installed Capacity"` (nameplate rated capability under ideal conditions) or `"Dependable Capacity"` (maximum reliable continuous capability taking into account plant condition, deratings, and ambient site limitations). | DOE Standard Definition |
| `Grid_Connection` | String | Category | Electrical interconnection classification: `"On-Grid"` (connected to high-voltage transmission grid), `"Off-Grid"` (island missionary jurisdictions including MIMAROPA), or `"On+Off Grid Total"` (combined). | DOE Dispatch Classification |
| `Technology` | String | Category | Fuel or conversion technology: `"Coal"`, `"Oil Based"`, `"Natural Gas"`, `"Geothermal"`, `"Hydro"`, `"Biomass"`, `"Solar"`, `"Wind"`, `"BESS"` (Battery Energy Storage), and subtotals `"Renewable Energy (RE)"` and `"Total Capacity"`. | DOE Power Statistics Standard |
| `Capacity_MW` | Float | Megawatts (MW) | Total rated or dependable power capacity in Megawatts. Non-negative numeric value. | Primary Quantitative Supply Metric |

---

## 2. System Peak Demand (`luzon_system_peak_annual_summary_2008_2026.csv` & `monthly`)

- **Primary Source:** National Grid Corporation of the Philippines (NGCP) & Department of Energy (DOE).
- **Time Horizon:** 2008 – 2026 (Annual and Monthly frequency).
- **Annual Records:** 19 rows; **Monthly Records:** 225 rows.

| Column Name | Data Type | Units / Format | Description & Allowed Values | Provenance / Role |
| :--- | :---: | :---: | :--- | :--- |
| `Year` | Integer | `YYYY` | Calendar year (2008 to 2026). | NGCP System Operations |
| `Month_Number` | Integer | `1` – `12` | Calendar month index (1 for January, 12 for December). Present in monthly dataset. | Temporal Index |
| `Month_Name` | String | Three-letter abbr. | Three-letter abbreviation (`Jan`, `Feb`, ..., `Dec`). | UI/Display Field |
| `Grid` | String | String | Grid identifier. Must be strictly `"Luzon"`. | Geographic Filter |
| `Island_Group` | String | String | Major island group (`"Luzon"`). | National Geographic Standard |
| `Country` | String | String | Country (`"Philippines"`). | ISO 3166-1 |
| `Annual_Peak_Demand_MW` / `Peak_Demand_MW` | Float | Megawatts (MW) | Coincident maximum instantaneous or integrated hourly peak demand recorded on the Luzon grid. | Primary Quantitative Demand Metric |
| `Occurrence_Date` | String | `YYYY-MM-DD` | Calendar date on which the peak load was established. | Event Identification |
| `Occurrence_Time` | String | `HH:MM:SS` | Exact timestamp of peak occurrence (typically between 13:00:00 and 15:00:00 during summer afternoon peaks). | Telemetry Event Timestamp |
| `Occurrence_Timestamp` | String | `YYYY-MM-DD HH:MM:SS` | Combined ISO datetime string of the peak event. | Datetime Parsing |
| `Annual_Increase_MW` | Float | Megawatts (MW) | Absolute year-over-year change in peak demand ($Peak_t - Peak_{t-1}$). | Load Growth Tracking |
| `Growth_Rate_Pct` | Float | Percentage (%) | Percentage year-over-year growth rate: $(\Delta MW / Peak_{t-1}) \times 100$. | Econometric Trend Metric |

---

## 3. Hourly Electricity Demand (`luzon_hourly_demand_long_2013_2025.csv` & `wide`)

- **Primary Source:** National Grid Corporation of the Philippines (NGCP) System Operations.
- **Time Horizon:** January 1, 2013 to December 31, 2025 (4,748 consecutive days; 113,952 hourly records).

| Column Name | Data Type | Units / Format | Description & Allowed Values | Provenance / Role |
| :--- | :---: | :---: | :--- | :--- |
| `Date` | Date/String | `YYYY-MM-DD` | Calendar observation date. | Time Index |
| `Year` | Integer | `YYYY` | Observation year (2013 to 2025). | Temporal Filtering |
| `Month` | Integer | `1` – `12` | Month index. | Seasonal Profiling |
| `Day` | Integer | `1` – `31` | Day of the month. | Daily Tracking |
| `Day_Of_Week` | String | Full day name | Name of weekday (`Monday` through `Sunday`). | Workday vs Weekend Analysis |
| `Hour` | Integer | `1` – `24` | Hour of the dispatch day (Hour 1 corresponds to 00:00–01:00; Hour 24 corresponds to 23:00–24:00). | Diurnal Profiling |
| `Demand_MW` | Float | Megawatts (MW) | Integrated hourly grid load for the Luzon interconnected system. Range: 974.0 MW to 13,957.0 MW (mean: 7,918.9 MW). | Primary Load Metric |
| `Grid` | String | String | Transmission grid (`"Luzon"`). | Boundary Integrity |
| `H01` to `H24` | Float | Megawatts (MW) | 24 hourly columns representing individual hour loads in the wide format (`luzon_hourly_demand_wide_2013_2025.csv`). | Cross-Tabulated Load Matrix |
| `Daily_Min_MW` | Float | Megawatts (MW) | Minimum hourly load observed on that calendar day (base load). | Diurnal Base Load |
| `Daily_Max_MW` | Float | Megawatts (MW) | Maximum hourly load observed on that calendar day (daily peak). | Diurnal Peak Load |
| `Daily_Mean_MW` | Float | Megawatts (MW) | Average load over the 24 hours of that day. | Average Power |
| `Daily_Total_MWh` | Float | Megawatt-hours (MWh) | Total electrical energy delivered across the 24 hours ($\sum H01..H24$). | Daily Volume |
| `Daily_Peak_Hour` | Integer | `1` – `24` | Hour in which the maximum demand occurred. | Peak Timing Analysis |
| `Spot_Peak_MW` | Float | Megawatts (MW) | Coincident instantaneous spot peak telemetry recorded by SCADA (where available). | Sub-Hourly Peak Capture |

---

## 4. Regional Energy Delivery (`luzon_energy_delivery_monthly_2013_2025.csv` & `annual`)

- **Primary Source:** Department of Energy (DOE) Distribution Utility and Electric Cooperative wheeling data.
- **Time Horizon:** 2013 – 2025 (Monthly: 1,716 rows; Annual: 143 rows).

| Column Name | Data Type | Units / Format | Description & Allowed Values | Provenance / Role |
| :--- | :---: | :---: | :--- | :--- |
| `Year` | Integer | `YYYY` | Calendar year (2013 to 2025). | Temporal Filtering |
| `Month_Number` | Integer | `1` – `12` | Month of delivery. | Monthly Seasonality |
| `Geographic_Entity` | String | Category | Administrative entity within Luzon: `"LUZON"`, `"NCR"`, `"Total Provincial (Non-Meralco)"`, `"North Luzon"`, `"CAR (Cordillera Administrative Region)"`, `"REGION 1 (Ilocos Region)"`, `"REGION 2 (Cagayan Valley)"`, `"REGION 3 (Central Luzon)"`, `"South Luzon"`, `"REGION IV-A (CALABARZON)"`, `"REGION V (BICOL REGION)"`. | Spatial Disaggregation |
| `Hierarchy_Category` | String | Category | Aggregation level: `"Grid Total"`, `"Franchise Area"`, `"Regional Group"`, `"Administrative Region"`. | Analytical Hierarchy |
| `Hierarchy_Level` | Integer | `1` – `3` | Numerical hierarchy level (1: Top Level, 2: Regional Group / Franchise, 3: Specific Region). | Nested Roll-Up |
| `Parent_Entity` | String | String | Direct parent entity in the geographic hierarchy (e.g. `"Top Level"`, `"LUZON"`, `"North Luzon"`, `"South Luzon"`). | Drill-Down Relationship |
| `Energy_Delivery_MWh` | Float | Megawatt-hours (MWh) | Net electrical energy delivered to distributors and end-users within that geographic boundary. | Spatial Consumption Volume |

---

## 5. Transmission System Loss (`luzon_transmission_system_loss_monthly_2013_2026.csv` & `wide`)

- **Primary Source:** National Grid Corporation of the Philippines (NGCP) Wheeling & Loss Reports.
- **Time Horizon:** 2013 – 2026 (162 monthly observations).

| Column Name | Data Type | Units / Format | Description & Allowed Values | Provenance / Role |
| :--- | :---: | :---: | :--- | :--- |
| `Year` | Integer | `YYYY` | Observation year (2013 to 2026). | Time Index |
| `Month_Number` | Integer | `1` – `12` | Observation month. | Monthly Loss Seasonality |
| `System_Loss_Pct` | Float | Percentage (%) | Electrical losses incurred across the Luzon high-voltage transmission grid expressed as a percentage of gross energy wheeled. Historical mean: $2.30\%$; range: $1.76\%$ to $3.16\%$. | Grid Efficiency Metric |
| `Grid` | String | String | Transmission grid (`"Luzon"`). | Boundary Enforcement |

---

## 6. Analytical & Simulated Derived Columns (Created by KISLAP Engines)

These columns are produced dynamically by `src/supply_demand.py` and `src/alert_engine.py`:

| Variable / Column Name | Engine Origin | Units / Format | Mathematical Formula / Derivation | Operational Meaning in KISLAP |
| :--- | :---: | :---: | :--- | :--- |
| `Operating_Reserve_MW` | `supply_demand.py` & `alert_engine.py` | Megawatts (MW) | $OR = \text{Capacity}_{\text{dependable}} - \text{Demand}$ | Net surplus or deficit capacity remaining above current load. |
| `Reserve_Margin_Pct` | `supply_demand.py` & `alert_engine.py` | Percentage (%) | $RM\% = \left(\frac{\text{Capacity}_{\text{dependable}} - \text{Demand}_{\text{peak}}}{\text{Demand}_{\text{peak}}}\right) \times 100$ | Relative cushion of dependable capacity above peak demand. |
| `Regulating_Reserve_MW` | `alert_engine.py` | Megawatts (MW) | $RR = \left(\frac{\text{regulating\_pct}}{100}\right) \times \text{Demand}$ | Spinning reserve required for sub-minute frequency stabilization. |
| `Contingency_Reserve_MW` | `alert_engine.py` | Megawatts (MW) | Configured preliminary default: $668.0\text{ MW}$ | Reserve required to cover the sudden trip of the largest single generator in Luzon. |
| `Required_Reserve_MW` | `alert_engine.py` | Megawatts (MW) | $CR$ (contingency only) or $CR + RR$ (contingency plus regulating) | Threshold below which a Yellow Alert is triggered. |
| `Alert_Status` | `alert_engine.py` | Enum Category | `NORMAL`, `YELLOW ALERT`, `RED ALERT`, `INSUFFICIENT DATA` | Evaluated grid security status based on reserve thresholds. |
| `Is_Official_NGCP_Alert` | `alert_engine.py` | Boolean (`True`/`False`) | Defaults to `False`. Only `True` if verified with official bulletin citation. | Governance safeguard to prevent unverified model outputs from being cited as official declarations. |
| `Data_Compatibility_Status` | `supply_demand.py` | Category | `Comparable` (2008-2025), `Missing Peak Demand (pre-2008)`, `Missing Capacity Data (post-2025)`. | Handles temporal mismatch across official publications. |
| `Comparison_Type` | `supply_demand.py` | String | `Annual Macro Benchmark (Not Real-Time Dispatch)` | Prevents mistaking annual capacity summaries for real-time dispatch availability. |

---

## 7. Predictive Demand Forecasting Schema (`demand_forecasting.py`)

These fields are produced dynamically by the predictive forecasting module and are exported to CSV:

| Column Name | Data Type | Units / Format | Description & Operational Meaning | Provenance / Role |
| :--- | :---: | :---: | :--- | :--- |
| `Timestamp` | Datetime / String | `YYYY-MM-DD HH:MM:SS` | Starting hourly timestamp of the forecasted load dispatch hour (Philippine Standard Time). | Temporal Forecast Axis |
| `Date` | String | `YYYY-MM-DD` | Calendar date of the forecasted hour. | Daily Grouping |
| `Hour` | Integer | `1` – `24` | Hour of the dispatch day (1 to 24). | Diurnal Profiling |
| `Forecast_Demand_MW` | Float | Megawatts (MW) | Point prediction of expected integrated hourly Luzon grid electricity demand. | Primary Forecast Value |
| `Lower_Bound_95_MW` | Float | Megawatts (MW) | Lower boundary of the 95% statistical prediction interval ($\hat{y} - 1.96 \times \sigma_e \sqrt{1 + h/H}$). | Uncertainty Floor |
| `Upper_Bound_95_MW` | Float | Megawatts (MW) | Upper boundary of the 95% statistical prediction interval ($\hat{y} + 1.96 \times \sigma_e \sqrt{1 + h/H}$). | Uncertainty Ceiling / Risk Metric |
| `Model_Used` | String | Category | Name of the active predictive algorithm used (e.g. `"Seasonal Naive (168h Baseline)"`, `"Adaptive Hybrid Forecaster"`, `"Multi-Seasonal Harmonic Regression"`). | Algorithmic Provenance |
| `Horizon` | String | Category | Configured operational planning horizon (`"Next 24 Hours"`, `"Next 7 Days"`, `"Next 14 Days"`, `"Next 30 Days"`). | Operational Window |
| `MAE_MW` | Float | Megawatts (MW) | Mean Absolute Error evaluated on the chronological out-of-sample holdout test window. | Accuracy Metric |
| `RMSE_MW` | Float | Megawatts (MW) | Root Mean Squared Error evaluated on the chronological out-of-sample holdout test window. | Peak Error Penalty Metric |
| `MAPE_Pct` | Float | Percentage (%) | Mean Absolute Percentage Error on the holdout test window. | Relative Accuracy Metric |

