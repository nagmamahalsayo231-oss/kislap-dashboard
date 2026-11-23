# Comprehensive Analytical Report: Luzon Power Grid & Energy Dynamics (2003–2026)
**Project Title:** KISLAP — Philippine Power Sector Analytics  
**Focus Jurisdiction:** Luzon Grid, Philippines  
**Analysis Date:** 2026-11-05  

---

## Executive Summary

Following comprehensive data cleaning and geographical filtering, the cleaned datasets inside `c:\Users\Mjay Dimaano\OneDrive\Desktop\KISLAP\` were subjected to end-to-end exploratory, longitudinal, and domain-specific energy analytics.

The analysis synthesizes five primary datasets:
1. **Luzon Hourly Load Profiles (2013–2025):** 4,748 consecutive days (113,952 hourly records).
2. **Luzon Regional Energy Delivery (2013–2025):** 13 years across 11 administrative entities.
3. **Luzon System Peak Demand (2008–2026):** 19 years of coincident peak observations.
4. **Luzon Transmission System Loss (2013–2026):** 162 monthly grid efficiency observations.
5. **Luzon Generation Capacity by Fuel Type (2003–2025):** 23 years of installed and dependable capacity.

```mermaid
flowchart LR
    A["Generation Capacity<br>23,344 MW (2025)"] -->|Transmission Network| B["Transmission Grid<br>Avg Loss: 2.30%"]
    B --> C["System Peak Demand<br>Record: 14,534 MW (2026)"]
    C --> D["Regional Consumption<br>79.19 TWh (2025)"]
    D --> E["NCR: 67.8%<br>53.67 TWh"]
    D --> F["Provincial: 32.2%<br>25.52 TWh"]
```

---

## 1. System Peak Demand Dynamics (2008–2026)

### 1.1 Long-Term Expansion & Growth Rate
Between 2008 and 2026, the Luzon Grid expanded from **6,674.0 MW** to an all-time record peak of **14,534.0 MW**, representing a net growth of **+7,860.0 MW (+117.8%)**.

$$\text{CAGR} = \left(\frac{14,534.0}{6,674.0}\right)^{\frac{1}{18}} - 1 = 4.42\% \text{ per annum}$$

| Year | Peak Demand (MW) | Occurrence Date | Occurrence Time | Annual Growth (MW) | Growth Rate (%) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **2008** | 6,674.0 | 2008-06-04 | 13:51:00 | — | — |
| **2010** | 7,656.0 | 2010-05-20 | 13:35:00 | +728.0 | +10.51% |
| **2013** | 8,305.0 | 2013-05-10 | 14:00:00 | +416.0 | +5.27% |
| **2016** | 9,726.0 | 2016-05-03 | 13:55:00 | +798.0 | +8.94% |
| **2019** | 11,344.0 | 2019-06-21 | 14:16:00 | +468.0 | +4.30% |
| **2020** | 11,103.0 | 2020-03-09 | 14:23:00 | -241.0 | -2.12% |
| **2021** | 11,640.0 | 2021-05-28 | 14:04:00 | +537.0 | +4.84% |
| **2024** | 14,016.0 | 2024-04-24 | 14:54:00 | +1,466.0 | +11.68% |
| **2025** | 13,839.0 | 2025-04-23 | 14:45:00 | -177.0 | -1.26% |
| **2026** | **14,534.0** | 2026-05-28 | 14:33:00 | +695.0 | +5.02% |

> [!IMPORTANT]
> **Key Observations on Peak Behavior:**
> - **Pandemic Impact (2020):** 2020 was the only negative growth year (-2.12%) in the past decade due to strict COVID-19 lockdowns, commercial shutdowns, and travel restrictions.
> - **Super Surge (2024 El Niño):** In 2024, extreme heatwaves combined with post-pandemic economic recovery caused peak demand to jump by **+1,466 MW (+11.68%)**, the largest single-year absolute addition in Philippine grid history.

### 1.2 Seasonality & Diurnal Timing of Grid Peaks
* **Monthly Concentration:** Out of 19 recorded annual peaks, **11 occurred in May (57.9%)**, **3 in June (15.8%)**, and **3 in April (15.8%)**. In total, **89.5% of all historical grid peaks occur during the hot summer dry season (April–June)**.
* **Diurnal Timing:** Historical peaks occur strictly between **13:30H and 14:55H** (primary peak mode: 13:51H–14:27H). The driver is thermal discomfort driving simultaneous residential and commercial space-cooling air conditioning load during maximum ambient daytime temperatures.

---

## 2. Diurnal Load Curves & 24-Hour Characteristics (2013–2025)

Analysis of 113,952 hourly demand readings reveals a pronounced dual-peak diurnal cycle:

```mermaid
xychart-beta
    title "Average 24-Hour Diurnal Load Curve (Luzon Grid, 2013-2025)"
    x-axis ["01h", "02h", "03h", "04h", "05h", "06h", "07h", "08h", "09h", "10h", "11h", "12h", "13h", "14h", "15h", "16h", "17h", "18h", "19h", "20h", "21h", "22h", "23h", "24h"]
    y-axis "Average Demand (MW)" 6000 --> 9500
    bar [7120, 6885, 6680, 6552, 6583, 6600, 6730, 7381, 8063, 8567, 8858, 8728, 8752, 9004, 8914, 8749, 8427, 8445, 8642, 8556, 8440, 8159, 7793, 7426]
