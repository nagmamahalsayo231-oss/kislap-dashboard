# KISLAP INTEGRATED ELECTRICITY SHORTAGE AND INTERRUPTION PREDICTION SYSTEM

**System:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Module:** Step 17 — Integrated Electricity Shortage and Interruption Prediction  
**Dashboard Page:** Page 16 (`🔮 Integrated Shortage & Interruption Prediction`)  
**Geographic Scope:** Strictly Luzon Grid Only (NCR, CAR, Region I, Region II, Region III, Region IV-A, Region V, MIMAROPA Off-Grid)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid

---

## 1. System Architecture & Objectives

The **Integrated Electricity Shortage and Interruption Prediction System** is the capstone intelligence engine of KISLAP. It unifies the outputs of 8 previously independent analytical engines into a single operational interface:

1. **Electricity Demand Forecasting** (`src/demand_forecasting.py`)
2. **Electricity Supply Forecasting & Reserves** (`src/supply_forecasting.py`)
3. **Daily Generation Company & Power Plant Monitoring** (`src/generation_monitoring.py`)
4. **Weather and Heat Intelligence** (`src/weather_intelligence.py`)
5. **Current Brownout Monitoring** (`src/current_brownout_engine.py`)
6. **Power Interruption Analytics** (`src/interruption_analytics.py`)
7. **Provincial Electricity Monitoring** (`src/province_monitoring.py`)
8. **Interactive Geospatial Intelligence Map** (`src/geospatial_engine.py`)

### Core Architectural Principle:
The system distinguishes bulk electricity supply shortages (grid-level generation vs. transmission load) from distribution-level power interruptions (feeder trips, distribution utility equipment failures, tree strikes). It prevents data fabrication by explicitly displaying `DATA NOT AVAILABLE` when real-time feeds are unobserved and refusing machine learning model execution when historical data is insufficient.

---

## 2. Mathematical Formulations & Thresholds

### 2.1 Deterministic Supply-Demand Balance
$$\text{Supply-Demand Balance (MW)} = \text{Available Supply (MW)} - \text{Forecast Demand (MW)}$$
$$\text{Reserve Margin (\%)} = \left(\frac{\text{Supply-Demand Balance}}{\text{Forecast Demand}}\right) \times 100$$

Where:
- $\text{Available Supply (MW)} = \text{Dependable Capacity} - (\text{Planned Outages} + \text{Forced Outages})$
- $\text{Forecast Demand (MW)}$ is the projected peak load for the evaluated horizon.

### 2.2 Analytical Risk Classifications

| Risk Classification | Reserve Margin Threshold | Operating Reserve Threshold | Operational Meaning |
| :--- | :--- | :--- | :--- |
| **NORMAL** | $RM \ge 15.0\%$ | $\text{Op Res} \ge 1,200\text{ MW}$ | Reserves comfortably exceed total required spinning reserve. |
| **LOW RESERVE** | $10.0\% \le RM < 15.0\%$ | $668\text{ MW} \le \text{Op Res} < 1,200\text{ MW}$ | Reserve margin declining; meets N-1 contingency but below full spinning reserve. |
| **HIGH SHORTAGE RISK** | $0.0\% \le RM < 10.0\%$ | $0\text{ MW} \le \text{Op Res} < 668\text{ MW}$ | Operating reserve is below largest single contingency block (e.g. Sual/Dinginin 668 MW). |
| **SUPPLY DEFICIT** | $RM < 0.0\%$ | $\text{Op Res} < 0\text{ MW}$ | Forecast demand exceeds available generation capacity. Shortage condition. |
| **INSUFFICIENT DATA** | N/A | Missing / Non-finite | Telemetry or forecast values are unavailable or mathematically incompatible. |

*Note: These classifications are analytical risk indicators and do NOT constitute official NGCP system operator declarations.*

---

## 3. Horizon Support & Data Alignment

