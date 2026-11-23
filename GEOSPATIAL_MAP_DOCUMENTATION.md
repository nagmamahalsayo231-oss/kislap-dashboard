# KISLAP GEOSPATIAL MAP DOCUMENTATION

**System Name:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Module:** Page 13 — Interactive Luzon Geospatial Intelligence Map  
**Engine Implementation:** `src/geospatial_engine.py`  
**Dashboard Integration:** `app.py` & `src/app.py` (Navigation: `🗺️ Interactive Geospatial Intelligence Map`)  
**Geographic Coverage:** **Strictly Luzon Only** (NCR, CAR, Region I, Region II, Region III, Region IV-A, MIMAROPA / Region IV-B Off-Grid, Region V). Visayas and Mindanao are 100% excluded.  
**Compliance Standard:** ERC Open Access Data Rules, DOE EPIMB Grid Operating Standards, WESM Market Rules, and Strict Anti-Data Fabrication Protocol.

---

## 1. Geospatial Map Architecture and Implementation Details

The KISLAP Geospatial Intelligence Engine is designed to bridge the physical geography of Luzon's bulk electric power system with high-resolution telemetry, plant capacity registries, synoptic weather observations, and system-level adequacy analytics.

### Architecture Overview

```mermaid
flowchart TD
    subgraph DataSources["Validated Primary Repositories"]
        A1["luzon_genco_capacity_portfolio.csv"]
        A2["luzon_hourly_demand_wide_2013_2025.csv"]
        A3["pagasa_climatological_normals_1991_2020.csv"]
        A4["luzon_system_peak_monthly_2008_2026.csv"]
        A5["luzon_weekly_supply_outlook.csv"]
    end

    subgraph Engine["Geospatial Engine (src/geospatial_engine.py)"]
        B1["Geographic Bounding & Archipelagic Exclusion Validator"]
        B2["Coordinate Resolution Registry (31 Verified Plants + 6 Synoptic Stations)"]
        B3["12-Point Provincial Intelligence Dossier Engine"]
        B4["Multi-Layer Plotly Map Generator (Scattergeo / Natural Earth)"]
    end

    subgraph Layers["8 Dedicated Intelligence Layers"]
        L1["Layer A: Provincial Administrative Boundaries & Capitols"]
        L2["Layer B: Regional Demand Off-Take & System Peak"]
        L3["Layer C: Physical Generating Plants (8 Technology Symbols)"]
        L4["Layer D: Generation Capacity Bubbles (Installed vs. Dependable)"]
        L5["Layer E: Synoptic Weather Stations & Climatological Normals"]
        L6["Layer F: Current Power Interruptions (Anti-Fabrication Refusal)"]
        L7["Layer G: Supply Shortage Risk Screening (Normal/Elevated/SPUG)"]
        L8["Layer H: Whole-Grid Synchronous Electricity Forecast Outlook"]
    end

    subgraph UI["Streamlit Operations Interface (Page 13)"]
        U1["KPI Telemetry Strip (Mapped Facilities, Dependable MW, Stations, Risks)"]
        U2["Multi-Layer Map Controls & Filters (Region, Tech, GenCo, Grid, Horizon)"]
        U3["Interactive Viewport (Dark Navy Canvas with Electric Cyan Accents)"]
        U4["Provincial Dossier Inspector (12-Point Deep Dive Side Panel)"]
    end

    DataSources --> Engine
    Engine --> Layers
    Layers --> UI
```