```

### 2.1 Diurnal Curve Phases
1. **Baseload Trough (03:00H – 05:00H):** Reaches minimum at **04:00H (6,552.1 MW)**. Industrial/commercial activity is minimal; residential cooling load drops as outdoor temperatures cool before dawn.
2. **Morning Ramp (06:00H – 11:00H):** Steep ramp rate averaging $+450\text{ MW/hour}$, peaking before noon at **8,857.6 MW** as offices, factories, malls, and schools open.
3. **Midday Dip (12:00H):** Slight drop to **8,728.1 MW** (-130 MW) during lunch hour pauses in manufacturing and institutional facilities.
4. **Primary Afternoon Peak (14:00H):** System-wide maximum diurnal load reaches **9,004.0 MW** average (historic max: 13,952.0 MW).
5. **Secondary Evening Peak (19:00H):** Post-work peak at **8,642.2 MW** caused by residential lighting, electronics, induction cooking, and home appliances.

> [!NOTE]
> **Diurnal Swing:** The average daily load swing ($\text{Peak} - \text{Trough}$) is **$2,451.9\text{ MW}$ ($+37.4\%$)**. Fast-ramping flexible generation (e.g. natural gas, hydro, and BESS) is critical to balance this steep ramping requirement every morning and evening.

### 2.2 Day-of-Week & Monthly Disparities
* **Midweek Peak:** Wednesdays (**8,163.3 MW**) and Thursdays (**8,157.3 MW**) exhibit the heaviest continuous demand.
* **Weekend Drop:** Saturday load drops to **7,714.8 MW (-5.5%)**; Sunday drops to **7,180.5 MW (-12.0% vs midweek)** due to commercial and industrial closures.
* **Seasonal Contrast:** May average hourly demand (**8,674.3 MW**) is $+16.4\%$ higher than January (**7,451.3 MW**).

---

## 3. Regional Energy Delivery & Structural Shift (2013–2025)

Total annual energy delivered across Luzon grew from **49.11 TWh in 2013** to **79.19 TWh in 2025 (+61.3% total growth, 4.07% CAGR)**.

```mermaid
pie title "2025 Luzon Regional Energy Delivery Share (%)"
    "NCR (Metro Manila)" : 67.78
    "Region 3 (Central Luzon)" : 14.55
    "Region 1 (Ilocos)" : 5.12
    "Region IV-A (CALABARZON Non-Meralco)" : 4.72
    "Region 5 (Bicol)" : 3.15
    "Region 2 (Cagayan Valley)" : 2.94
    "CAR (Cordillera)" : 1.74
