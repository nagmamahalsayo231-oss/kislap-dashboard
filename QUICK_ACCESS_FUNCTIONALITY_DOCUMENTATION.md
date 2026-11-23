# KISLAP QUICK ACCESS DASHBOARD — FUNCTIONALITY AND INTEGRATION ARCHITECTURE

**System:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Component:** Central Operations Quick Access Command Hub  
**Primary Location:** Page 1 (`📊 Executive Overview`)  
**Scope:** Luzon Grid Only (NCR, CAR, Region I, Region II, Region III, Region IV-A, Region V, MIMAROPA Off-Grid)  
**Standard Compliance:** Zero Data Fabrication, Certified Data Lineage, Complete 15-Page Ecosystem Routing

---

## 1. Executive Summary & Purpose

The **Quick Access Dashboard** serves as the central command and navigation hub for the entire KISLAP platform. Rather than requiring users to manually search through a multi-level sidebar to locate specific analytical capabilities, the Quick Access Dashboard provides an immediate, unified interface right on the Executive Overview page.

### Key Capabilities:
1. **Interactive Real-Time Search Bar**: Instant fuzzy & keyword search across all 15 operational modules with dynamic relevance scoring and a 1-click Clear/Reset button.
2. **Real-Time Cross-Module Summary KPIs**: An 8-metric operational vitals ribbon extracting verified numbers across generation, demand, reserves, brownout incidents, and weather observations.
3. **Structured Functional Operations Panels (A–F)**: 6 domain-specific navigation cards organizing all 15 pages into clear operational categories.
4. **Direct Session State Navigation**: Native Streamlit buttons utilizing `st.session_state.current_page` and `st.rerun()` for seamless module routing.
5. **Strict Data Integrity & Zero Fabrication**: Missing values explicitly display `DATA NOT AVAILABLE` (never masked with 0), and sample/benchmark records are strictly quarantined from operational totals.

---

## 2. Page & Module Registry Architecture

The Quick Access catalog (`PAGE_CATALOG` in `src/quick_access.py`) registers all 15 active modules in the KISLAP ecosystem, mapped exactly to `NAVIGATION_PAGES` defined in `app.py`:

| Page ID | Navigation Route | Category / Panel | Status | Description |
| :--- | :--- | :--- | :--- | :--- |
| `exec_overview` | `📊 Executive Overview` | System Vitals (F) | Active | High-level Luzon electricity balance, executive metrics, and system status |
| `demand_mon` | `📈 Electricity Demand Monitoring` | Electricity Monitoring (A) | Active | Real-time demand curves, daily/weekly load profiles, peak consumption |
| `power_gen` | `⚡ Power Generation and Supply` | Electricity Monitoring (A) | Active | Energy mix breakdown, dependable capacity by fuel type, plant output |
| `regional_analytics` | `🗺️ Regional Electricity Analytics` | Geographic Intelligence (D) | Active | Breakdown by regional grid boundaries across Luzon (NCR, CAR, Regions I–V) |
| `grid_alert` | `🚨 Grid Alert Center` | Alerts & Outages (C) | Active | NGCP-aligned grid operating state alerts (Normal, Yellow, Red) |
| `shortage_sim` | `⚙️ Power Shortage Simulator` | Forecasting Center (B) | Active | Interactive deficit simulation, contingency testing, and reserve impact modeling |
| `demand_forecasting` | `🔮 Electricity Demand Forecasting` | Forecasting Center (B) | Active | Short-term & medium-term demand projection models with scenario adjustments |
| `supply_forecasting` | `📉 Electricity Supply Forecasting and Reserves` | Forecasting Center (B) | Active | Projected dependable supply vs peak demand, operating margins, reserve health |
| `interruption_risk` | `⚡ Power Interruption Analytics & Risk Prediction` | Alerts & Outages (C) | Active | Interruption frequency, duration analytics, and predictive risk scoring |
| `external_factors` | `🌪️ External Factors & Supply Constraints` | Weather & Environment (E) | Active | Fuel supply constraints, transmission bottlenecks, natural hazard impacts |
| `provincial_monitoring` | `📍 Provincial Electricity Monitoring` | Geographic Intelligence (D) | Active | Province-level tracking for 38 Luzon provinces across demand, gen, and weather |
| `geospatial_map` | `🗺️ Interactive Luzon Geospatial Map` | Geographic Intelligence (D) | Active | Multi-layer interactive GIS map displaying power plants, substations, and coverage |
| `brownout_monitoring` | `🔌 Current Brownout Monitoring` | Alerts & Outages (C) | Active | Verified ongoing brownout reports, affected areas, and feeder outages |
| `genco_monitoring` | `🏭 Daily GenCo & Power Plant Monitoring` | Electricity Monitoring (A) | Active | Operational plant tracking, generation outputs, and GenCo capacity shares |
| `weather_intelligence` | `⛅ Weather and Heat Intelligence` | Weather & Environment (E) | Active | PAGASA climate normals, heat index impact on demand, station registry |