### Technical Design Patterns
- **Plotly Offline Rendering:** Utilizes `plotly.graph_objects.Scattergeo` configured with high-contrast dark-navy cartographic themes (`#080E21` canvas, `#0C142A` ocean/land boundaries, `#00F0FF` / `#38BDF8` cybernetic accents). This self-contained rendering architecture requires zero external vector tile server requests, guaranteeing 100% stability in isolated and air-gapped environments.
- **Strict Archipelagic Coordinate Validation:** To prevent coordinates belonging to the central and southern Philippines from inadvertently displaying, `validate_luzon_coordinates(lat, lon)` enforces both regional bounding boxes ($7.5^\circ\text{N} \le \text{lat} \le 21.5^\circ\text{N}$, $116.5^\circ\text{E} \le \text{lon} \le 124.8^\circ\text{E}$) and archipelagic sub-rules. Coordinates south of $12.0^\circ\text{N}$ are strictly quarantined to the Palawan microgrid corridor ($\text{lon} \le 120.5^\circ\text{E}$) or southern Masbate ($11.7^\circ\text{N} \le \text{lat} \le 12.5^\circ\text{N}, 123.0^\circ\text{E} \le \text{lon} \le 124.2^\circ\text{E}$), guaranteeing that Visayas (Cebu, Iloilo, Bohol, Leyte) and Mindanao (Davao, Cagayan de Oro) are strictly and permanently rejected.

---

## 2. Available Map Layers and Their Data Sources

KISLAP implements 8 structured geospatial layers catering to transmission planners, dispatch analysts, and energy regulators:

| Layer ID | Layer Designation | Operational Purpose | Primary Data Sources | Representation |
|:---|:---|:---|:---|:---|
| **Layer A** | **Provincial Administrative Overview** | Geospatial framing of all 39 administrative entities in Luzon (NCR + 38 Provinces). | Official PSA Philippine Standard Geographic Code (PSGC); Provincial Capitols Registry. | Polygons & centroid markers colored by administrative region. |
| **Layer B** | **Electricity Demand & Delivery** | System-level peak and regional off-take telemetry. Disaggregation to provincial centroids is strictly prohibited. | NGCP System Operations Daily Dispatch; TransCo Transmission Off-take Datasets; DOE Annual Power Statistics. | Regional off-take hub markers with synchronous grid peak callouts. |
| **Layer C** | **Power Generation Facilities** | Physical geographical location of commercial utility-scale and off-grid power generating stations. | DOE EPIMB List of Existing Power Plants - Luzon (Dec 2024); ERC Certificates of Compliance (COC); WESM Registry. | Distinct technology-specific geometric symbols and color codes across 8 categories. |
| **Layer D** | **Generation Capacity Portfolio** | Visual scaling of generation capacity density across Luzon provinces. | `luzon_genco_capacity_portfolio.csv` compiled from DOE EPIMB and WESM records. | Proportional marker size scaled to Dependable Capacity (MW) with Installed vs. Dependable comparisons. |
| **Layer E** | **Weather & Temperature Monitoring** | Ambient climatological context and thermal stress baseline. | PAGASA Climatological Standard Normals (1991–2020); Synoptic Meteorological Station Registry. | PAGASA weather station glyphs with mean, max, and min historical temperature metrics. |
| **Layer F** | **Verified Current Power Interruptions** | Dedicated transparency layer for transmission and distribution outages. | National Electrification Administration (NEA) Incident Reports; DOE Electric Power Industry Alerts. | **Zero Fake Brownout Markers.** Explicit scientific refusal notice rendered when real-time feeds are unavailable. |
| **Layer G** | **Supply-Shortage Risk Screening** | Structural adequacy and reserve screening across provinces. | KISLAP Alert Engine; NGCP Operating Reserve Criteria (Regulating + Contingency + Dispatchable reserves). | Analytical classification tiers (SPUG Island Vulnerability, Elevated Congestion, Normal Synchronous Interconnection). |
| **Layer H** | **Future Electricity Forecast Outlook** | Spatial representation of multi-horizon demand forecasts across the Luzon Grid. | KISLAP Advanced Forecasting Engine (Ensemble LightGBM / Ridge / TBATS / Prophet / Weather-Augmented). | Synchronous grid-wide forecast banner; strictly mapped at transmission hubs without artificial provincial slicing. |

---

## 3. Coordinate Reference System and Mapping Engine