```

### 3.1 Decentralization & Provincial Surge
A major strategic shift is underway in the spatial distribution of Luzon's energy consumption:

| Jurisdiction | 2013 Delivery (TWh) | 2013 Share (%) | 2025 Delivery (TWh) | 2025 Share (%) | 12-Year Growth (%) | CAGR (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **NCR (Metro Manila)** | 36.04 | 73.39% | 53.67 | 67.78% | +48.9% | 3.37% |
| **Provincial Luzon (Non-Meralco)** | 13.07 | 26.61% | 25.52 | 32.22% | **+95.3%** | **5.74%** |
| **Total Luzon Grid** | **49.11** | **100.0%** | **79.19** | **100.0%** | **+61.3%** | **4.07%** |

> [!TIP]
> **Structural Takeaway:** While NCR remains the anchor economic engine, **Provincial Luzon is growing at nearly double the rate of Metro Manila (5.74% vs 3.37% CAGR)**. Provincial share increased from 26.6% in 2013 to 32.2% in 2025. This reflects suburbanization, economic decentralization, and industrial corridor expansions in Central Luzon, CALABARZON, and Northern Luzon.

### 3.2 Administrative Regions Growth Ranking
1. **Region 2 (Cagayan Valley):** $+147.2\%$ growth (**7.8% CAGR**, from $0.94\text{ TWh}$ to $2.33\text{ TWh}$). Fastest-growing region, driven by commercial center expansions and agribusiness electrification.
2. **Region 5 (Bicol Region):** $+116.5\%$ growth (**6.6% CAGR**, from $1.15\text{ TWh}$ to $2.50\text{ TWh}$).
3. **Region 1 (Ilocos Region):** $+100.9\%$ growth (**6.0% CAGR**, from $2.02\text{ TWh}$ to $4.05\text{ TWh}$).
4. **Region 3 (Central Luzon):** $+93.6\%$ growth (**5.7% CAGR**, from $5.95\text{ TWh}$ to $11.52\text{ TWh}$). Central Luzon is by far the largest provincial market, accounting for **45.1% of all provincial energy delivery**.
5. **Region IV-A (CALABARZON Non-Meralco):** $+85.3\%$ growth (**5.3% CAGR**, from $2.02\text{ TWh}$ to $3.74\text{ TWh}$).
6. **CAR (Cordillera):** $+40.0\%$ growth (**2.8% CAGR**, from $0.99\text{ TWh}$ to $1.38\text{ TWh}$). Constrained by mountainous terrain and cooler climate.

---

## 4. Transmission System Loss & Grid Thermodynamics (2013–2026)

Across the 14-year period (2013–2026), Luzon's transmission system loss averaged **$2.30\%$**, remaining consistently compliant with the Energy Regulatory Commission (ERC) transmission system loss cap ($2.75\%$).

### 4.1 Thermodynamic & Loading Seasonality
Transmission losses exhibit a predictable thermodynamic cycle directly linked to summer loading and ambient weather:

| Month | Mean Loss (%) | Standard Deviation | Historic Min (%) | Historic Max (%) | Operational Factor |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Jan** | 2.15% | 0.22% | 1.86% | 2.60% | Post-holiday low load, cool temperatures |
| **Feb** | 2.27% | 0.20% | 1.88% | 2.52% | Rising industrial production |
| **Mar** | 2.29% | 0.15% | 2.06% | 2.59% | Commencement of dry season |
| **Apr** | 2.35% | 0.21% | 1.94% | 2.68% | Elevated line loading |
| **May** | **2.46%** | **0.20%** | **2.12%** | **2.84%** | **Annual Peak Loss: Maximum thermal ambient + $I^2R$ peak loading** |
| **Jun** | 2.43% | 0.14% | 2.26% | 2.79% | High loading and early rains |
| **Jul–Nov**| 2.23%–2.29% | 0.11%–0.22% | 1.90% | 2.75% | Wet monsoon cooling effect on conductors |
| **Dec** | 2.19% | 0.18% | 1.91% | 2.56% | Cooler northeast monsoon weather |

$$\text{Loss}_{\text{Conductor}} \propto I^2 R(T), \quad \text{where } R(T) = R_0 \left[1 + \alpha (T - T_0)\right]$$

In May, peak transmission current ($I$) and maximum ambient conductor temperatures ($T$) combine to drive resistance ($R$) and line losses to their highest annual level.

---

## 5. Generation Capacity Evolution & Reserve Margins (2003–2025)

### 5.1 Fuel Technology Transition
On-grid installed capacity in Luzon grew from **11,812 MW in 2003** to **23,344 MW in 2025 (+97.6%)**.

| Fuel Technology | 2003 Capacity (MW) | 2003 Share (%) | 2025 Capacity (MW) | 2025 Share (%) | 22-Year Trend |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Coal** | 3,769 | 31.9% | 9,392 | **40.2%** | $+149.2\%$ expansion; baseload backbone |
| **Renewables (RE)** | 2,765 | 23.4% | 6,847 | **29.3%** | $+147.6\%$ expansion; strong solar growth |
| • *Solar* | 0 | 0.0% | 2,758 | 11.8% | Expanded from $0\text{ MW}$ in 2014 to $2,758\text{ MW}$ |
| • *Hydro* | 1,858 | 15.7% | 2,564 | 11.0% | Steady hydro base |
| • *Geothermal* | 907 | 7.7% | 939 | 4.0% | Stable baseload renewable |
| • *Wind* | 0 | 0.0% | 412 | 1.8% | Concentrated in Ilocos & Rizal |
| • *Biomass* | 0 | 0.0% | 174 | 0.7% | Agricultural waste to power |
| **Natural Gas** | 2,763 | 23.4% | 5,051 | **21.6%** | Malampaya anchor + new LNG terminals |
| **Oil Based** | 2,514 | 21.3% | 2,054 | **8.8%** | Phased down from baseload to peaking |
| **Total On-Grid** | **11,812** | **100.0%** | **23,344** | **100.0%** | **Nearly doubled total fleet** |

### 5.2 Supply-Demand Buffer & Grid Reliability

```mermaid
xychart-beta
    title "Luzon Dependable Capacity vs Annual Peak Demand (MW, 2016-2025)"
    x-axis ["2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025"]
    y-axis "Capacity / Demand (MW)" 8000 --> 22000
    line [13600, 14430, 14973, 15598, 16010, 16541, 16320, 17478, 18770, 20340]
    bar [9726, 10054, 10876, 11344, 11103, 11640, 12113, 12550, 14016, 13839]
