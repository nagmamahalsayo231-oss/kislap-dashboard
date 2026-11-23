# KISLAP PROVINCIAL ELECTRICITY MONITORING & SUB-NATIONAL GRID ANALYTICS
**Comprehensive Operational & Methodological Documentation**

*Document Reference:* `PROVINCIAL_MONITORING_DOCUMENTATION.md`  
*Project:* KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
*Geographic Scope:* **Strictly LUZON ONLY**  
*Administrative Jurisdiction Audit:* **38 Actual Luzon Provinces + 1 Special Administrative Region (Metro Manila / NCR)** (Total: 39 Sub-National Jurisdictions).  
*Exclusions:* Visayas and Mindanao are strictly excluded.  
*Scientific Governance Standard:* KISLAP Anti-Fabrication Protocol & ERC Resolution No. 12 (Series of 2020).  
*Revision Date:* November 2026 (Step 12.6 Scientific Integrity Audit)

---

## 1. System Overview & Module Architecture

The **Provincial Electricity Monitoring** module (Page 12 of the KISLAP dashboard) provides an empirical, scientifically audited lens into sub-national electricity infrastructure across Luzon. While high-level national and grid-wide statistics often obscure local generation realities, sub-national electricity monitoring must remain physically realistic and methodologically defensible.

```mermaid
flowchart TD
    subgraph Data_Inputs["Official Data Sources"]
        DOE["DOE EPIMB Capacity Portfolio<br/>(38 Commercial Records, 16,039.8 MW Dep)"]
        TransCo["TransCo Regional Substation Off-Take<br/>(8 Administrative Regions, 2013-2025)"]
        PAGASA["PAGASA Synoptic Weather Normals<br/>(6 Stations, 30-Year Climatology)"]
        ERC["ERC PDC Distribution Utility Registry<br/>(Franchise Utilities & Off-Grid SPUG)"]
        IntLog["Historical Interruption Records<br/>(0 Verified Records in Repository)"]
    end

    subgraph Analytical_Engine["src/province_monitoring.py Engine"]
        Reg["39 Sub-National Entities Registry<br/>(38 Actual Provinces + 1 NCR)"]
        CapAgg["Capacity Aggregator<br/>(Installed vs Dependable vs Derated)"]
        DelivMap["Regional Delivery Proxy Engine<br/>(Annual & Monthly Off-Take)"]
        WxMap["Climatological Normals Profiler<br/>(Mean/Max Temp, Rainfall, Heat Index)"]
        RiskEval["Exploratory Screening Engine<br/>(Qualitative Screening Tiers)"]
        RefusalProt["Formal Refusal Protocol<br/>(Zero Blackout Probability Fabrication)"]
        CompAudit["Data Completeness Matrix Engine<br/>(39 Jurisdictions x 9 Indicators)"]
    end

    subgraph Dashboard_UI["Page 12 Dashboard Interface (app.py)"]
        Tab1["Tab 1: Single Province Operations Deep-Dive"]
        Tab2["Tab 2: Side-by-Side Multi-Province Comparison Deck"]
        Tab3["Tab 3: Provincial Data Availability Matrix & Analytics"]
        Tab4["Tab 4: Interactive Luzon Geographic Risk Map"]
    end

    DOE --> CapAgg
    TransCo --> DelivMap
    PAGASA --> WxMap
    ERC --> Reg
    IntLog --> RefusalProt

    Reg --> Analytical_Engine
    CapAgg --> Dashboard_UI
    DelivMap --> Dashboard_UI
    WxMap --> Dashboard_UI
    RiskEval --> Dashboard_UI
    RefusalProt --> Dashboard_UI
    CompAudit --> Dashboard_UI
```

---

## 2. Official Data Sources & Provenance

Every data point displayed in Page 12 is traceable to accredited government and regulatory publications:

1. **Power Generation & Plant Assets**:
   - *Source:* Department of Energy (DOE) Electric Power Industry Management Bureau (EPIMB) List of Existing Power Plants (Dec 2024 release) & Accredited GenCo Portfolios.
   - *File:* `cleaned_datasets/luzon_genco_capacity_portfolio.csv`
   - *Content:* 38 verified commercial records across Luzon, including GenCo ownership (San Miguel Global Power, Aboitiz Power, First Gen, ACEN, TeaM Energy, NPC-SPUG), fuel technology, connection type, nameplate installed capacity (MW), accredited dependable capacity (MW), municipality, and source documentation.
2. **Parent Regional Electricity Off-Take**:
   - *Source:* National Transmission Corporation (TransCo) Transmission Substation Energy Delivery Reports (2013–2025).
   - *File:* `cleaned_datasets/luzon_energy_delivery_monthly_2013_2025.csv` and `luzon_energy_delivery_annual_summary_2013_2025.csv`
   - *Content:* 1,716 monthly metered delivery records across the 8 Luzon administrative entities (NCR, CAR, Region I, Region II, Region III, Region IV-A, Region IV-B, Region V).
