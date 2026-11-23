# KISLAP COMPREHENSIVE DATASET DICTIONARY
**System:** KISLAP (*Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts*)  
**Subject:** Fundamentals of Data Analytics  
**Institution:** Leuteboro National High School, Department of Education — MIMAROPA Region  
**Audit Date:** November 2026  
**Geographic Scope:** Strictly Luzon Grid Only (NCR, CAR, Region I to Region V, and MIMAROPA Off-Grid Islands)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid (100% Excluded)

---

## 1. Master Dataset Inventory

The KISLAP data repository (`cleaned_datasets/`) contains twenty-three (23) structured CSV files categorized into four functional groups:
1. **Verified Historical Telemetry & Benchmarks (9 datasets):** Metered hourly demand, coincident system peaks, transmission losses, annual/monthly regional deliveries, generation capacity by technology, and weekly forward supply outlook.
2. **Audited Infrastructure & Meteorological Baselines (4 datasets):** Power plant geospatial registry, GenCo corporate capacity portfolio, PAGASA 30-year climatological standard normals, and transmission loss matrix.
3. **Operational Intake Relational Templates (6 datasets):** Standardized relational schemas for utility feeder interruptions, real-time brownout incidents, daily metered plant dispatch, synoptic weather observations, weather forecasts, and external constraints (all maintained with 0 data rows to prevent synthetic data pollution).
4. **Quarantined Demonstration Datasets (4 datasets):** Synthetic and benchmark demonstration records strictly isolated via `is_sample_record = True` to allow safe UI validation without contaminating operational telemetry.

```
+-------------------------------------------------------------------------------------------------------------------+
| #  | Dataset File Name                                        | Records | Columns | Temporal Coverage | Status   |
+-------------------------------------------------------------------------------------------------------------------+
| 1  | luzon_hourly_demand_long_2013_2025.csv                   | 113,952 | 10      | 2013-01-01 - 2025 | 🟠 STALE |
| 2  | luzon_hourly_demand_wide_2013_2025.csv                   | 4,748   | 34      | 2013-01-01 - 2025 | 🟠 STALE |
| 3  | luzon_generation_capacity_by_technology_2003_2025.csv    | 680     | 8       | 2003 - 2025       | 🟢 AVAIL |
| 4  | luzon_system_peak_annual_summary_2008_2026.csv           | 19      | 9       | 2008 - 2026       | 🟢 AVAIL |
| 5  | luzon_system_peak_monthly_2008_2026.csv                  | 225     | 10      | 2008 - 2026       | 🟢 AVAIL |
| 6  | luzon_energy_delivery_monthly_2013_2025.csv              | 1,716   | 11      | 2013 - 2025       | 🟠 STALE |
| 7  | luzon_energy_delivery_annual_summary_2013_2025.csv       | 143     | 6       | 2013 - 2025       | 🟢 AVAIL |
| 8  | luzon_transmission_system_loss_monthly_2013_2026.csv     | 162     | 7       | 2013 - 2026       | 🟢 AVAIL |
| 9  | luzon_transmission_system_loss_wide_2013_2026.csv        | 13      | 18      | 2013 - 2026       | 🟢 AVAIL |
| 10 | luzon_weekly_supply_outlook.csv                          | 156     | 24      | 2024 - 2026       | 🟢 AVAIL |
| 11 | luzon_genco_capacity_portfolio.csv                       | 38      | 16      | As of Dec 2024    | 🟢 AVAIL |
| 12 | luzon_power_plant_registry.csv                           | 38      | 22      | As of Dec 2024    | 🟢 AVAIL |
| 13 | luzon_weather_monthly_normals_pagasa.csv                 | 72      | 17      | 1991 - 2020 Norm  | 🟢 AVAIL |
| 14 | luzon_power_interruptions.csv                            | 0       | 13      | Empty Template     | ⚪ UNAVAIL|
| 15 | luzon_current_brownout_reports.csv                       | 0       | 25      | Empty Template     | ⚪ UNAVAIL|
| 16 | luzon_daily_power_generation.csv                         | 0       | 17      | Empty Template     | ⚪ UNAVAIL|
| 17 | luzon_weather_observations.csv                           | 0       | 20      | Empty Template     | ⚪ UNAVAIL|
| 18 | luzon_weather_forecasts.csv                              | 0       | 19      | Empty Template     | ⚪ UNAVAIL|
| 19 | luzon_external_factors_template.csv                      | 0       | 19      | Empty Template     | ⚪ UNAVAIL|
| 20 | sample_luzon_brownout_reports.csv                        | 10      | 25      | Quarantined Demo   | 🟣 SAMPLE |
| 21 | sample_luzon_daily_power_generation.csv                  | 448     | 17      | Quarantined Demo   | 🟣 SAMPLE |
| 22 | sample_luzon_weather_forecasts.csv                       | 18      | 19      | Quarantined Demo   | 🟣 SAMPLE |
| 23 | sample_luzon_weather_observations.csv                    | 42      | 20      | Quarantined Demo   | 🟣 SAMPLE |
+-------------------------------------------------------------------------------------------------------------------+
```

