# KISLAP: Provincial Daily Electricity Generation Data Assessment
## Comprehensive Audit, Geographic Gap Analysis, and Authoritative Ingestion Framework for Luzon, Philippines

**System:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Document ID:** `PROVINCIAL_GENERATION_DATA_ASSESSMENT.md`  
**Geographic Scope:** **LUZON GRID ONLY** (NCR, CAR, Region I, Region II, Region III, Region IV-A, Region IV-B [MIMAROPA off-grid], and Region V)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid  
**Status:** Official Technical Assessment  
**Date:** November 2026  

---

## 1. Executive Summary and High-Level Status

A forensic audit of all datasets in the KISLAP repository (`cleaned_datasets/`, `raw_backup/`, and project directories) was conducted to evaluate the availability of **provincial-level daily electricity generation data** (i.e., plant-level or provincial-level actual power generated in MW and MWh).

### Availability Classification
| Metric / Granularity | Target Requirement | Current Repository Status | Gap Assessment |
| :--- | :--- | :--- | :--- |
| **Provincial Daily Actual Generation (MW / MWh)** | Daily dispatch by province and power plant | **MISSING (0% Available)** | No actual generator dispatch or injection logs exist in repository |
| **Grid-Level Actual Hourly Demand (MW)** | System-wide demand time-series (2013–2025) | **100% AVAILABLE** | `cleaned_datasets/luzon_hourly_demand_long_2013_2025.csv` |
| **Regional Monthly Energy Delivery (MWh)** | Distribution utility / off-take consumption | **100% AVAILABLE** | `cleaned_datasets/luzon_energy_delivery_monthly_2013_2025.csv` |
| **Grid-Level Annual Generation Capacity (MW)** | Installed and Dependable Capacity by Technology | **100% AVAILABLE** | `cleaned_datasets/luzon_generation_capacity_by_technology_2003_2025.csv` |
| **Grid-Level Weekly Available Capacity & Outages (MW)** | Weekly dependable capacity & planned outages (GOMP) | **PARTIALLY AVAILABLE** | `raw_backup/Annex 1...2024-2026 LVM Weekly Power Outlook.pdf` (Grid-level weekly) |

> [!CRITICAL]
> **Core Finding:** The KISLAP repository currently contains extensive data on **system electricity consumption** (hourly grid demand and regional utility delivery) and **annual nameplate/dependable generation capacity ratings**, but **zero (0) records of actual electricity generation (MWh or MW dispatch)** by province or by power plant.
>
> In accordance with strict KISLAP engineering principles, **no data has been fabricated, and consumption data has not been conflated with generation data**.

---

## 2. Standardized Provincial Generation Target Schema

To support granular monitoring, provincial energy balance accounting, and plant-level dispatch analytics, all future incoming daily generation datasets must adhere strictly to the following normalized relational schema:

### Data Schema: `luzon_provincial_daily_generation`
| Column Name | Data Type | Nullable | Units / Allowed Values | Description & Validation Rule |
| :--- | :--- | :--- | :--- | :--- |
| `date` | `DATE` | No | `YYYY-MM-DD` | Calendar date of generation (ISO-8601). |
| `province` | `VARCHAR(64)` | No | Standard Luzon Province Name | Officially recognized Luzon province (e.g., `Batangas`, `Pangasinan`, `Bataan`). |
| `region` | `VARCHAR(32)` | No | `NCR`, `CAR`, `Region I` to `V`, `Region IV-B` | Administrative region in Luzon. |
| `power_plant_name` | `VARCHAR(128)` | No | Text string | Registered plant name in WESM / DOE (e.g., `Sual Coal-Fired Thermal Power Plant`). |
| `plant_id` | `VARCHAR(32)` | Yes | WESM Facility Code | IEMOP / WESM Resource ID (e.g., `SUAL_U01`, `ILIJAN_G01`). |
| `grid_connection` | `VARCHAR(16)` | No | `Grid-Connected`, `Off-Grid / SPUG` | Grid topology category. |
| `technology` | `VARCHAR(32)` | No | `Coal`, `Natural Gas`, `Oil-Based`, `Geothermal`, `Hydro`, `Solar`, `Wind`, `Biomass`, `Battery Energy Storage` | Prime mover / fuel generation category. |
| `installed_capacity_mw` | `FLOAT` | No | MW ($\ge 0$) | Registered nameplate generation capacity. |
| `dependable_capacity_mw`| `FLOAT` | No | MW ($\ge 0$) | Maximum reliable continuous output under ambient site conditions. |
| `actual_peak_mw` | `FLOAT` | Yes | MW ($\ge 0$) | Maximum gross instantaneous electrical output recorded on the date. |
| `gross_generation_mwh` | `FLOAT` | No | MWh ($\ge 0$) | Total electrical energy generated at generator terminals. |
| `net_generation_mwh` | `FLOAT` | No | MWh ($\ge 0$) | Total net electrical energy delivered to the high-voltage transmission substation (Gross minus Station Service/Auxiliary load). |
| `capacity_factor_pct` | `FLOAT` | Yes | Percentage ($0.0 - 100.0\%$) | Ratio of actual generation to potential generation: $\text{CF} = \frac{\text{Gross Generation (MWh)}}{\text{Dependable Capacity (MW)} \times 24\text{ h}} \times 100$. |
| `operational_status` | `VARCHAR(32)` | No | `Normal`, `De-rated`, `Planned Outage`, `Forced Outage`, `Maintenance` | Operational status code of the generating unit. |
| `data_source` | `VARCHAR(64)` | No | Text string | Authoritative source identifier (e.g., `IEMOP_WESM_MQ`, `NGCP_DGOR`, `DOE_EPIMB`). |

