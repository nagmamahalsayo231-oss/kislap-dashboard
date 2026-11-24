# ⚡ KISLAP: Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts

**KISLAP** is an advanced electricity intelligence and grid monitoring analytics platform engineered for the **Luzon Interconnected Grid** (Philippines). It integrates multi-decade accredited telemetry, machine learning load forecasting, scenario-based supply adequacy simulations, spatial transmission maps, and a centralized multi-corpus search engine.

---

## 📍 Geographic Scope & Boundaries
- **Geographic Scope:** **Luzon Grid Only** (National Capital Region [NCR], Cordillera Administrative Region [CAR], Region I [Ilocos], Region II [Cagayan Valley], Region III [Central Luzon], Region IV-A [Calabarzon], Region V [Bicol], and MIMAROPA Island Off-Grid microgrids).
- **Strict Exclusions:** Visayas Grid and Mindanao Grid are physically independent synchronous grids and are 100% excluded.
- **Compliance Baseline:** Philippine Grid Code (PGC §3.2.2), ERC Resolution No. 12 (Series of 2020), DOE EPIMB standards.
- **Integrity Standard:** Certified Zero-Data-Fabrication Protocol (no synthetic blackouts or artificial zeroes).

---

## 🚀 Key Modules (16 Operational Dashboard Pages)
1. **📊 Executive Overview:** Operations command center with bulk supply-demand balance, operating reserve adequacy gauge, and PGC N-1 single contingency compliance.
2. **⚡ Electricity Demand Monitoring:** Continuous 113,952-hour load curve telemetry (2013–2025), diurnal patterns, and monthly coincident peaks.
3. **🌱 Power Generation and Supply:** Multi-decade generation fleet monitoring across 8 fuel technologies with physical off-grid MIMAROPA separation.
4. **🗺️ Regional Electricity Analytics:** Sub-national off-take disaggregated across 8 administrative regions and customer sectoral classes.
5. **🚨 Grid Alert Center:** Automated reserve margin classification engine (Normal, Yellow Alert, Red Alert) based on the 668 MW single contingency cushion.
6. **🛠️ Power Shortage Simulator:** Interactive contingency simulator for generator trips, transmission deratings, and unserved energy.
7. **🔮 Electricity Demand Forecasting:** Multi-horizon ML forecasting engine (Prophet, Fourier-ARIMA, Ridge, GBDT, Ensemble) with 80% & 95% prediction intervals.
8. **📈 Electricity Supply Forecasting & Reserves:** 156-week forward-looking supply outlook and reserve envelopes under Optimistic, Moderate, and Stressed scenarios.
9. **⚡ Power Interruption Analytics & Risk Prediction:** Retail feeder outage reporting audit with reserve-driven heuristic vulnerability scoring.
10. **🌡️ External Factors & Supply Constraints:** Fuel shock correlation (coal indices, Malampaya gas constraints) and GenCo fleet market concentration (HHI).
11. **🏛️ Provincial Electricity Monitoring:** Deep-dive operational monitoring across all 38 Luzon provinces + Metro Manila (NCR).
12. **🗺️ Interactive Geospatial Intelligence Map:** 3D high-voltage transmission spine map (500 kV EHV / 230 kV HV corridors, power plants, substations).
13. **⚡ Current Brownout Monitoring:** Ground-truth feeder outage incident triage with dual-mode operational vs benchmark demonstration views.
14. **🏭 Daily GenCo & Power Plant Monitoring:** Fleet tracking of 38 commercial Luzon power plants, capacity factors, and ownership shares.
15. **🌦️ Weather & Heat Intelligence:** 30-year PAGASA climatological normals for 6 synoptic stations, Rothfusz apparent heat index, and cooling degree days (CDD).
16. **🔮 Integrated Shortage & Interruption Prediction:** Unified multi-factor risk intelligence combining demand ML, supply outlooks, and meteorological stress.

---

## 🔍 Centralized Multi-Corpus Search Engine
Accessible from the sidebar and Executive Quick Access Hub:
- Indexes 16 dashboard modules, 38 commercial power plants, 39 sub-national entities, and 23 master datasets.
- Domain synonym expansion (`TOPIC_SYNONYMS`) covering demand, supply, reserves, outages, weather, and fuels.
- Faceted filtering by Category and Sub-National Region with instant 1-click page navigation.

---

## 🛠️ Local Installation & Running

### 1. Prerequisites
- Python 3.10 or 3.11 installed.

### 2. Setup Virtual Environment
```bash
# Clone or extract repository
cd KISLAP

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Dashboard
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## ☁️ Deployment (Streamlit Community Cloud)

1. Push this repository to GitHub.
2. Visit [share.streamlit.io](https://share.streamlit.io) and link your GitHub account.
3. Select this repository, branch `main`, and main file `app.py`.
4. Click **Deploy!**

---

## 🧪 Verification & Testing
Run the backend test suite:
```bash
python tests/run_tests.py
```
*Current test health: 241 / 241 unit tests passing (0 failures, 0 errors).*

Verify all 16 pages render cleanly:
```bash
python scripts/verify_all_pages_clean.py
```

---

## 📄 License & Attribution
Developed for Electricity Grid Research and Academic Defense. Data sourced from DOE Philippines, NGCP, ERC, PAGASA, and NEA under open public energy statistics mandates.