---

## 2. Detailed Technical Dictionaries for Core Datasets

### 2.1 Luzon Hourly SCADA Demand (Long Format)
- **File:** `cleaned_datasets/luzon_hourly_demand_long_2013_2025.csv`
- **Record Count:** 113,952 rows $\times$ 10 columns
- **Null Values:** 0 null values
- **Temporal Span:** 2013-01-01 01:00 PST to 2025-12-31 24:00 PST (13 full calendar years)
- **Primary Source:** National Grid Corporation of the Philippines (NGCP) System Operations Telemetry Archive

| Column Name | Data Type | Unit / Format | Description & Valid Range | Provenance / Role |
| :--- | :--- | :--- | :--- | :--- |
| `Date` | Date | `YYYY-MM-DD` | Calendar date of dispatch observation. | Time-series daily key |
| `Year` | Integer | `YYYY` | Calendar year (2013 to 2025). | Multi-year filter |
| `Month` | Integer | `1` to `12` | Month of observation. | Monthly seasonality |
| `Day` | Integer | `1` to `31` | Day of the month. | Calendar indexing |
| `Day_Of_Week` | Categorical | String | Day name (`Monday` through `Sunday`). | Weekend vs. weekday profiling |
| `Hour` | Integer | `1` to `24` | Hour of dispatch day (Hour 1: 00:00–01:00 PST; Hour 24: 23:00–24:00 PST). | Diurnal load profiling |
| `Demand_MW` | Float | Megawatts (MW) | Coincident metered integrated hourly load of the Luzon synchronous transmission grid. Valid range: 974.0 MW to 13,957.0 MW (mean: 7,918.94 MW). | Primary dependent demand variable |
| `Grid` | String | Literal | Must be strictly `"Luzon"`. | Geographic boundary enforcement |
| `Island_Group`| String | Literal | Major Philippine island group (`"Luzon"`). | National standard classification |
| `Country` | String | Literal | Sovereign jurisdiction (`"Philippines"`). | ISO 3166-1 |

---

### 2.2 Luzon Hourly SCADA Demand Matrix (Wide Format)
- **File:** `cleaned_datasets/luzon_hourly_demand_wide_2013_2025.csv`
- **Record Count:** 4,748 rows $\times$ 34 columns
- **Temporal Span:** 2013-01-01 to 2025-12-31 (4,748 calendar days)
- **Primary Source:** NGCP System Operations Telemetry Archive

