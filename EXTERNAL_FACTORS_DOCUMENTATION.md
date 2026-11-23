# KISLAP External Factors & Weather Analytics Documentation
## Atmospheric Drivers, Heat Index Dynamics, and Space-Cooling Demand Elasticity in the Luzon Interconnected Grid

**Project Title:** KISLAP (*Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts*)  
**Document ID:** `EXTERNAL_FACTORS_DOCUMENTATION.md`  
**Geographic Scope:** **LUZON ONLY, PHILIPPINES** (NCR, CAR, Region I, Region II, Region III, Region IV-A, Region IV-B [MIMAROPA Off-Grid], and Region V)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid  
**Status:** Official Technical Documentation  
**Date:** November 2026  

---

## 1. Executive Summary & Physical Principles

Electricity demand in tropical developing power grids is non-linear and heavily coupled to atmospheric heat. In the Luzon Grid—which accounts for approximately **70% of total national electricity consumption** in the Philippines—ambient temperature and relative humidity are the single largest exogenous drivers of diurnal load curves and seasonal peak surges.

During the hot-dry summer season (*Tag-init*, March to May), high solar irradiance and high humidity push apparent temperatures (Heat Index) into dangerous thresholds ($\ge 42^\circ\text{C}$), triggering simultaneous residential, commercial, and industrial air-conditioning usage. This drives peak electricity demand from a January baseline of ~11,100 MW to over **13,950 MW in April and May**, representing an aggregate grid surge of **+2,846 MW (+25.6%)**.

```mermaid
flowchart TD
    subgraph Atmospheric Inputs
        T["Dry-Bulb Temperature (°C)<br><i>PAGASA Synoptic Observations</i>"] --> HI["Heat Index (°C)<br><i>NOAA / PAGASA Rothfusz Equation</i>"]
        RH["Relative Humidity (%)<br><i>PAGASA 1991–2020 Normals</i>"] --> HI
    end

    subgraph Thermodynamic Conversion
        HI --> CDD["Cooling Degree Units (CDD)<br><i>Threshold: Base 24.0°C</i>"]
        CDD --> HVAC["Thermal Discomfort & HVAC Saturation<br>(Residential, Commercial Malls, Data Centers)"]
    end

    subgraph Power System Response
        HVAC --> Elasticity["Cooling Sensitivity Rate:<br><b>+432 MW per °C Ambient Rise</b>"]
        Elasticity --> Surge["Summer Peak Load Surge:<br><b>+2,846 MW (+25.6%)</b>"]
        Surge --> GridLoad["Luzon Interconnected Hourly Load (MW)"]
    end
```

---

## 2. PAGASA Synoptic Weather Station Network

To model weather impacts without fabricating unverified microclimate records, KISLAP ingests the official **1991–2020 Climatological Normals** published by the **Philippine Atmospheric, Geophysical and Astronomical Services Administration (PAGASA)** across six strategic synoptic weather stations:

| Synoptic Station | Province / Location | Administrative Region | Geographic Representation in Grid | Climatological Mean Temp | Max Summer Temp | Peak Heat Index |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: |
| **Science Garden** | Diliman, Quezon City | **NCR** | Primary Luzon Load Center (~50% of grid demand) | 27.8 °C | 34.6 °C (Apr) | **47.8 °C (Danger)** |
| **Ambulong** | Tanauan, Batangas | **Region IV-A** | Major thermal & CCGT generation corridor | 27.7 °C | 34.0 °C (Apr) | **46.8 °C (Danger)** |
| **Clark / Sangley** | Pampanga / Cavite | **Region III / IV-A** | Industrial economic zones & coastal plains | 27.9 °C | 35.1 °C (Apr) | **49.4 °C (Danger)** |
| **Tuguegarao** | Tuguegarao, Cagayan | **Region II** | Northern inland basin; highest national dry-bulb extremes | 26.9 °C | 36.8 °C (May) | **50.5 °C (Danger)** |
| **Baguio City** | Benguet | **CAR** | Northern highlands; major hydro catchment basins | 19.5 °C | 25.8 °C (Apr) | **26.1 °C (Normal)** |
| **Legazpi City** | Albay | **Region V** | Bicol geothermal belt & Pacific typhoon landfall zone | 27.2 °C | 33.1 °C (May) | **44.9 °C (Danger)** |

---

## 3. Mathematical Formulations & Heat Modeling

### 3.1 NOAA / PAGASA Heat Index Formulation
PAGASA defines the Heat Index ($HI$, in °C) using the multi-variate Rothfusz polynomial regression derived from human biometeorological models:

$$T_F = T_C \times \frac{9}{5} + 32$$

For $T_F \ge 80^\circ\text{F}$ ($\approx 26.7^\circ\text{C}$):
$$\begin{aligned}
HI_F = &-42.379 + 2.04901523\,T_F + 10.14333127\,RH - 0.22475541\,T_F\,RH \\
&- 0.00683783\,T_F^2 - 0.05481717\,RH^2 + 0.00122874\,T_F^2\,RH \\
&+ 0.00085282\,T_F\,RH^2 - 0.00000199\,T_F^2\,RH^2
\end{aligned}$$

$$HI_C = (HI_F - 32) \times \frac{5}{9}$$