---

## 3. Real-Time Cross-Module Summary KPIs (8 Cards)

The 8 summary metric cards are calculated dynamically via `get_quick_access_kpis()` in `src/quick_access.py` without mutating any disk data or introducing synthetic values:

```
+-------------------------------------------------------------------------------------------------------------------+
| [1] Peak Demand (MW)       | [2] Dependable Capacity (MW) | [3] Outlook Peak Demand    | [4] Operating Margin (MW)|
| 11,847 MW (Annual Peak)    | 16,929 MW (System Total)     | 13,000 MW (Week 1 Peak)    | 2,900 MW (+18.2% Margin) |
| DOE Power Statistics       | DOE Official Capacity List   | Weekly Grid Outlook (DOE)  | Normal Operating Margin  |
+-------------------------------------------------------------------------------------------------------------------+
| [5] Active Brownouts       | [6] Outage-Affected Provs    | [7] Live Weather Obs       | [8] Forecast Updates     |
| 0 Active Reports           | 0 Provinces Affected         | DATA NOT AVAILABLE         | DATA NOT AVAILABLE       |
| Live Interruption Feed     | Quarantine Rule Enforced     | Automated Feed Inactive    | Ingestion Pipe Pending   |
+-------------------------------------------------------------------------------------------------------------------+
```

### KPI Technical Lineage:
1. **Luzon Peak Demand**: Extracted from `build_annual_supply_demand_balance()['Peak_Demand_MW']`. Resolves to `11,847 MW` (official audited historical peak).
2. **Dependable Capacity**: Extracted from `load_and_clean_power_plants()['Dependable_Capacity_MW'].sum()`. Resolves to `16,929 MW` across 114 verified Luzon power plants.
3. **Weekly Outlook Demand**: Extracted from `load_weekly_supply_outlook()`. Resolves to `13,000 MW` (Week 1 outlook demand).
4. **Operating Margin**: Extracted from `load_weekly_supply_outlook()`. Resolves to `2,900 MW` (positive operating margin).
5. **Active Brownouts**: Extracted from `load_current_brownout_reports()`. When no verified active reports are logged, safely returns `0 Active Reports`. Synthetic records in `benchmark_records` are strictly excluded.
6. **Outage-Affected Provinces**: Computed from active brownout incidents. Returns `0 Provinces Affected`.
7. **Weather Station Observation**: Evaluated from `get_weather_system_status()`. Because no automated live scraping is spoofed, truthfully displays `DATA NOT AVAILABLE` alongside PAGASA baseline status.
8. **Weather Forecast Update**: Evaluated from forecast registry. Truthfully displays `DATA NOT AVAILABLE` pending verified meteorological intake.

---

## 4. Operational Panels Organization (Panels A–F)

The Quick Access command center organizes all modules into 6 functional operational panels:

### Panel A: ⚡ Electricity Monitoring Operations
- **Target Pages**:
  - `📈 Electricity Demand Monitoring` (Hourly/daily demand profiles, peak analysis)
  - `⚡ Power Generation and Supply` (Energy mix, dependable capacity breakdown)
  - `🏭 Daily GenCo & Power Plant Monitoring` (GenCo operational metrics, plant performance)
- **Use Case**: Daily load dispatchers, generation analysts, and regulatory compliance officers tracking supply-demand balances.