| Column Name | Data Type | Unit / Format | Description & Valid Range | Provenance / Role |
| :--- | :--- | :--- | :--- | :--- |
| `Date` | Date | `YYYY-MM-DD` | Calendar observation date. | Primary daily record key |
| `Grid` | String | Literal | Must be strictly `"Luzon"`. | Geographic boundary enforcement |
| `Island_Group`| String | Literal | `"Luzon"`. | Geographic metadata |
| `Country` | String | Literal | `"Philippines"`. | ISO 3166-1 |
| `H01` to `H24` | Float | Megawatts (MW) | 24 individual columns representing integrated hourly load for each hour of the day. | Diurnal heatmaps and load duration curves |
| `Daily_Min_MW` | Float | Megawatts (MW) | Minimum load recorded on that calendar day (diurnal baseload). Range: 974.0 to 9,842.0 MW. | Baseload capacity tracking |
| `Daily_Max_MW` | Float | Megawatts (MW) | Maximum load recorded on that calendar day (daily peak). Range: 1,842.0 to 13,957.0 MW. | Peak stress analysis |
| `Daily_Mean_MW`| Float | Megawatts (MW) | Arithmetic average of 24 hourly readings. | Daily baseline energy |
| `Daily_Total_MWh`| Float | Megawatt-hours (MWh)| Sum of all 24 hourly loads on that day ($\sum H01..H24$). | Daily energy volume |
| `Daily_Peak_Hour`| Integer | `1` to `24` | Specific hour in which `Daily_Max_MW` occurred. | Diurnal peak timing shift |
| `Spot_Peak_MW` | Float | Megawatts (MW) | Coincident instantaneous spot peak captured by SCADA. Contains 2,922 missing values across early historical years where only integrated hourly averages were archived. | High-frequency telemetry |

---

### 2.3 Generation Capacity by Technology
- **File:** `cleaned_datasets/luzon_generation_capacity_by_technology_2003_2025.csv`
- **Record Count:** 680 rows $\times$ 8 columns
- **Null Values:** 0 null values
- **Temporal Span:** 2003 to 2025 (Annual frequency)
- **Primary Source:** Department of Energy (DOE) Electric Power Industry Management Bureau (EPIMB) Annual Power Statistics

| Column Name | Data Type | Unit / Format | Description & Valid Range | Provenance / Role |
| :--- | :--- | :--- | :--- | :--- |
| `Year` | Integer | `YYYY` | Calendar snapshot year (2003 to 2025). | Annual time index |
| `Grid` | String | Literal | Must be strictly `"Luzon"`. | Geographic boundary enforcement |
| `Island_Group`| String | Literal | `"Luzon"`. | Geographic metadata |
| `Country` | String | Literal | `"Philippines"`. | ISO 3166-1 |
| `Capacity_Type`| Categorical | String | Type of capacity metric:<br>- `"Installed Capacity"`: Nameplate manufacturer rating under ideal test conditions.<br>- `"Dependable Capacity"`: Reliable continuous net generating capacity under actual site operating conditions. | Regulatory capacity taxonomy |
| `Grid_Connection`| Categorical | String | Classification of electrical grid connection:<br>- `"On-Grid"`: Connected to high-voltage transmission grid.<br>- `"Off-Grid"`: Missionary island jurisdictions (e.g., MIMAROPA isolated grids).<br>- `"On+Off Grid Total"`: Combined total. | Dispatch jurisdiction classification |
| `Technology` | Categorical | String | Power plant conversion technology: `"Coal"`, `"Oil Based"`, `"Natural Gas"`, `"Geothermal"`, `"Hydro"`, `"Biomass"`, `"Solar"`, `"Wind"`, `"Renewable Energy (RE)"`, and `"Total Capacity"`. | Fuel mix analysis |
| `Capacity_MW` | Float | Megawatts (MW) | Total capacity value in Megawatts. Non-negative numeric value. | Primary supply asset baseline |

---

### 2.4 Annual System Peak Demand Summary
- **File:** `cleaned_datasets/luzon_system_peak_annual_summary_2008_2026.csv`
- **Record Count:** 19 rows $\times$ 9 columns
- **Temporal Span:** 2008 to 2026
- **Primary Source:** NGCP System Operations Annual Peak Telemetry Bulletins