```

* **Theoretical Reserve Margin:** As of 2025, Dependable Capacity (**20,340 MW**) exceeds Peak Demand (**13,839 MW**) by **6,501 MW (+47.0% margin)**.
* **Operational Reality (Yellow/Red Alert Hazards):** While on paper the reserve margin appears healthy ($>40\%$), dependable capacity includes intermittent solar ($2,148\text{ MW}$ dependable only during daylight hours) and run-of-river hydro (derated during El Niño dry months). When unforced outages strike large coal units (e.g., Sual, Dinginin, Pagbilao), the actual operating margin rapidly deteriorates, explaining the frequency of Red/Yellow alerts in April–May 2024.

---

## 6. Strategic Takeaways & Research Directions

1. **Air Conditioning Load Factor:** Summer heatwaves are the primary stressor on the Luzon Grid. Demand-side management (DSM) targeting space-cooling efficiency can yield immediate peak shaving benefits.
2. **Solar Peak Alignment:** Solar capacity generation matches the 14:00H afternoon peak well, but provides 0 MW during the 19:00H evening residential peak. Prioritizing Battery Energy Storage Systems (BESS) and pumped storage hydro is vital for evening peak shifting.
3. **Provincial Grid Reinforcement:** Transmission corridors to Central Luzon (Region 3) and Cagayan Valley (Region 2) must be reinforced to accommodate $+7.8\%$ CAGR provincial load growth.