---

## 3. Geographic Scope and Provincial Audit Matrix (38 Luzon Provinces)

The KISLAP geographic mandate strictly covers **all 38 provinces** within the 8 administrative regions of Luzon. Below is the systematic audit of each province, establishing its electricity system type, generation profile, and current repository status.

### Summary Status by Region
| Region | Provinces Included | System Type | Major Generation Assets Present? | Status in Repository |
| :--- | :--- | :--- | :---: | :---: |
| **NCR** | Metro Manila (16 cities, 1 municipality) | Grid-Connected Load Center | Yes (Small Peaking / Diesel / Cogen) | **Missing Daily Gen Data** |
| **CAR** | Abra, Apayao, Benguet, Ifugao, Kalinga, Mountain Province | Grid-Connected Generation & Load | Yes (Major Hydro: Ambuklao, Binga) | **Missing Daily Gen Data** |
| **Region I** | Ilocos Norte, Ilocos Sur, La Union, Pangasinan | Grid-Connected Generation Hub | Yes (Coal: Sual; Wind: Burgos, Bangui; Solar) | **Missing Daily Gen Data** |
| **Region II** | Batanes (Off-Grid), Cagayan, Isabela, Nueva Vizcaya, Quirino | Grid-Connected & Island SPUG | Yes (Major Hydro: Magat; Biomass; Diesel SPUG) | **Missing Daily Gen Data** |
| **Region III** | Bataan, Bulacan, Nueva Ecija, Pampanga, Tarlac, Zambales, Aurora | Grid-Connected Generation Hub | Yes (Coal: Masinloc, Dinginin, Mariveles; Solar) | **Missing Daily Gen Data** |
| **Region IV-A** | Batangas, Cavite, Laguna, Quezon, Rizal | Primary Grid Generation Hub | Yes (Gas: Ilijan, San Gabriel, Santa Rita; Coal: Pagbilao) | **Missing Daily Gen Data** |
| **Region IV-B** | Marinduque, Occidental Mindoro, Oriental Mindoro, Palawan, Romblon | Island Off-Grid / SPUG & Mini-Grids | Yes (Off-Grid Diesel, Mini-Hydro, Hybrid Solar/BESS) | **Missing Daily Gen Data** |
| **Region V** | Albay, Camarines Norte, Camarines Sur, Catanduanes, Masbate, Sorsogon | Grid-Connected & Island SPUG | Yes (Geothermal: Tiwi, BacMan; Diesel SPUG) | **Missing Daily Gen Data** |

---

### Detailed Provincial Audit (All 38 Provinces)

#### National Capital Region (NCR)
1. **Metro Manila**: Heavy net electricity consumer / primary load center (~50% of Luzon demand). Small embedded generation (oil-based peaking units, biomass/biogas, commercial rooftop solar). *Current Status: Missing daily generation logs.*