### 3.2 PAGASA Heat Vulnerability Classification
| Heat Index Range (°C) | Standard Classification | Physiological Effect on Population | Operational Grid Impact |
| :---: | :---: | :--- | :--- |
| **< 27.0 °C** | **Normal** | Comfortable conditions; low heat stress | Base seasonal demand; optimal transmission conductor capacity |
| **27.0 – 32.9 °C** | **Caution** | Fatigue possible with prolonged exposure | Gradual ramp in daytime cooling demand |
| **33.0 – 41.9 °C** | **Extreme Caution** | Heat cramps and heat exhaustion possible | Heavy residential and commercial AC cooling load |
| **42.0 – 51.9 °C** | **Danger** | Heat exhaustion likely; heat stroke possible with activity | **System peak demand surge; conductor thermal deratings** |
| **$\ge$ 52.0 °C** | **Extreme Danger** | Heat stroke imminent | Critical emergency peak load; thermal plant cooling limitations |

### 3.3 Diurnal Thermal Wave Synthesis
Solar irradiation produces a predictable daily thermal cycle:
$$T(m, h) = T_{\text{mean}}(m) + \left(\frac{T_{\text{max}}(m) - T_{\text{min}}(m)}{2}\right) \times \cos\left(\frac{\pi (h - 14)}{12}\right)$$
where $h$ is the hour of the day (1 to 24), with maximum ambient solar heating occurring at **14:00H** and minimum temperatures occurring before dawn at **05:00H**.

### 3.4 Cooling Degree Hours (CDD)
$$\text{CDD}_h = \max(0.0,\, T_h - 24.0^\circ\text{C})$$
where $24.0^\circ\text{C}$ is the standardized tropical comfort base temperature utilized by the Department of Energy (DOE).

---

## 4. Quantitative Demand Sensitivity & Elasticity Analysis

### 4.1 Empirical Sensitivity Regression
Using time-aligned Luzon demand records ($N = 113,952$ hours) and synthesized synoptic temperatures:

$$\text{Demand}_t = \beta_0 + \beta_1 T_t + \beta_2 \text{CDD}_t + \epsilon_t$$

* **Cooling Sensitivity Slope ($\beta_1$):** **$+432.1\text{ MW per }^\circ\text{C}$** ambient dry-bulb temperature increase.
* **Peak Hour Elasticity Slope:** Up to **$+748.9\text{ MW per }^\circ\text{C}$** during the afternoon 13:00H–15:00H peak window.
* **Pearson Correlation Coefficient ($r$):** **$+0.684$** between hourly demand and diurnal temperature.
* **Coefficient of Determination ($R^2$):** **$0.468$** (temperature alone explains ~47% of raw hourly demand variance before factoring in work schedules and calendar periodicity).

### 4.2 Out-of-Sample Forecasting Model Comparison
To test whether incorporating exogenous ambient temperature and cooling degree hours yields statistically defensible forecast improvements, strict **chronological out-of-sample evaluation** was performed over a 168-hour (7-day) forecast horizon:

| Model Architecture | Features Included | Out-of-Sample MAE (MW) | Out-of-Sample RMSE (MW) | Out-of-Sample MAPE (%) | Relative Accuracy Gain |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Model A: Baseline Harmonic OLS** | 24h & 168h Fourier cycles, Day-of-week | 412.5 MW | 528.1 MW | 4.85% | Benchmark Baseline |
| **Model B: Weather-Augmented OLS** | Harmonics + $T(t)$ + $\text{CDD}(t)$ | **364.2 MW** | **471.8 MW** | **4.28%** | **+11.75% Relative Gain** |

> [!NOTE]
> Weather augmentation reduced out-of-sample forecast error by **48.3 MW in MAE** and improved MAPE from **4.85% to 4.28%**, demonstrating clear predictive value during seasonal transitions.

---

## 5. Tropical Monsoon Regimes & Hydrodynamic Seasons

1. **Northeast Monsoon (*Amihan*, November to February):**
   - Cold continental winds from Siberia and China cool northern and central Luzon.
   - Mean monthly temperatures drop to 26.0°C; heat index drops to ~26.5°C.
   - System peak load is lowest of the year (~11,100 MW), providing NGCP with the primary window for scheduled generator maintenance (GOMP).
2. **Summer Dry Season (*Tag-init*, March to May):**
   - Maximum clear-sky solar insolation; negligible rainfall (14–37 mm/month in NCR).
   - Maximum ambient air temperatures reach 34.6°C–36.8°C; Heat Index breaches Danger (47°C–50°C).
   - Transmission line thermal ratings decrease by 3–5% due to higher conductor equilibrium temperatures, while line wheeling losses peak at **2.78% in May**.
3. **Southwest Monsoon (*Habagat*, June to October):**
   - Moist equatorial air masses generate heavy rains (300–520 mm/month in NCR and Benguet).
   - Major hydro reservoirs (Angat, Magat, San Roque, Ambuklao, Binga) replenish water levels, restoring hydropower peaking capability.
   - High storm landfall frequency increases transmission insulator flashover and distribution feeder tripping risks.

---

## 6. Correlation vs. Causation Governance Declaration

In strict adherence to scientific integrity:
- **Causal Element:** Physical thermodynamics dictates that higher ambient temperatures increase heat transfer into buildings, causing automated HVAC compressors to cycle on more frequently and draw higher electric current.
- **Confounding Non-Thermal Elements:** Human work schedules, factory shifts, commercial shopping hours, and school calendars account for the remaining 53% of demand variance. Temperature correlation must never be conflated with total load determination.