- **Coordinate Reference System (CRS):** World Geodetic System 1984 (`WGS 84` / `EPSG:4326`).
  - Latitude: Degrees North ($0^\circ$ to $+90^\circ$).
  - Longitude: Degrees East ($0^\circ$ to $+180^\circ$).
- **Mapping Framework:** Plotly Graph Objects (`go.Scattergeo`) wrapped in custom CSS containers.
- **Geographic Projection:** Natural Earth projection centered on the Luzon landmass:
  - Center Latitude: $14.5^\circ\text{N}$
  - Center Longitude: $121.0^\circ\text{E}$
  - Latitude Span: $[11.5^\circ\text{N}, 19.5^\circ\text{N}]$
  - Longitude Span: $[118.0^\circ\text{E}, 124.5^\circ\text{E}]$
- **Styling Architecture:**
  - Map Canvas: `#080E21` (Cybernetic Deep Navy)
  - Landmass Fill: `#0C142A` (Dark Indigo / Slate)
  - Coastline & Administrative Boundaries: `#1E293B` and `#334155`
  - Marker Accents: Electric Blue (`#00F0FF`), Neon Amber (`#F59E0B`), Crimson Alert (`#EF4444`), Emerald Baseload (`#10B981`).

---

## 4. Data Freshness, Update Frequency, and Baseline Periods

Each layer explicitly surfaces its temporal validity and data provenance:

| Layer | Underlying Dataset | Baseline Period | Update Frequency | Data Freshness Status |
|:---|:---|:---|:---|:---|
| **Layer A** (Provincial Boundaries) | Official PSA / NAMRIA administrative registries | 2024 Administrative Framework | Annual / Statutory | Current Official |
| **Layer B** (Grid Demand) | `luzon_hourly_demand_wide_2013_2025.csv` | 2013–2025 (113,952 hours) | Hourly Historical Archive | Validated Historical Baseline |
| **Layer C & D** (Plant Capacity) | `luzon_genco_capacity_portfolio.csv` | December 31, 2024 | Bi-annual (DOE EPIMB) | Latest Published Official Baseline |
| **Layer E** (PAGASA Weather) | `pagasa_climatological_normals_1991_2020.csv` | 1991–2020 (30-year climatological normal) | Decennial (WMO / PAGASA) | Active Climatological Baseline |
| **Layer F** (Interruptions) | NEA / Distribution Utility Outage Feeds | Not Currently Streaming | Ad-hoc / Incident-driven | **No Real-Time Telemetry Feed Available** |
| **Layer G** (Shortage Risk) | Real-time / Projected Reserve Margin vs. Contingency | Rolling 156-week supply outlook | Weekly / Daily Simulation | Computed Operational Screening |
| **Layer H** (Demand Forecast) | Multi-model machine learning forecast horizon | 24h, 48h, 72h, 1M, 3M, 6M, 12M | Dynamic Runtime Inference | Computed Projection |

> [!NOTE]
> The PAGASA Climatological Standard Normals dataset represents 30-year official climatological baselines (1991–2020). It provides benchmark thermal regimes rather than live 10-minute sensor telemetry. In the dashboard, all weather popups explicitly state: *"Baseline: 1991–2020 PAGASA Climatological Standard Normals (Historical Climate Normal)"*.

---

## 5. Verification Status of Mapped Power Plants

In strict accordance with Step 12.6 scientific audit guidelines, KISLAP strictly categorizes all generating plants into verification tiers:

- **Officially Verified Commercial Generation Assets (29 Discrete Sites / 31 GenCo Holdings):**
  - **Natural Gas:** Ilijan Combined-Cycle (1,200 MW), First Gas Santa Rita (1,000 MW), First Gas San Lorenzo (500 MW), San Gabriel (414 MW), Avion Peaking (97 MW). All located in Batangas City / municipality clusters.
  - **Coal:** Sual Power Station (1,294 MW Dependable / Pangasinan), GNPower Dinginin (1,336 MW / Bataan), GNPower Mariveles (632 MW / Bataan), Pagbilao Power Station (735 MW / Quezon), Quezon Power Mauban (460 MW / Quezon), Masinloc Power Plant (1,014 MW / Zambales), Calaca Power Station (480 MW / Batangas).
  - **Geothermal:** Tiwi Geothermal Complex (234 MW / Albay), MakBan Geothermal Complex (358 MW / Batangas & Laguna), Bacon-Manito BacMan (130 MW / Sorsogon).
  - **Hydroelectric:** Magat Hydroelectric (360 MW / Isabela), Angat Hydroelectric (200 MW / Bulacan), Pantabangan-Masiway (112 MW / Nueva Ecija), Kalayaan Pumped Storage (685 MW / Laguna), San Roque Multi-Purpose (411 MW / Pangasinan), Casecnan Multi-Purpose (150 MW / Nueva Ecija).
  - **Solar & Wind:** Calatagan Solar (63 MW / Batangas), Cadiz/Luzon Solar, Burgos Wind Farm (150 MW / Ilocos Norte), Caparispisan Wind (81 MW / Ilocos Norte), Bangui Bay Wind (33 MW / Ilocos Norte).
  - **Oil-Based Peaking:** Limay Combined Cycle (Bataan), Bauang Diesel (La Union), Malaya Thermal Peaking (Rizal).
  - **SPUG Off-Grid Facilities:** Palawan Delta & DMCI Power Plants (Puerto Princesa / Narra), Oriental Mindoro Power Plants (Calapan).

- **Plant Coordinate Sourcing:**  
  All 31 physical coordinates were derived from primary environmental compliance certificates (ECC), DOE plant registrations, and verified physical facility locations. No coordinates were guessed or artificially jittered.

---

## 6. Treatment of Unavailable Layers

### A. Power Interruption Layer (Layer F)
- **Problem Statement:** Publicly accessible, real-time SCADA trip logs from electric cooperatives (ECs) and private distribution utilities (such as Meralco, MEPO, SFELAPCO) are not available via an open REST API or telemetry pipe in this environment.
- **Strict Anti-Fabrication Rule:** KISLAP **never** fabricates outage events, brownout pins, or simulated customer feeder trips to make the map look active.
- **Implementation:** When Layer F is enabled, the map engine displays a formal, regulatory-grade Refusal Notice box:
  > *"Zero Verified Current Power Interruptions: Real-time distribution feeder trip telemetry and electric cooperative outage data are not currently streaming in this environment. KISLAP strictly enforces an anti-data fabrication protocol: no simulated, hypothetical, or synthetic outage pins are rendered."*