| Column Name | Data Type | Unit / Format | Description & Valid Range | Provenance / Role |
| :--- | :--- | :--- | :--- | :--- |
| `Year` | Integer | `YYYY` | Calendar year (2008 to 2026). | Annual key |
| `Grid` | String | Literal | Must be strictly `"Luzon"`. | Geographic scope |
| `Island_Group`| String | Literal | `"Luzon"`. | Geographic metadata |
| `Country` | String | Literal | `"Philippines"`. | ISO 3166-1 |
| `Annual_Peak_Demand_MW`| Float | Megawatts (MW) | Coincident annual peak electricity demand on the Luzon interconnected grid. Historical range: 6,674.0 MW (2008) to 14,016.0 MW (2024); official outlook: 14,534.0 MW (2026). | Primary macro demand stress metric |
| `Occurrence_Date` | Date | `YYYY-MM-DD` | Date of the annual peak event (typically occurring in April, May, or June). | Temporal peak tracking |
| `Occurrence_Time` | Time | `HH:MM:SS` | Timestamp of peak occurrence (typically between 13:00 and 15:30 PST). | Diurnal peak timestamp |
| `Annual_Increase_MW` | Float | Megawatts (MW) | Year-over-year change in peak demand ($Peak_t - Peak_{t-1}$). | Capacity expansion planning |
| `Growth_Rate_Pct` | Float | Percentage (%) | Year-over-year percentage growth rate. Range: -2.12% (2020 COVID lockdown) to +11.68% (2024 El Niño heatwave). | Econometric load forecasting |

---

### 2.5 Monthly Transmission System Loss
- **File:** `cleaned_datasets/luzon_transmission_system_loss_monthly_2013_2026.csv`
- **Record Count:** 162 rows $\times$ 7 columns
- **Null Values:** 0 null values
- **Temporal Span:** 2013 to 2026 (Monthly frequency)
- **Primary Source:** Energy Regulatory Commission (ERC) Wheeling & Loss Compliance Filings

| Column Name | Data Type | Unit / Format | Description & Valid Range | Provenance / Role |
| :--- | :--- | :--- | :--- | :--- |
| `Year` | Integer | `YYYY` | Observation year (2013 to 2026). | Time index |
| `Month_Number`| Integer | `1` to `12` | Calendar month index (1 for January, 12 for December). | Monthly seasonality |
| `Month_Name` | String | Abbreviation | Three-letter month name (`Jan`, `Feb`, ..., `Dec`). | Display label |
| `Grid` | String | Literal | Must be strictly `"Luzon"`. | Scope boundary |
| `Island_Group`| String | Literal | `"Luzon"`. | Regional metadata |
| `Country` | String | Literal | `"Philippines"`. | ISO 3166-1 |
| `System_Loss_Pct`| Float | Percentage (%) | Technical and non-technical transmission losses incurred across the Luzon high-voltage transmission grid expressed as a percentage of gross wheeled energy. Mean: 2.30%; Range: 1.76% to 3.16%; ERC Statutory Cap: 2.75%. | Grid transmission efficiency |

---

### 2.6 Weekly Supply-Demand Outlook (2024–2026)
- **File:** `cleaned_datasets/luzon_weekly_supply_outlook.csv`
- **Record Count:** 156 rows $\times$ 24 columns
- **Temporal Span:** 2024-01-01 to 2026-12-21 (156 consecutive weeks)
- **Primary Source:** Department of Energy (DOE) & NGCP 2024–2026 LVM Weekly Power Outlook (Annex 1)