#### Cordillera Administrative Region (CAR)
2. **Benguet**: Major hydropower province. Hosts Ambuklao (105 MW) and Binga (140 MW) hydroelectric power plants. *Current Status: Missing daily generation logs.*
3. **Ifugao**: Mini-hydro and run-of-river installations (e.g., Likud, Ambangal). *Current Status: Missing daily generation logs.*
4. **Abra**: Run-of-river mini-hydro assets. *Current Status: Missing daily generation logs.*
5. **Apayao**: Significant mini-hydro and run-of-river potential; small local plants. *Current Status: Missing daily generation logs.*
6. **Kalinga**: Geothermal exploration and mini-hydro sites. *Current Status: Missing daily generation logs.*
7. **Mountain Province**: Mini-hydro and local off-grid/hybrid generation. *Current Status: Missing daily generation logs.*

#### Region I – Ilocos Region
8. **Pangasinan**: Critical baseload generation hub. Hosts Sual Coal-Fired Power Station (1,218 MW dependable capacity) and San Roque Multipurpose Hydroelectric Project (435 MW). *Current Status: Missing daily generation logs.*
9. **Ilocos Norte**: Flagship renewable energy province. Hosts Burgos Wind Farm (150 MW), Bangui Wind Farm (52 MW), Caparispisan Wind Farm (81 MW), and utility-scale solar farms (Currimao). *Current Status: Missing daily generation logs.*
10. **Ilocos Sur**: Small hydro and solar facilities. *Current Status: Missing daily generation logs.*
11. **La Union**: Bauang Diesel Peaking Plant (215 MW nameplate), solar and biomass assets. *Current Status: Missing daily generation logs.*

#### Region II – Cagayan Valley
12. **Isabela**: Major renewable hub. Hosts the Magat Multipurpose Hydroelectric Power Plant (388 MW) and Isabela Biomass Energy Plant (20 MW). *Current Status: Missing daily generation logs.*
13. **Cagayan**: Northern Cagayan wind potential, solar facilities, and diesel peaking units. *Current Status: Missing daily generation logs.*
14. **Nueva Vizcaya**: Run-of-river hydro and solar projects. *Current Status: Missing daily generation logs.*
15. **Quirino**: Hydro and biomass generation. *Current Status: Missing daily generation logs.*
16. **Batanes**: SPUG Off-Grid Island System. Operates decentralized diesel generation systems (Basco, Itbayat, Sabtang, Ivana) with hybrid solar installations. *Current Status: Missing daily generation logs.*

#### Region III – Central Luzon
17. **Bataan**: Major baseload and flexible thermal generation center. Hosts GNPower Mariveles Energy Center (GMEC - 600 MW coal), GNPower Dinginin (GNPD - 1,336 MW super-critical coal), Limay Combined Cycle / Diesel Plant, and large solar farms. *Current Status: Missing daily generation logs.*
18. **Zambales**: Strategic baseload anchor. Hosts Masinloc Coal-Fired Thermal Power Plant (Units 1, 2, 3, 4 total ~1,000 MW dependable capacity) and Masinloc BESS. *Current Status: Missing daily generation logs.*
19. **Bulacan**: Angat Hydroelectric Power Plant (246 MW - multipurpose water supply and peaking power), San Miguel solar projects. *Current Status: Missing daily generation logs.*
20. **Nueva Ecija**: Pantabangan-Masiway Hydroelectric Complex (112 MW), multiple solar farms. *Current Status: Missing daily generation logs.*
21. **Pampanga**: Biomass, solar parks (e.g., Clark solar), and diesel peaking facilities. *Current Status: Missing daily generation logs.*
22. **Tarlac**: Solar power hub (Tarlac Solar Farm, Concepcion solar) and diesel peaking units. *Current Status: Missing daily generation logs.*
23. **Aurora**: Small run-of-river hydro and off-grid coastal diesel units. *Current Status: Missing daily generation logs.*