The system supports six operational horizons:
1. **Next 24 Hours (Day-Ahead):** 24-step hourly demand profile vs. Week 1 dependable supply envelope.
2. **Next 48 Hours (2-Day Operational):** 48-hour dispatch planning vs. Week 1 dependable supply envelope.
3. **Next 72 Hours (3-Day Bridge):** 72-hour weekend/holiday bridge planning vs. Week 1 supply envelope.
4. **Next 7 Days (1-Week Operational):** Weekly peak demand vs. Week 1 available capacity (Direct Match).
5. **Next 14 Days (2-Week Maintenance):** Bi-weekly peak demand vs. Weeks 1–2 forward supply outlook.
6. **Next 30 Days (1-Month Seasonal):** Monthly peak demand vs. Weeks 1–4 resource adequacy outlook.

---

## 4. Probabilistic Shortage Modeling Protocol

When historical forecast error telemetry is sufficient ($N \ge 30$ validated out-of-sample periods), the shortage probability is evaluated using the cumulative distribution of forecast error:
$$Z = \frac{\text{Operating Reserve (MW)}}{\sigma_{\text{forecast error}}}$$
$$P(\text{Shortage}) = P(\text{Error} > \text{Operating Reserve}) = 1 - \Phi(Z)$$

When $N < 30$ or error telemetry is uncalibrated:
- The system returns `PROBABILITY MODEL NOT VALIDATED`.
- Probabilistic indicators are suppressed to avoid misleading users.
- Deterministic supply-demand balance and reserve margins are retained.

---

## 5. Distribution Interruption Decoupling Protocol

1. **Historical Training Sufficiency:**
   - Evaluates `cleaned_datasets/luzon_power_interruptions.csv`.
   - If records $< 100$, machine learning model training is refused with:
     `INSUFFICIENT VERIFIED HISTORICAL INTERRUPTION DATA FOR MODEL TRAINING`.
2. **Current Brownout Tracking:**
   - Reads `cleaned_datasets/luzon_current_brownout_reports.csv`.
   - Displays verified active reports for monitoring purposes.
   - Benchmark demonstration records are strictly quarantined via `is_sample_record=True`.
   - Explicit disclaimer: Absence of active reports does NOT prove zero brownouts exist.

---

## 6. Weather & Environmental Risk Integration

- Connects 6 verified PAGASA synoptic stations (Science Garden QC, Clark, Subic, Sangley Point, Infanta, Legazpi).
- Evaluates 1991–2020 PAGASA climatological normals for ambient temperature, relative humidity, and heat index.
- Implements NOAA / PAGASA Rothfusz Heat Index algorithm.
- Classifies thermal stress tiers (Normal, Caution, Extreme Caution, Danger, Extreme Danger).
- Contextual Rule: Weather data serves as environmental context; it cannot be cited as the definitive cause of an interruption without official utility or NGCP incident investigation.

---

## 7. Power Plant & Generation Constraints

- Integrates 38 audited Luzon power plants (16,929 MW dependable capacity).
- Enforces single-bus interconnected grid rule: power plants feed the 500 kV/230 kV Luzon transmission backbone and are dispatched dynamically by NGCP; they do not supply host provinces exclusively.
- Prevents double-counting: Outages already integrated into `Available Capacity` are never subtracted a second time from `Operating Reserve`.

---

## 8. Dashboard Page Structure (Page 16)

The interactive dashboard page is organized into 7 distinct sections:
- **Section A: Integrated Risk Overview** (KPI ribbon: Demand, Supply, Balance, Reserve Margin, Grid Shortage Tier, Brownouts, Weather).
- **Section B: Electricity Shortage Forecast** (Horizon & Scenario selectors, balance metrics, interactive supply-demand waterfall/comparison chart).
- **Section C: Generation Constraint Analysis** (38 plants summary, planned & forced outage breakdown, GenCo portfolio metrics).
- **Section D: Interruption Risk Assessment** (Historical refusal status, active brownouts monitoring, distribution decoupling guidance).
- **Section E: Weather and External Risk** (PAGASA normals, synoptic station table, heat index thermal pressure tier).
- **Section F: Luzon Geographic Risk Map** (Multi-layer Dark Navy GIS map: Plants, Stations, Active Brownouts, Grid Centroid Status).
- **Section G: Risk Explanation and Evidence** (Trigger conditions, datasets used, unobserved telemetry, applied assumptions, reliability notes).