### Panel B: 🔮 Forecasting & Simulation Center
- **Target Pages**:
  - `🔮 Electricity Demand Forecasting` (Short- and medium-term load projections)
  - `📉 Electricity Supply Forecasting and Reserves` (Projected supply margins, reserve adequacy)
  - `⚙️ Power Shortage Simulator` (Scenario generation, tripping simulations, deficiency modeling)
- **Integrated Guidance**: Directs users to Page 9 Tab 5 (`⚡ Power Interruption Analytics & Risk Prediction`) for combined supply-shortage and interruption risk modeling.

### Panel C: 🚨 Alerts, Outages & Interruption Risk
- **Target Pages**:
  - `🚨 Grid Alert Center` (System operating states: Normal, Yellow Alert, Red Alert)
  - `🔌 Current Brownout Monitoring` (Verified feeder-level outage reports and restoration updates)
  - `⚡ Power Interruption Analytics & Risk Prediction` (SAIDI/SAIFI historical reliability and risk scoring)
- **Use Case**: Emergency response teams, utility managers, and public safety coordinators monitoring grid contingencies.

### Panel D: 🗺️ Geospatial & Regional Intelligence
- **Target Pages**:
  - `🗺️ Interactive Luzon Geospatial Map` (Multi-layer GIS visualization of grid infrastructure)
  - `📍 Provincial Electricity Monitoring` (38 Luzon provinces coverage matrix)
  - `🗺️ Regional Electricity Analytics` (Administrative region aggregations: NCR, CAR, Regions I–V)
- **Use Case**: Infrastructure planners, regional development councils, and transmission grid engineers.

### Panel E: ⛅ Weather & Heat Intelligence
- **Target Pages**:
  - `⛅ Weather and Heat Intelligence` (PAGASA climate normals, heat index impact on peak demand)
  - `🌪️ External Factors & Supply Constraints` (Hydrological constraints, typhoon tracks, transmission deratings)
- **Use Case**: Climate resilience analysts assessing weather-induced demand surges and transmission derating risks.

### Panel F: 📊 Data, Diagnostics & System Vitals
- **Target Pages**:
  - `📊 Executive Overview` (High-level leadership briefings and national grid summaries)
- **Telemetry Display**: Displays active pages count (15/15), test suite validation status, zero-fabrication certification, and data pipeline availability.

---

## 5. Live Search & Routing Engine

The Quick Access Dashboard features an in-memory search algorithm:
```python
def search_kislap_pages(query: str) -> list[dict]:
    # Normalizes query to lowercase tokens
    # Scores title matches (+10), description matches (+5), keyword matches (+8)
    # Returns ranked list of matching modules with badges and 1-click navigation buttons
```

### Search Features:
- **Instant Keyword Matching**: Queries like `"brownout"`, `"genco"`, `"forecast"`, `"pagasa"`, `"margin"`, `"solar"`, or `"batangas"` immediately highlight the corresponding modules.
- **Dynamic Result Cards**: Each result card presents the module icon, category badge, full descriptive overview, and a primary action button: `Open [Page Name] →`.
- **Reset Button**: One-click reset clears the query and restores the full 6-panel overview.
- **Zero-Deadlock Navigation**: Clicking any navigation button updates `st.session_state.current_page` and invokes `st.rerun()`, immediately switching the active page in the main layout.

---

## 6. Strict Data Integrity and Compliance Audit

1. **Zero Data Fabrication**:
   - No mock numbers are injected into live KPI cards.
   - Missing datasets display `DATA NOT AVAILABLE`.
   - Missing weather feeds are explicitly documented as awaiting authorized API connection.
2. **Quarantine of Synthetic Outage Records**:
   - `load_current_brownout_reports()` separates live reports from benchmark demonstration records.
   - Demonstration files (`*sample*`, `*demo*`, `*synthetic*`) never pollute live brownout counts.
3. **Strict Geographic Filtering**:
   - Exclusively Luzon grid nodes, provinces, and power generation assets.
   - Visayas and Mindanao datasets are 100% excluded.
4. **Preservation of Existing 15 Pages**:
   - Zero modifications to the 15 existing page implementations or their internal routing IDs.
   - Navigation registry intact and fully backward-compatible.