| Column Name | Data Type | Unit / Format | Description & Valid Range | Provenance / Role |
| :--- | :--- | :--- | :--- | :--- |
| `Grid` | String | Literal | Must be strictly `"Luzon"`. | Scope boundary |
| `Year` | Integer | `YYYY` | Calendar year (2024, 2025, 2026). | Multi-year filter |
| `Week` | Integer | `1` to `52` | Operational week number of the calendar year. | Weekly forward index |
| `Start Date` | Date | `YYYY-MM-DD` | Starting Monday of the operational week. | Week timeline |
| `End Date` | Date | `YYYY-MM-DD` | Ending Sunday of the operational week. | Week timeline |
| `Dependable MW`| Float | Megawatts (MW) | Total dependable generating capacity expected on the Luzon grid. Range: 18,770.0 to 20,340.0 MW. | Baseline dependable supply |
| `Available MW` | Float | Megawatts (MW) | Available capacity after deducting scheduled maintenance and planned outages. Range: 14,372.0 to 20,103.0 MW. | Forward operational supply |
| `Planned Outage MW`| Float | Megawatts (MW) | Raw planned outage column. All 156 values are null in the original PDF table because NGCP published available capacity directly. | Preserved source truth |
| `Planned Outage Derived MW`| Float | Megawatts (MW)| Mathematically derived planned maintenance capacity: $Dependable\_MW - Available\_MW$. Range: 237.0 to 4,398.0 MW. | Maintenance scheduling tracking |
| `Demand MW` | Float | Megawatts (MW) | Forecast coincident peak demand for the operational week. Range: 11,157.0 to 15,683.0 MW. | Forward weekly load forecast |
| `Operating Margin MW`| Float | Megawatts (MW)| Forward operating reserve margin: $Available\_MW - Demand\_MW$. | Forward reserve adequacy |
| `Regulating Reserve MW`| Float | Megawatts (MW)| Required regulating reserve (4% of weekly peak demand). Range: 446.3 to 627.3 MW. | Ancillary service requirement |
| `Contingency Reserve MW`| Float | Megawatts (MW)| Regulated contingency reserve requirement based on the largest single unit (668.0 MW). | Contingency cushion |
| `Coal MW` to `Thermal MW`| Float | Megawatts (MW)| Forward fuel-specific capacity contributions. | Fuel mix outlook |
| `Source` | String | Literal | Regulatory provenance string (`"NGCP 2024-2026 LVM Weekly Power Outlook (Luzon Annex 1)"`). | Provenance audit trail |

---

### 2.7 Power Plant Master Registry
- **File:** `cleaned_datasets/luzon_power_plant_registry.csv`
- **Record Count:** 38 rows $\times$ 22 columns
- **Temporal Vintage:** As of December 2024
- **Primary Source:** DOE EPIMB List of Existing Power Plants & ERC Certificate of Compliance Filings

| Column Name | Data Type | Unit / Format | Description & Valid Range | Provenance / Role |
| :--- | :--- | :--- | :--- | :--- |
| `plant_id` | String | `PLANT-XXX` | Unique system identifier for power plant station (`PLANT-001` to `PLANT-038`). | Relational primary key |
| `plant_name` | String | Text | Full legal and commercial name of generating plant (e.g., `"Sual Coal-Fired Thermal Power Station"`). | Asset identification |
| `generation_company`| String | Text | Commercial owner or operating parent holding (e.g., `"San Miguel Global Power"`, `"Aboitiz Power"`). | Corporate asset grouping |
| `plant_operator` | String | Text | Operating concessionaire or entity. | Operational metadata |
| `province` | String | Text | Host province within Luzon (e.g., `"Pangasinan"`, `"Bataan"`, `"Batangas"`). | Provincial asset mapping |
| `region` | String | Text | Administrative region within Luzon (e.g., `"Region I"`, `"Region III"`, `"Region IV-A"`). | Regional aggregation |
| `municipality` | String | Text | Host municipality or city. | Local geographic tracking |
| `latitude` | Float | Decimal Degrees | Validated geographic latitude. Luzon bounding box: $12.0^\circ\text{N} \le \text{lat} \le 19.0^\circ\text{N}$. | GIS cartography |
| `longitude` | Float | Decimal Degrees | Validated geographic longitude. Luzon bounding box: $119.5^\circ\text{E} \le \text{lon} \le 124.5^\circ\text{E}$. | GIS cartography |
| `fuel_type` | Categorical | Text | Detailed primary fuel source (e.g., `"Imported Bituminous Coal"`, `"Liquefied Natural Gas (LNG)"`, `"Geothermal Steam"`). | Fuel diversity mapping |
| `dependable_capacity_mw`| Float | Megawatts (MW) | Dependable net generation capacity certified by ERC. Range: 6.8 to 1,280.0 MW. | Unit dispatch rating |
| `installed_capacity_mw`| Float | Megawatts (MW) | Manufacturer nameplate rating. Range: 6.8 to 1,336.0 MW. | Asset nameplate rating |
| `grid_connection` | Categorical | Text | `"On-Grid"` (36 plants) or `"Off-Grid"` (2 missionary plants in Mindoro/Palawan). | Grid connectivity status |