3. **Climatological Weather Normals**:
   - *Source:* Philippine Atmospheric, Geophysical and Astronomical Services Administration (PAGASA) Climatological Normals.
   - *File:* `cleaned_datasets/luzon_weather_monthly_normals_pagasa.csv`
   - *Content:* 72 monthly records from 6 primary synoptic meteorological stations: Science Garden (NCR), Baguio City (CAR), Clark/Sangley (Region III/IV-A), Ambulong Tanauan (Region IV-A), Legazpi City (Region V), and Tuguegarao City (Region II).
4. **Distribution Utility & Reliability Regulatory Standards**:
   - *Source:* Energy Regulatory Commission (ERC) Resolution No. 12, Series of 2020; Philippine Distribution Code (PDC).
   - *Content:* Distribution franchise mandates, SAIFI/SAIDI reliability reporting thresholds, and utility boundaries.

---

## 3. Administrative Geography Audit (38 Provinces + 1 NCR)

> [!IMPORTANT]
> **NCR vs. Province Distinction:**  
> Under Philippine administrative law (Republic Act No. 7160 / Local Government Code), Metro Manila is the **National Capital Region (NCR)**, a special metropolitan administrative region comprised of 16 highly urbanized cities and 1 municipality (Pateros). It is **not** a province.  
> Luzon contains **38 actual provinces** and **1 special administrative region (NCR)**, totaling **39 sub-national jurisdictions**.

| Administrative Region | Entity Type | Actual Province Count | Included Jurisdictions |
| :--- | :---: | :---: | :--- |
| **NCR** | Special Administrative Region | 0 provinces (1 Special Region) | Metro Manila (NCR) |
| **CAR** | Administrative Region | 6 provinces | Abra, Apayao, Benguet, Ifugao, Kalinga, Mountain Province |
| **Region I** | Administrative Region | 4 provinces | Ilocos Norte, Ilocos Sur, La Union, Pangasinan |
| **Region II** | Administrative Region | 5 provinces | Batanes *(SPUG Off-Grid)*, Cagayan, Isabela, Nueva Vizcaya, Quirino |
| **Region III** | Administrative Region | 7 provinces | Aurora, Bataan, Bulacan, Nueva Ecija, Pampanga, Tarlac, Zambales |
| **Region IV-A** | Administrative Region | 5 provinces | Batangas, Cavite, Laguna, Quezon, Rizal |
| **Region IV-B** | Administrative Region | 5 provinces | Marinduque *(SPUG)*, Occidental Mindoro *(SPUG)*, Oriental Mindoro *(SPUG)*, Palawan *(SPUG)*, Romblon *(SPUG)* |
| **Region V** | Administrative Region | 6 provinces | Albay, Camarines Norte, Camarines Sur, Catanduanes *(SPUG)*, Masbate *(SPUG)*, Sorsogon |
| **TOTAL** | **8 Jurisdictions** | **38 Provinces + 1 NCR** | **39 Sub-National Entities** |

---

## 4. Audited Power Plant Capacity Values (Zero Double-Counting)

All generation capacity values in KISLAP are traced to official **DOE EPIMB Existing Power Plants (December 2024)** and traceable regulatory filings. Cross-boundary facilities are assigned strictly to their registered host municipalities to eliminate double-counting:

### 4.1 Batangas (3,951.0 MW Dependable across 7 Verified Plants)
- **Ilijan CCGT**: 1,200.0 MW installed / 1,200.0 MW dependable (San Miguel Global Power). 500 kV grid-connected.
- **Santa Rita CCGT**: 1,000.0 MW installed / 1,000.0 MW dependable (First Gen Corporation). 230 kV grid-connected.
- **San Lorenzo CCGT**: 500.0 MW installed / 500.0 MW dependable (First Gen Corporation). 230 kV grid-connected.
- **San Gabriel CCGT**: 420.0 MW installed / 414.0 MW dependable (First Gen Corporation). 230 kV grid-connected.
- **Calaca Coal Plant**: 600.0 MW installed / 500.0 MW dependable (DMCI Power / SCPC). 230 kV grid-connected.
- **SLTEC Coal Plant**: 246.0 MW installed / 240.0 MW dependable (ACEN Corporation). 115 kV grid-connected.
- **Avion Peaking Gas**: 97.0 MW installed / 97.0 MW dependable (First Gen Corporation). 230 kV grid-connected.
- *Total Batangas Portfolio:* **4,063.0 MW installed / 3,951.0 MW dependable (7 verified commercial plants)**.
- *Mak-Ban Geothermal Resolution:* Mak-Ban's generation powerhouses are officially registered in Bay & Calauan, **Laguna**. Mak-Ban is assigned strictly to Laguna; unsupported 50/50 allocation assumptions are discarded.