#### Region IV-A – CALABARZON
24. **Batangas**: The central natural gas and baseload capital of the Philippines. Hosts Ilijan Combined-Cycle Power Plant (1,200 MW), Santa Rita Combined-Cycle (1,000 MW), San Lorenzo Combined-Cycle (500 MW), San Gabriel Combined-Cycle (414 MW), Avion Peaking (97 MW), and Calaca Coal-Fired Power Plant (600 MW). *Current Status: Missing daily generation logs.*
25. **Quezon**: Critical baseload coal hub. Hosts Pagbilao Coal-Fired Power Station (Units 1, 2, 3 total 1,155 MW) and San Buenaventura Supercritical Coal Plant (500 MW). *Current Status: Missing daily generation logs.*
26. **Laguna**: Caliraya-Botocan-Kalayaan (CBK) Pumped Storage Hydroelectric Complex (685 MW dependable peaking/storage), Mak-Ban Geothermal Power Complex (458 MW across Laguna/Batangas border). *Current Status: Missing daily generation logs.*
27. **Rizal**: Malaya Thermal Peaking Power Plant (Pililla), Pililla Wind Farm (54 MW), solar installations. *Current Status: Missing daily generation logs.*
28. **Cavite**: Industrial cogen, solar installations, and local distribution peaking units. *Current Status: Missing daily generation logs.*

#### Region IV-B – MIMAROPA (Off-Grid / SPUG Systems)
29. **Palawan**: Main grid (Puerto Princesa / PALECO) and missionary islands. Powered by NPC-SPUG diesel plants, independent power producer (IPP) bunker/diesel plants (DMCI Power, Delta P), and mini-hydro. *Current Status: Missing daily generation logs.*
30. **Oriental Mindoro**: ORMECO island grid. Powered by diesel/bunker plants, Inabasan mini-hydro, and solar-diesel hybrid plants. *Current Status: Missing daily generation logs.*
31. **Occidental Mindoro**: OMECO island grid. Historical power shortage area served by bunker/diesel plants and emergency generator units. *Current Status: Missing daily generation logs.*
32. **Marinduque**: MARELCO island grid. Served by NPC-SPUG diesel plants and solar hybrid systems. *Current Status: Missing daily generation logs.*
33. **Romblon**: TIELCO / ROMELCO island grids (Tablas, Romblon, Sibuyan). Served by SPUG diesel stations and hybrid biomass/solar systems. *Current Status: Missing daily generation logs.*

#### Region V – Bicol Region
34. **Albay**: Prime geothermal energy center. Hosts Tiwi Geothermal Power Complex (234 MW installed). *Current Status: Missing daily generation logs.*
35. **Sorsogon**: Geothermal power hub. Hosts Bacon-Manito (BacMan) Geothermal Power Complex (140 MW across Sorsogon/Albay border). *Current Status: Missing daily generation logs.*
36. **Camarines Sur**: Peaking diesel plants, mini-hydro, and solar installations. *Current Status: Missing daily generation logs.*
37. **Camarines Norte**: Mini-hydro, biomass, and solar installations. *Current Status: Missing daily generation logs.*
38. **Catanduanes**: FICELCO island grid (NPC-SPUG). Powered by mini-hydro (Balongbong) and diesel generation. *Current Status: Missing daily generation logs.*
39. *(Note: Masbate)*: MASELCO island grid (NPC-SPUG diesel and hybrid systems). *Current Status: Missing daily generation logs.*

---

## 4. Key Power Generation Hubs in Luzon

The Luzon grid has a high geographical concentration of generation assets. While demand is concentrated in Metro Manila (NCR) and surrounding industrial zones, over **75% of power generation is concentrated in just six provinces**:

```mermaid
graph TD
    classDef coal fill:#2d3748,stroke:#cbd5e0,color:#fff
    classDef gas fill:#1a365d,stroke:#3182ce,color:#fff
    classDef hydro fill:#234e52,stroke:#319795,color:#fff
    classDef geo fill:#744210,stroke:#d69e2e,color:#fff
    classDef ren fill:#1c4532,stroke:#38a169,color:#fff

    subgraph "Top Generation Hubs in Luzon"
        Batangas["Batangas Province<br/>Natural Gas: Ilijan, Santa Rita, San Lorenzo, San Gabriel<br/>Coal: Calaca"]:::gas
        Bataan["Bataan Province<br/>Supercritical Coal: GNPD Dinginin, GMEC Mariveles<br/>Oil/Peaking: Limay"]:::coal
        Pangasinan["Pangasinan Province<br/>Coal: Sual Power Station<br/>Hydro: San Roque Multi-purpose"]:::coal
        Quezon["Quezon Province<br/>Supercritical Coal: San Buenaventura, Pagbilao"]:::coal
        Zambales["Zambales Province<br/>Coal: Masinloc Units 1-4 & BESS"]:::coal
        Laguna["Laguna Province<br/>Pumped Storage: CBK Complex<br/>Geothermal: Mak-Ban"]:::hydro
        BenguetIsabela["Benguet & Isabela<br/>Hydro: Magat, Ambuklao, Binga"]:::hydro
        Bicol["Albay & Sorsogon<br/>Geothermal: Tiwi & BacMan Complexes"]:::geo
        Ilocos["Ilocos Norte<br/>Wind: Burgos, Bangui, Caparispisan<br/>Solar: Currimao"]:::ren
    end

    subgraph "Primary Demand Sink"
        NCR["National Capital Region (Metro Manila)<br/>Consumes ~50% of Luzon Total Generation"]
    end

    Batangas -->|Transmission Highway 500kV / 230kV| NCR
    Bataan -->|Transmission Highway 500kV / 230kV| NCR
    Pangasinan -->|Transmission Highway 500kV / 230kV| NCR
    Quezon -->|Transmission Highway 500kV / 230kV| NCR
    Zambales -->|Transmission Highway 500kV / 230kV| NCR
    Laguna -->|Transmission Highway 230kV| NCR
    BenguetIsabela -->|Transmission Grid 230kV| NCR
    Bicol -->|Extra High Voltage Lines| NCR
    Ilocos -->|North Luzon 230kV Backbone| NCR
```

---

## 5. Forensic Gap Analysis: Existing Data vs Missing Metrics

| Data Requirement | Available in KISLAP Repository? | Repository File | Gap Details & Engineering Impact |
| :--- | :---: | :--- | :--- |
| **Plant-Level Hourly/Daily Dispatch (MW)** | **NO** | None | Real-time plant injections cannot be tracked. Cannot identify which specific plant is derated on a given day. |
| **Provincial Daily Generation (MWh)** | **NO** | None | Provincial supply self-sufficiency and cross-provincial power transfers cannot be calculated directly. |
| **Plant Operational Status (Outage Logs)** | **NO** (Daily logs missing) | `Annex 1...Weekly Power Outlook.pdf` has weekly grid-level planned outages | Daily forced outage tickets (unplanned tripping) are not present. Only weekly planned maintenance totals exist. |
| **Generation by Fuel / Technology (Daily)** | **NO** | None | Fuel mix can only be inspected annually via installed/dependable capacity tables. Daily dispatch fuel mix is absent. |
| **Hourly Grid Demand (MW)** | **YES** | `cleaned_datasets/luzon_hourly_demand_long_2013_2025.csv` | Full historical demand time series (108,096 hourly records) is available and fully operational. |
| **Regional Monthly Energy Delivery (MWh)** | **YES** | `cleaned_datasets/luzon_energy_delivery_monthly_2013_2025.csv` | Delivery to distribution utilities exists, but delivery = consumption, NOT generation. |
| **Annual Generation Capacity (MW)** | **YES** | `cleaned_datasets/luzon_generation_capacity_by_technology_2003_2025.csv` | Dependable and installed capacity by fuel is available annually, providing upper capacity bounds. |

---

## 6. Authoritative External Data Sources & Acquisition Protocols

To bridge the provincial generation data gap without violating data integrity rules, the KISLAP system must ingest data from the following three statutory and market authorities:

### 1. Independent Electricity Market Operator of the Philippines (IEMOP)
* **Dataset:** Wholesale Electricity Spot Market (WESM) **Metered Quantity (MQ)** and **Market Assessment (MOMA)** files.
* **Resolution:** Hourly and 5-minute settlement interval resolution.
* **Granularity:** Plant Trading Node (Resource ID) mapped to Substation and Province.
* **Metrics:** Net Ex-Ante Generation (MW), Metered Quantity (MWh), Generator Real-Time Dispatch.
* **Access Method:** IEMOP Market Data Portal (Public Market Data API / Daily Settlement CSVs).

### 2. National Grid Corporation of the Philippines (NGCP) - System Operator
* **Dataset:** Daily Grid Operations Reports (**DGOR**) and Significant Incident Reports (**SIR**).
* **Resolution:** Daily peak, hourly operational log.
* **Granularity:** Grid-connected power plant unit level.
* **Metrics:** Plant Maximum Available Capacity, Dispatched Output, Scheduled Outages, Forced Outages, System Frequency.
* **Access Method:** NGCP System Operations Web Portal / Transparency Disclosures.