---

### 2.8 PAGASA Climatological Standard Normals
- **File:** `cleaned_datasets/luzon_weather_monthly_normals_pagasa.csv`
- **Record Count:** 72 rows $\times$ 17 columns (6 Synoptic Stations $\times$ 12 Months)
- **Temporal Baseline:** 1991–2020 (30-Year Decadal Standard Normals)
- **Primary Source:** DOST-PAGASA Climatology and Agrometeorology Division (CAD)

| Column Name | Data Type | Unit / Format | Description & Valid Range | Provenance / Role |
| :--- | :--- | :--- | :--- | :--- |
| `Station` | String | Text | Synoptic weather station name: `"Science Garden (QC)"`, `"Clark (Pampanga)"`, `"Subic Bay (Zambales)"`, `"Sangley Point (Cavite)"`, `"Infanta (Quezon)"`, `"Legazpi (Albay)"`. | Meteorological station ID |
| `Province` | String | Text | Host province (`"Metro Manila"`, `"Pampanga"`, `"Zambales"`, `"Cavite"`, `"Quezon"`, `"Albay"`). | Geographic alignment |
| `Region` | String | Text | Administrative region (`"NCR"`, `"Region III"`, `"Region IV-A"`, `"Region V"`). | Regional weather profiling |
| `Month` | Integer | `1` to `12` | Calendar month index. | Seasonal profiling |
| `Month_Name` | String | Text | Full month name (`"January"` to `"December"`). | Display label |
| `Mean_Temp_C` | Float | Celsius (°C) | 30-year monthly mean surface air temperature. Range: 25.8°C to 29.8°C. | Climatological baseline |
| `Max_Temp_C` | Float | Celsius (°C) | 30-year average daily maximum temperature. Range: 30.6°C to 34.6°C. | Peak temperature modeling |
| `Min_Temp_C` | Float | Celsius (°C) | 30-year average daily minimum temperature. Range: 21.4°C to 25.1°C. | Diurnal amplitude derivation |
| `Relative_Humidity_Pct`| Float | Percentage (%) | 30-year monthly average relative humidity. Range: 68.0% to 85.0%. | Rothfusz Heat Index input |
| `Rainfall_mm` | Float | Millimeters (mm) | 30-year monthly cumulative precipitation. Range: 8.4 mm to 522.4 mm. | Hydro/monsoon seasonality |

---

## 3. Operational Relational Templates (Empty Intake Schemas)

To maintain strict scientific integrity and prevent unverified data from contaminating the analytical engines, KISLAP defines six standardized relational schemas with zero data rows. These templates serve as intake contracts for future utility data integration:

1. `luzon_power_interruptions.csv` (13 columns): Designed for distribution utility feeder-level interruption logs. Columns: `Event_ID`, `Start_DateTime`, `End_DateTime`, `Duration_Minutes`, `Province`, `Municipality`, `Region`, `Distribution_Utility`, `Affected_Customers`, `Interruption_Cause`, `Interruption_Class`, `Feeder_ID`, `Substation`.
2. `luzon_current_brownout_reports.csv` (25 columns): Standardized intake for active distribution utility outage bulletins. Columns: `report_id`, `source_id`, `source_name`, `source_url`, `report_timestamp`, `last_updated`, `start_datetime`, `end_datetime`, `region`, `province`, `municipality`, `barangay`, `affected_feeders`, `affected_customers`, `interruption_status`, `interruption_type`, `cause_category`, `cause_description`, `estimated_restoration`, `severity_level`, `is_verified`, `verification_source`, `is_sample_record`, `remarks`, `data_status`.
3. `luzon_daily_power_generation.csv` (17 columns): Designed for WESM metered daily energy generation files. Columns: `record_id`, `date`, `plant_id`, `plant_name`, `generation_company`, `province`, `technology`, `actual_generation_mwh`, `average_generation_mw`, `peak_generation_mw`, `available_capacity_mw`, `dependable_capacity_mw`, `capacity_factor_pct`, `operating_status`, `data_source`, `is_sample_record`, `notes`.
4. `luzon_weather_observations.csv` (20 columns): Schema for synoptic surface weather observations. Columns: `observation_id`, `observation_datetime`, `station_id`, `station_name`, `province`, `municipality`, `latitude`, `longitude`, `temperature_c`, `relative_humidity_percent`, `rainfall_mm`, `wind_speed_kph`, `wind_direction`, `heat_index_c`, `weather_condition`, `is_verified`, `is_sample_record`, `source_name`, `source_url`, `data_status`.
5. `luzon_weather_forecasts.csv` (19 columns): Schema for numerical weather predictions. Columns: `forecast_id`, `forecast_issue_datetime`, `forecast_datetime`, `station_id`, `station_name`, `province`, `municipality`, `latitude`, `longitude`, `forecast_temperature_c`, `forecast_humidity_percent`, `forecast_heat_index_c`, `forecast_rainfall_mm`, `forecast_weather_condition`, `is_verified`, `is_sample_record`, `source_name`, `source_url`, `data_status`.
6. `luzon_external_factors_template.csv` (19 columns): Standardized schema for coincident multi-variable plant and grid stress events.