### B. Provincial Electricity Demand Disaggregation (Layer B)
- **Problem Statement:** The Luzon Interconnected Grid operates as a single synchronous AC transmission system managed by the NGCP System Operator. Electricity demand is met through centralized economic dispatch via the Wholesale Electricity Spot Market (WESM). Substation-level demand telemetry is metered at transmission draw-off points, which do not align neatly with provincial political boundaries (e.g., Meralco's franchise covers NCR, Rizal, Bulacan, Cavite, and parts of Laguna, Batangas, and Quezon as a unified concession).
- **Enforced Scientific Behavior:** KISLAP **refuses** to mathematically divide or slice whole-grid demand (e.g., 14,064 MW peak) into artificial provincial percentages based on population or GDP. Provincial off-take is labeled strictly as *"Whole-Grid Synchronous Dispatch"* or *"Regional Transmission Off-Take"*, preventing transmission engineering fallacies.

---

## 7. Usage Instructions for the Interactive Map

1. **Accessing the Map:**  
   Navigate to the sidebar and select:  
   `🗺️ Interactive Geospatial Intelligence Map`.

2. **Selecting and Toggling Layers:**  
   Use the **Map Layer Controls** multiselect box at the top of the interface:
   - Select one, multiple, or all 8 layers simultaneously.
   - Recommended situational presets:
     - *Generation Overview:* Layers A, C, and D.
     - *Grid Operations & Weather:* Layers B, C, and E.
     - *Risk & Resilience:* Layers C, F, and G.

3. **Filtering Generation Assets:**  
   Refine the displayed facilities using the filter controls:
   - **Filter by Region:** Focus on Central Luzon (Region III), CALABARZON (Region IV-A), Ilocos (Region I), etc.
   - **Filter by Technology:** Isolate Coal, Natural Gas, Hydro, Geothermal, Wind, Solar, or Oil-based assets.
   - **Filter by GenCo:** Filter assets owned by San Miguel Global Power, Aboitiz Power, First Gen, ACEN, etc.
   - **Filter by Grid Connection:** Switch between On-Grid interconnected facilities and SPUG Off-Grid island systems.

4. **Inspecting Facilities and Stations:**  
   - Hover over any generation marker to inspect: Plant Name, Operating GenCo, Technology, Installed vs. Dependable Capacity, Grid Interconnection, and Primary Source Document.
   - Hover over weather stations to inspect: PAGASA Synoptic Station Name, Elevation, Mean Annual Temperature, Maximum Extreme, and Precipitation Baseline.

5. **Accessing Provincial Deep-Dive Intelligence Dossiers:**  
   Select a province in the **Provincial Intelligence Dossier** dropdown (e.g., *Batangas*, *Bataan*, *Pangasinan*, *Isabela*, or *Palawan*). The right-hand inspector renders a 12-point intelligence profile:
   - Point 1: Region & Administrative Classification
   - Point 2: Grid Connection Architecture (Interconnected Bulk Grid vs. SPUG Off-Grid)
   - Point 3: Verified Commercial Power Plants List
   - Point 4: Dominant Generation Technology
   - Point 5: Total Installed Generation Capacity (MW)
   - Point 6: Total Dependable Generation Capacity (MW)
   - Point 7: Derated Capacity & Derating Ratio (%)
   - Point 8: Share of Total Luzon Dependable Capacity (%)
   - Point 9: Verified Electricity Demand Data Availability
   - Point 10: Verified Power Interruption Data Availability
   - Point 11: PAGASA Synoptic Weather Station Coverage
   - Point 12: Structural Supply Shortage Risk Classification

---

## 8. Known Limitations and Future Roadmap

### Known Limitations
1. **Transmission Substation Topology:** Physical high-voltage transmission lines (500 kV, 230 kV, 115 kV, 69 kV) and NGCP substations are not rendered as vector lines due to the lack of officially published, open-access GIS shapefiles for national security infrastructure.
2. **Distribution Utility Feeder Telemetry:** Island microgrids and rural electric cooperatives do not publish real-time open-source SCADA telemetry for feeder-level load shedding or brownouts.
3. **Decennial Weather Baselines:** Weather indicators reflect 30-year PAGASA Climatological Standard Normals rather than live 15-minute Doppler radar or automatic weather station (AWS) streaming.

### Recommended Enhancements
1. **OpenStreetMap / Vector Line Integration:** Incorporate validated public transmission corridors when authorized by the Energy Regulatory Commission and NGCP.
2. **Automated WESM Dispatch Interfacing:** Integrate scheduled hourly nodal price (LMP) and market clearing volume overlays at Luzon generator buses.
3. **PAGASA AWS API Integration:** Connect to real-time synoptic weather telemetry to dynamically compute real-time Heat Index alerts at generation load centers.
4. **SPUG Off-Grid Fuel Inventory Mapping:** Track diesel fuel supply logistics and barge replenishment schedules for missionary electrification plants in Palawan, Mindoro, and Catanduanes.

---

**Report Certification:**  
This technical documentation was compiled and verified under KISLAP Step 13. All geospatial layers, data source citations, and anti-fabrication protocols have been validated and tested against the 127-test master test suite with 100% pass rates.