### 4.2 Bataan (3,020.0 MW Dependable across 4 Verified Plants)
- **GNPower Dinginin Supercritical Coal**: 1,336.0 MW installed / 1,280.0 MW dependable (Aboitiz Power). 500 kV grid-connected.
- **GNPower Mariveles Subcritical Coal**: 652.0 MW installed / 600.0 MW dependable (Aboitiz Power). 230 kV grid-connected.
- **Mariveles CFB Coal Plant**: 600.0 MW installed / 600.0 MW dependable (San Miguel Global Power). 230 kV grid-connected.
- **Limay Combined Cycle Power Plant**: 600.0 MW installed / 540.0 MW dependable (San Miguel Global Power). 230 kV grid-connected.
- *Total:* **3,188.0 MW installed / 3,020.0 MW dependable (4 plants)**.

### 4.3 Pangasinan (1,629.0 MW Dependable across 2 Verified Plants)
- **Sual Coal-Fired Thermal Power Station**: 1,294.0 MW installed / 1,218.0 MW dependable (San Miguel Global Power). 500 kV grid-connected.
- **San Roque Multipurpose Hydro Project**: 435.0 MW installed / 411.0 MW dependable (San Roque Power Corp). 230 kV grid-connected.
- *Total:* **1,729.0 MW installed / 1,629.0 MW dependable (2 plants)**.

### 4.4 Quezon (1,100.0 MW Dependable across 2 Verified Plants)
- **Pagbilao Coal Power Plant Units 1-2**: 735.0 MW installed / 700.0 MW dependable (TeaM Energy). 230 kV grid-connected.
- **Pagbilao Coal Power Plant Unit 3**: 420.0 MW installed / 400.0 MW dependable (ACEN / TeaM JV). 230 kV grid-connected.
- *Total:* **1,155.0 MW installed / 1,100.0 MW dependable (2 plants)**.

### 4.5 Laguna (355.0 MW Dependable across 2 Verified Plants)
- **MakBan Geothermal Power Station**: 458.0 MW installed / 250.0 MW dependable (Aboitiz Power). Host: Bay & Calauan, Laguna.
- **Alaminos Solar Farm**: 120.0 MW installed / 105.0 MW dependable (ACEN Corporation).
- *Total:* **578.0 MW installed / 355.0 MW dependable (2 plants)**.

### 4.6 Sorsogon & Albay Geothermal Fleet
- **Sorsogon:** Hosts *BacMan Geothermal Power Plant* (140.0 MW inst / 130.0 MW dep). Host: Bacon District, Sorsogon City.
- **Albay:** Hosts *Tiwi Geothermal Power Station* (234.0 MW inst / 125.0 MW dep). Host: Tiwi, Albay.

---

## 5. Structural Risk Methodology & Refusal Protocol

### 5.1 Refusal of Complete Quantitative Scoring
Because localized transmission line N-1 telemetry and sub-provincial metered demand are unrecorded in repository datasets, KISLAP refuses to emit pseudo-precise mathematical scores:
- **Status:** `INSUFFICIENT DATA FOR STRUCTURAL RISK SCORING`
- **Designation:** `Exploratory Assumption-Based Screening Framework (Not an Empirical Interruption Probability)`

### 5.2 Exploratory Screening Classification Tiers
1. **Normal (Adequate Reserves):** Interconnected grid entities with bulk operating reserves $\ge$ contingency reserve ($668\text{ MW}$).
2. **Elevated Risk (Yellow Alert Zone):** Interconnected grid entities when bulk operating reserves $< 668\text{ MW}$.
3. **Elevated Structural Vulnerability (Isolated SPUG):** Decoupled island mini-grids (Palawan, Mindoro, Marinduque, Romblon, Batanes, Catanduanes, Masbate) with localized fuel transport exposure. **NOT an active brownout.**
4. **Critical Grid Reserve Deficit:** Bulk operating reserves are negative ($R_{\text{bulk}} < 0$).

---

## 6. Verification & Test Certification

- **Provincial Unit Test Suite ([`tests/test_province_monitoring.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/tests/test_province_monitoring.py))**: 20 of 20 unit tests passed (100%).
- **Master Test Suite ([`tests/run_tests.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/tests/run_tests.py))**: 117 of 117 tests passed (100% pass rate, 0 failures, 0 errors).
- **All-Page Verification ([`scripts/verify_all_pages_clean.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/scripts/verify_all_pages_clean.py))**: All 11 pages (Pages 1–11/12) execute with 0 exceptions.
- **Scenario Verification ([`scripts/test_page12_direct_scenarios.py`](file:///c:/Users/Mjay%20Dimaano/OneDrive/Desktop/KISLAP/scripts/test_page12_direct_scenarios.py))**: Tested across 1 province, 4 provinces, and all 39 entities with 0 exceptions.
- **Live Streamlit Dashboard**: Active and serving on `http://localhost:8501`.