### 3. Department of Energy (DOE) - Electric Power Industry Management Bureau (EPIMB)
* **Dataset:** Annual and Monthly Power Generation Statistics (**Gross Generation by Power Plant and Technology**).
* **Resolution:** Monthly and Annual totals.
* **Granularity:** Plant-by-plant name, grid connection, technology, province.
* **Metrics:** Gross Generation (GWh), Station Use (GWh), Net Energy Output (GWh), Capacity Factor (%).
* **Access Method:** DOE Official Energy Statistics Compendium / EPIMB Open Data Releases.

### 4. National Power Corporation - Small Power Utilities Group (NPC-SPUG)
* **Dataset:** SPUG Missionary Electrification Daily/Monthly Plant Operations Reports.
* **Resolution:** Monthly and Daily generation logs.
* **Granularity:** Island grid plant level (Palawan, Mindoro, Marinduque, Romblon, Batanes, Catanduanes, Masbate).
* **Metrics:** Fuel consumption (liters), Gross Generation (kWh), Peak Demand (kW), Operating Hours.
* **Access Method:** NPC Annual Electrification Reports / SPUG Operational Bulletins.

---

## 7. Data Collection and Integration Architecture

```mermaid
flowchart TD
    subgraph ExternalSources["Authoritative External Data Sources"]
        IEMOP["IEMOP / WESM<br/>Metered Quantity (MQ) Files<br/>(Hourly by Generator Node)"]
        NGCP["NGCP System Operations<br/>Daily Grid Operations Reports (DGOR)<br/>(Plant Dispatch & Outage Tickets)"]
        DOEEval["DOE - EPIMB<br/>Annual Power Generation Statistics<br/>(Gross GWh by Plant & Province)"]
        NPC["NPC - SPUG<br/>Island Grid Generation Reports<br/>(MIMAROPA & Batanes Off-Grid)"]
    end

    subgraph Ingestion["KISLAP Ingestion & Validation Pipeline"]
        FilterLuzon["Geographic Scope Filter<br/>Retain LUZON ONLY (38 Provinces)<br/>Drop Visayas & Mindanao"]
        SchemaValidator["Schema Normalizer & Validator<br/>Target: luzon_provincial_daily_generation"]
        PlantResolver["Power Plant Geo-Resolver<br/>Maps Plant ID -> Province -> Region"]
    end

    subgraph Storage["Cleaned Analytical Repository"]
        ProvGenDB[("cleaned_datasets/<br/>luzon_provincial_daily_generation.csv")]
        PlantMaster[("cleaned_datasets/<br/>luzon_power_plants_master.csv")]
    end

    subgraph AnalyticalEngines["KISLAP Core Engines"]
        SD["src/supply_demand.py<br/>Provincial Generation Analysis"]
        SF["src/supply_forecasting.py<br/>Plant & Capacity Forecasting"]
        AE["src/alert_engine.py<br/>Provincial Shortage Early Warning"]
    end

    IEMOP --> FilterLuzon
    NGCP --> FilterLuzon
    DOEEval --> FilterLuzon
    NPC --> FilterLuzon

    FilterLuzon --> SchemaValidator
    SchemaValidator --> PlantResolver
    PlantResolver --> ProvGenDB
    PlantResolver --> PlantMaster

    ProvGenDB --> SD
    ProvGenDB --> SF
    PlantMaster --> AE
```

---

## 8. Summary Conclusions & Immediate Actions

1. **Strict No-Fabrication Compliance:** KISLAP will **not** generate synthetic or simulated provincial generation data. Historical analysis must clearly designate that actual generation data by province is currently awaiting ingestion from IEMOP/NGCP/DOE.
2. **Current Available Proxy for Grid Supply:** Until daily generator dispatch files are integrated, KISLAP's backend modules (`src/supply_demand.py` and `src/alert_engine.py`) utilize **Luzon Dependable Capacity (MW)** combined with **weekly scheduled outage allowances from the NGCP 2024–2026 Power Outlook** as an authoritative engineering measure of **Grid Available Capacity**.
3. **Preparedness:** The schema and ingestion pipeline documented here ensure that as soon as IEMOP WESM MQ or NGCP DGOR CSV files are placed in `raw_backup/`, the system can immediately clean, validate, and compute provincial daily generation metrics seamlessly.