---

## 4. Dynamically Derived Analytical Variables

These variables are calculated at runtime by KISLAP analytical engines:

| Variable Name | Producing Module | Unit | Mathematical Formula / Derivation | Operational Interpretation |
| :--- | :--- | :--- | :--- | :--- |
| `Operating_Reserve_MW` | `supply_demand.py`<br>`alert_engine.py` | MW | $OR = \text{Capacity}_{\text{dependable}} - \text{Demand}$ | Net surplus generating capability available to absorb sudden unit trips. |
| `Reserve_Margin_Pct` | `supply_demand.py`<br>`alert_engine.py` | % | $RM\% = \left(\frac{\text{Capacity}_{\text{dependable}} - \text{Demand}}{\text{Demand}}\right) \times 100$ | Relative margin of dependable capacity above peak load. Target benchmark $\ge 15.0\%$. |
| `Regulating_Reserve_MW` | `alert_engine.py` | MW | $RR = 0.04 \times \text{Demand}$ | Spinning reserve required for continuous sub-minute frequency regulation. |
| `Contingency_Reserve_MW` | `alert_engine.py` | MW | $CR = 668.0\text{ MW}$ | Reserve allocated to immediately replace the single largest synchronized unit in Luzon. |
| `Required_Reserve_MW` | `alert_engine.py` | MW | $ReqR = CR + RR = 668.0 + (0.04 \times \text{Demand})$ | Statutory reserve threshold below which a Yellow Alert is triggered. |
| `Alert_Status` | `alert_engine.py` | Category | `NORMAL` if $OR \ge CR$; `YELLOW ALERT` if $0 < OR < CR$; `RED ALERT` if $OR \le 0$. | Operational grid security alert classification. |
| `Heat_Index_C` | `weather_intelligence.py` | °C | Rothfusz polynomial regression based on ambient dry-bulb temperature and relative humidity. | Apparent temperature index determining space cooling demand intensity. |
| `Cooling_Degree_Hours` | `weather_intelligence.py`<br>`demand_forecasting.py` | °C-hr | $CDH = \max(0, T - 24.0^\circ\text{C})$ | Thermal load driver above the tropical comfort threshold (24.0°C). |
| `Forecast_Demand_MW` | `demand_forecasting.py` | MW | Point prediction generated by candidate models (Adaptive Hybrid, Harmonic OLS, Seasonal Naive, Holt-Winters). | Expected integrated hourly grid load. |
| `Prediction_Interval_95` | `demand_forecasting.py` | MW | $\hat{y}_t \pm 1.96 \cdot \sigma_e \sqrt{1 + h/H}$ | 95% statistical confidence bounds around the point forecast. |
| `Composite_Risk_Index` | `integrated_risk_engine.py` | 0–100 | Weighted synthesis of supply adequacy, peak stress, heat derating, plant outages, and transmission losses. | System-wide shortage and interruption risk score. |
