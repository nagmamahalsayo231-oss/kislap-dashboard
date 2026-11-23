# KISLAP: Power Interruption Data Audit & Acquisition Protocol
## Systematic Inspection, Data Gap Analysis, and Official Ingestion Architecture for the Luzon Grid

**System:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Document ID:** `INTERRUPTION_DATA_AUDIT.md`  
**Geographic Scope:** **LUZON ONLY** (NCR, CAR, Regions I–V, and MIMAROPA Off-Grid)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid  
**Status:** Official Forensic Audit  
**Date:** November 2026  

---

## 1. Executive Summary: Interruption Data Availability

A complete forensic audit of all data directories (`raw_backup/`, `cleaned_datasets/`, `src/`, `scripts/`, and root directories) was conducted to verify whether historical power interruption records (e.g. outage event logs, customer interruption tickets, tripping incidents, SAIDI/SAIFI reliability bulletins) exist in the KISLAP workspace.

### Core Finding
* **Historical Interruption Records in Repository:** **NONE (0 Records Available / 0% Available)**.
* **Status Classification:** **DATA GAP — CURRENTLY UNAVAILABLE IN REPOSITORY**.
* **Strict Engineering Rule:** In accordance with KISLAP data integrity standards, **no synthetic or fabricated interruption logs have been created**, and load shedding or shortage simulations from earlier steps are **not** treated as actual historical blackout events.

---

## 2. Forensic Audit Matrix Across All Project Directories

| Project Directory / File | Stored Content & Metrics | Does It Contain Power Interruption Records? | Audit Assessment |
| :--- | :--- | :---: | :--- |
| `cleaned_datasets/luzon_hourly_demand_long_2013_2025.csv` | Hourly grid electricity demand (MW), 108,096 records | **NO** | Tracks consumer consumption, not blackout incidents or durations. |
| `cleaned_datasets/luzon_energy_delivery_monthly_2013_2025.csv` | Monthly utility energy off-take (MWh) by region | **NO** | Tracks billed/delivered electrical energy, not interrupted service. |
| `cleaned_datasets/luzon_generation_capacity_by_technology_2003_2025.csv` | Installed and dependable capacity ratings (MW) | **NO** | Static annual nameplate/dependable ratings; no tripping or forced outage tickets. |
| `cleaned_datasets/luzon_weekly_supply_outlook.csv` | Weekly available capacity, peak demand, operating margins | **NO** | Forward-looking capacity envelopes (2024–2026); does not track realized customer interruptions. |
| `cleaned_datasets/luzon_transmission_system_loss_monthly_2013_2026.csv` | Transmission wheeling losses (GWh, %) | **NO** | Technical and non-technical transmission line losses, not service outages. |
| `raw_backup/Hourly Demand per Grid.xlsx` | Raw grid hourly demand tables | **NO** | Grid-level hourly dispatch load; no interruption logs. |
| `raw_backup/Energy Delivery per Region.xlsx` | Raw distribution utility delivery tables | **NO** | Substation energy off-take; no interruption logs. |
| `raw_backup/System Loss.xlsx` | Raw transmission system loss tables | **NO** | High-voltage grid losses; no interruption logs. |
| `raw_backup/System Peak.xlsx` | Historical annual and monthly peak demand | **NO** | Peak demand records; no interruption logs. |
| `Annex 1...Weekly Power Outlook.pdf` | Weekly generation outlook & committed projects | **NO** | Weekly available capacity forecasts; does not track customer outages. |

---

## 3. Classification of Power Interruption Events in Power Systems

To maintain technical accuracy, power interruptions in the Philippine electricity supply industry must be categorized into four distinct physical classes:

```mermaid
graph TD
    classDef trans fill:#1a365d,stroke:#3182ce,color:#fff
    classDef dist fill:#234e52,stroke:#319795,color:#fff
    classDef plan fill:#744210,stroke:#d69e2e,color:#fff
    classDef unplan fill:#9b2c2c,stroke:#e53e3e,color:#fff

    All["Power Interruption Events (Luzon Scope)"]
    
    All --> Level{"Grid Level / Topology"}
    Level --> Trans["1. Bulk Transmission & Generation Grid Disturbances<br/>(High-Voltage 500kV/230kV / Generator Tripping / Grid Collapse)"]:::trans
    Level --> Dist["2. Distribution-Level Interruptions<br/>(Distribution Utility / Electric Coop / Feeder Level 13.8kV-34.5kV)"]:::dist
    
    Trans --> NatureT{"Interruption Nature"}
    Dist --> NatureD{"Interruption Nature"}
    
    NatureT --> PlanT["3. Planned Maintenance Outages<br/>(Pre-announced line/substation overhaul)"]:::plan
    NatureT --> UnplanT["4. Unplanned Grid Emergencies<br/>(Manual Load Dropping, Unit Trips, Lightning Strike)"]:::unplan
    
    NatureD --> PlanD["3. Planned Distribution Outages<br/>(Feeder reconductoring, pole replacement)"]:::plan
    NatureD --> UnplanD["4. Unplanned Local Faults<br/>(Blown transformer, vegetation contact, vehicular accident)"]:::unplan
```

### Technical Distinction Between Disturbance Classes
1. **Bulk Grid Disturbances (Transmission & Generation Level):**
   - Initiated by the simultaneous tripping of large central power plants (e.g., Sual 647 MW, Dinginin 668 MW) or high-voltage transmission lines (e.g., 500kV Kadampat-San Manuel).
   - Results in system frequency degradation below $59.4\text{ Hz}$, triggering automatic under-frequency load shedding (UFLS) or NGCP-directed Manual Load Dropping (MLD).
   - Responsible for widespread regional brownouts or grid collapses.
2. **Distribution-Level Interruptions:**
   - Confined to the sub-transmission and primary distribution network (13.8 kV, 34.5 kV, or 69 kV lines) operated by private distribution utilities (e.g., Meralco) or rural electric cooperatives (e.g., BENECO, PENELCO, BATELEC, CASURECO).
   - Affects specific feeder circuits or barangays, independent of bulk grid supply.
3. **Planned vs. Unplanned Events:**
   - *Planned:* Governed by statutory advance notice rules (ERC requires 3 to 7 days advance customer advisory).
   - *Unplanned:* Triggered by forced equipment failures, typhoons, severe storms, seismic events, or grid stability trips.

---

## 4. Credible Official Data Sources & Acquisition Protocols

Because historical interruption datasets are not bundled with the current repository, KISLAP identifies four statutory, credible external sources from which verified historical event logs can be ingested:

### 1. National Grid Corporation of the Philippines (NGCP) - System Operator
* **Primary Target Datasets:**
  - **Significant Incident Reports (SIR):** Mandatory technical reports submitted to the ERC and DOE detailing major grid disturbances, root causes, sequence of relay events, tripped transmission lines, and disconnected megawatts (MW).
  - **Daily Grid Operations Reports (DGOR):** Hourly operational logs detailing system frequency dips, yellow/red alert durations, and Manual Load Dropping (MLD) schedules.
  - **Monthly Grid Reliability Reports:** Transmission System Average Interruption Frequency Index (T-SAIFI) and System Average Interruption Duration Index (T-SAIDI).
* **Geographic Coverage:** High-voltage transmission lines and substations across North Luzon, South Luzon, and NCR.
* **Retrieval Protocol:** NGCP System Operations Transparency Disclosures / ERC Docket Filings.

### 2. Department of Energy (DOE) - Electric Power Industry Management Bureau (EPIMB)
* **Primary Target Datasets:**
  - **Monthly and Annual Power Interruption Summaries:** Consolidated records of Luzon grid alerts, power shortage incidents, and cumulative unserved energy (MWh).
  - **Task Force on Energy Resiliency (TFER) Post-Disaster Reports:** Rapid damage assessments detailing feeder restoration times, affected electric coops, and customer outages following typhoons or earthquakes.
* **Geographic Coverage:** All 8 Luzon administrative regions, including missionary off-grid systems.
* **Retrieval Protocol:** DOE EPIMB Open Data portal / Freedom of Information (FOI) Energy Statistics releases.

### 3. Energy Regulatory Commission (ERC) - Reliability Monitoring
* **Primary Target Datasets:**
  - **Distribution Utility Reliability Performance Reports (RDWR):** Mandatory annual filings reporting SAIFI (interruptions per customer), SAIDI (minutes per customer), MAIFI (momentary interruptions), and CAIDI.
  - Standard performance thresholds set under the Philippine Distribution Code (PDC).
* **Geographic Coverage:** All private DUs (e.g. Meralco, Angeles Electric, SFELAPCO, AEC) and all 42 Luzon Electric Cooperatives.
* **Retrieval Protocol:** ERC Public Information Disclosures / Rules for Setting Distribution Wheeling Rates compliance dockets.

### 4. National Electrification Administration (NEA) - Electric Cooperatives
* **Primary Target Datasets:**
  - **Electric Cooperative Monthly Interruption Reports (MIR):** Granular monthly reports submitted by all rural electric coops in Luzon detailing planned vs. unplanned outages, cause classifications (supply deficit, transmission fault, DU technical fault, weather), and customer counts.
  - **MIMAROPA Island Grid Interruption Bulletins:** Specific outage logs for off-grid islands (PALECO, ORMECO, OMECO, MARELCO, TIELCO).
* **Geographic Coverage:** Rural provinces across CAR, Region I, II, III, IV-A, IV-B, and V.
* **Retrieval Protocol:** NEA Regulatory & Operations Portal.

---

## 5. Ingestion Pipeline & Verification Framework

To ensure that future external files are ingested without compromising system integrity, KISLAP defines the following ingestion workflow:

```mermaid
flowchart TD
    subgraph RawSources["External Official Data Submissions"]
        NGCP_SIR["NGCP Significant Incident Reports (PDF/CSV)"]
        DOE_TFER["DOE EPIMB / TFER Outage Logs (CSV)"]
        ERC_RDWR["ERC Distribution Reliability Filings (XLSX)"]
        NEA_MIR["NEA EC Monthly Interruption Bulletins (CSV)"]
    end

    subgraph Validator["KISLAP Ingestion & Validation Gateway"]
        GeoFilter["1. Geographic Scope Filter<br/>Retain LUZON ONLY (NCR, CAR, Reg I-V, MIMAROPA)<br/>Strictly Drop Visayas & Mindanao"]
        SchemaValidator["2. Relational Schema Validator<br/>Validates all 13 required attributes"]
        Deduplicator["3. Deduplication Engine<br/>Eliminates overlapping Event_IDs and duplicate timestamps"]
        TemporalCheck["4. Chronological Integrity Check<br/>Verifies End_DateTime > Start_DateTime<br/>Calculates Duration_Minutes"]
    end

    subgraph CleanStorage["Cleaned Analytical Repository"]
        MasterCSV[("cleaned_datasets/<br/>luzon_power_interruptions.csv")]
    end

    subgraph Analytics["KISLAP Interruption Engine"]
        AnalyticsEngine["src/interruption_analytics.py<br/>Frequency, Duration, SAIDI/SAIFI Analytics"]
        ForecastingEngine["src/interruption_forecasting.py<br/>Data Sufficiency Evaluator & Risk Modeling"]
    end

    NGCP_SIR --> GeoFilter
    DOE_TFER --> GeoFilter
    ERC_RDWR --> GeoFilter
    NEA_MIR --> GeoFilter

    GeoFilter --> SchemaValidator
    SchemaValidator --> Deduplicator
    Deduplicator --> TemporalCheck
    TemporalCheck --> MasterCSV

    MasterCSV --> AnalyticsEngine
    MasterCSV --> ForecastingEngine
```

---

## 6. Recommendations & Next Steps

1. **Maintain Documented Empty Dataset:** Initialize `cleaned_datasets/luzon_power_interruptions.csv` containing the exact 13-column standardized schema with zero fabricated data rows.
2. **Implement Resilient Analytics Engine:** Ensure `src/interruption_analytics.py` handles zero-event states gracefully, providing data completeness diagnostics and reporting `0` records rather than crashing.
3. **Strict Machine Learning Restraint:** Under Task 4, enforce the strict rule: Because historical interruption records are currently zero, **no machine learning predictive model will be trained or presented as operational**. The system will prominently display:
   ```text
   INSUFFICIENT HISTORICAL INTERRUPTION DATA FOR MODEL TRAINING
   ```
4. **Analytical Risk Scoring Alternative:** Provide an analytical **Grid Vulnerability Index** based on the reserve adequacy metrics developed in Step 6, clearly distinguishing between *analytical reserve stress* and *actual blackout occurrences*.
