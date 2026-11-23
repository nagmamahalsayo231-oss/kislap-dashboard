# KISLAP Analytical Engine Technical Documentation

**System Title:** KISLAP (*Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts*)  
**Architecture Layer:** Backend Domain & Analytical Services (`src/supply_demand.py` & `src/alert_engine.py`)  
**Geographic Scope:** **LUZON ONLY, PHILIPPINES** (National Capital Region, Cordillera Administrative Region, Regions I–V, and MIMAROPA Off-Grid)  
**Date of Documentation:** November 6, 2026  
**Status:** Validated & Tested (21 Automated Unit Tests Passing)

---

## 1. System Overview & Objectives

The KISLAP analytical backend provides the core computational, reserve accounting, and power shortage alert classification mechanisms for the Luzon electricity grid. It bridges historical empirical records (2003–2026) with operational grid code principles to enable:
1. Rigorous comparison of dependable generation capacity against historical peak demand.
2. Dynamic calculation of operating reserves and reserve margins.
3. Modular, configurable classification of grid operating states (**Normal**, **Yellow Alert**, **Red Alert**, **Insufficient Data**).
4. Realistic simulation of unforced plant outages and demand stress scenarios.
5. Strict governance preventing unverified model outputs from being misrepresented as official grid advisories.

---

## 2. Mathematical Formulations & Reserve Accounting

### 2.1 Operating Reserve ($OR$)

$$\text{Operating Reserve (MW)} = \text{Capacity (MW)} - \text{Demand (MW)}$$

- In historical benchmark comparisons, **Dependable Capacity** ($S_{\text{dependable}}$) is used as the capacity ceiling, and **Coincident Peak Demand** ($D_{\text{peak}}$) is used as the load observation:
  $$OR_{\text{annual}} = S_{\text{dependable}} - D_{\text{peak}}$$
- In real-time dispatch or outage simulation scenarios:
  $$OR_{\text{sim}} = (S_{\text{base}} - S_{\text{outage}}) - D_{\text{load}}$$

### 2.2 Reserve Margin ($RM\%$)

$$\text{Reserve Margin (\%)} = \left(\frac{S_{\text{dependable}} - D_{\text{peak}}}{D_{\text{peak}}}\right) \times 100$$

> [!IMPORTANT]
> **Engineering Rule:** Dependable capacity MUST be used, NOT installed nameplate capacity. Nameplate capacity does not account for thermodynamic derating, cooling water intake temperature limitations, or equipment age.

### 2.3 Regulating Reserve ($RR$)

$$\text{Regulating Reserve (MW)} = \left(\frac{RR_{\%}}{100}\right) \times \text{Demand (MW)}$$

- Default preliminary assumption: $RR_{\%} = 4.0\%$ of instantaneous or peak demand.

### 2.4 Required Reserve Threshold ($R_{\text{req}}$)

The threshold below which a **Yellow Alert** is triggered is configurable based on the operational rule mode:

$$\text{Required Reserve (MW)} = \begin{cases} CR & \text{if mode is 'contingency\_only' (Standard NGCP Grid Code)} \\ CR + RR & \text{if mode is 'contingency\_plus\_regulating'} \end{cases}$$

Where:
- $CR$ = Contingency Reserve Requirement ($668.0\text{ MW}$ preliminary default).
- $RR$ = Regulating Reserve Requirement ($4.0\%$ of demand).

---

## 3. Assumptions, Governance & Verification Status

| Parameter / Assumption | Default Value | Technical Origin / Basis | Verification Status & Governance Directive |
| :--- | :---: | :--- | :--- |
| **Contingency Reserve ($CR$)** | `668.0 MW` | Represents the preliminary engineering assumption of the **largest single generating unit** connected to the Luzon interconnected grid (e.g., Sual 647 MW net / 668 MW gross coal-fired unit; Dinginin 668 MW supercritical unit). | **Configurable Preliminary Assumption.** Documented as not officially fixed. Actual spinning contingency reserve depends on daily NGCP unit commitment. |
| **Regulating Reserve ($RR$)** | `4.0%` of Demand | Industry rule-of-thumb for primary and secondary frequency response to absorb minute-to-minute load swings. | **Configurable Preliminary Assumption.** Real-time frequency regulation is procured under NGCP Ancillary Services Procurement Agreements (ASPA). |
| **Installed vs Dependable Capacity** | Both extracted separately | Installed capacity reflects nameplate rating; dependable capacity reflects maximum reliable continuous output. | **Strictly Separated.** Dependable capacity is used exclusively for reserve margin and alert logic. Installed capacity is retained for infrastructure growth tracking. |
| **Annual Macro Benchmark vs Real-Time Dispatch** | Annual Horizon | DOE capacity bulletins report annual end-of-year dependable capacity (2003–2025). | **Mandatory Disclaimer.** Annual dependable capacity must NOT be portrayed as instantaneous dispatch availability. Scheduled maintenance, forced outages, and dry-season hydro deratings reduce real-time supply below annual dependable capacity. |
| **Official Alert Attribution** | `is_official_ngcp_alert = False` | Analytical model evaluations are simulated or retrospective. | **Mandatory Integrity Rule.** Model alerts must never be claimed as official NGCP grid declarations unless verified and cited with an official NGCP advisory bulletin number. |

---

## 4. Alert Classification State Machine

```mermaid
flowchart TD
    Start([Supply & Demand Inputs]) --> CheckData{Are inputs valid<br>and Demand > 0?}
    CheckData -- No / NaN / Missing --> Insufficient["INSUFFICIENT DATA<br>(Data missing or non-positive)"]
    CheckData -- Yes --> CalcOR["Calculate Operating Reserve:<br>OR = Supply - Demand"]
    CalcOR --> CheckDeficit{Is OR <= 0 MW?}
    CheckDeficit -- Yes --> Red["RED ALERT<br>(Generation Deficiency / Rotational Load Shedding)"]
    CheckDeficit -- No --> CheckReserve{Is OR < Required Reserve Threshold?}
    CheckReserve -- Yes --> Yellow["YELLOW ALERT<br>(Reserves compromised; unable to absorb largest plant loss)"]
    CheckReserve -- No --> Normal["NORMAL<br>(Operating reserves meet or exceed reliability requirements)"]
```

### State Definitions:
1. **`NORMAL` (Green):**
   - Condition: $OR \ge R_{\text{req}}$.
   - Operational Meaning: Operating reserves are sufficient to serve current load and absorb the sudden outage of the largest generating unit without frequency decay.
2. **`YELLOW ALERT` (Yellow):**
   - Condition: $0 < OR < R_{\text{req}}$.
   - Operational Meaning: Supply exceeds demand, but operating reserves are inadequate to meet the contingency reserve requirement. Ancillary peakers must be placed on standby; heavy users under the Interruptible Load Program (ILP) are alerted.
3. **`RED ALERT` (Red):**
   - Condition: $OR \le 0\text{ MW}$.
   - Operational Meaning: Actual generation deficiency exists. Available supply cannot meet demand. Manual Load Dropping (MLD) / rotational blackouts are required to prevent grid collapse.
4. **`INSUFFICIENT DATA` (Gray):**
   - Condition: Supply or Demand is `None`, `NaN`, non-numeric, or $\text{Demand} \le 0$.
   - Operational Meaning: Calculation cannot proceed due to telemetry interruption or missing historical observations.

---

## 5. Module Reference: `src/supply_demand.py`

### 5.1 Functions

#### `validate_luzon_scope(df, grid_col='Grid', entity_col=None, raise_on_invalid=False) -> pd.DataFrame`
- **Purpose:** Enforces that every record in the dataset belongs strictly to Luzon.
- **Inputs:** Pandas DataFrame, column identifiers, error-raising flag.
- **Outputs:** Filtered DataFrame or `ValueError` if non-Luzon records (Visayas/Mindanao) are detected.

#### `calculate_operating_reserve(capacity_mw, demand_mw) -> float`
- **Purpose:** Computes $OR = \text{Capacity} - \text{Demand}$.
- **Inputs:** Numeric or float values.
- **Outputs:** Float operating reserve in MW, or `np.nan` if inputs are invalid.

#### `calculate_reserve_margin(dependable_capacity_mw, peak_demand_mw) -> float`
- **Purpose:** Computes $RM\% = \frac{\text{Dependable} - \text{Peak}}{\text{Peak}} \times 100$.
- **Inputs:** Dependable capacity (MW) and Peak demand (MW).
- **Outputs:** Percentage reserve margin, or `np.nan` if inputs are missing or peak demand $\le 0$.

#### `load_and_process_capacity(grid_connection='On-Grid', capacity_type=None) -> pd.DataFrame`
- **Purpose:** Ingests DOE generation capacity (2003–2025), validates Luzon scope, and filters by connection (`On-Grid`, `Off-Grid`, `On+Off Grid Total`) and type (`Installed`, `Dependable`).

#### `get_total_capacity_time_series(grid_connection='On-Grid') -> pd.DataFrame`
- **Purpose:** Generates annual time-series comparing Installed vs Dependable capacity, computing deratings ($MW$) and dependable ratios ($\%$).

#### `get_capacity_by_technology(year=None, capacity_type='Dependable Capacity', grid_connection='On-Grid', include_subtotals=False) -> pd.DataFrame`
- **Purpose:** Breaks down capacity by fuel technology (Coal, Gas, Oil, Geothermal, Hydro, Biomass, Solar, Wind, BESS). Excludes subtotals by default to prevent double counting.

#### `get_historical_peak_demand(granularity='annual', source='system_peak') -> pd.DataFrame`
- **Purpose:** Retrieves coincident annual (2008–2026) or monthly peak demand records with exact occurrence dates and timestamps.

#### `analyze_historical_demand(granularity='hourly') -> Dict`
- **Purpose:** Performs statistical profiling across 113,952 hourly demand records (2013–2025). Outputs descriptive metrics, 24-hour diurnal curves, and annual base/peak load trends.

#### `build_annual_supply_demand_balance(grid_connection='On-Grid') -> pd.DataFrame`
- **Purpose:** Merges annual dependable capacity with annual peak demand.
- **Time Horizon Handling:**
  - `2008–2025`: Classified as `Comparable` with computed $OR$ and $RM\%$.
  - `2003–2007`: Classified as `Missing Peak Demand (pre-2008)` ($OR = \text{NaN}$).
  - `2026`: Classified as `Missing Capacity Data (post-2025)` ($OR = \text{NaN}$).
- **Annotations:** Clearly tags comparison as `Annual Macro Benchmark (Not Real-Time Dispatch)`.

#### `build_monthly_supply_demand_indicative_balance(grid_connection='On-Grid') -> pd.DataFrame`
- **Purpose:** Compares monthly peak demand against the annual dependable capacity benchmark. Tags results as indicative.

#### `generate_chart_ready_supply_demand(grid_connection='On-Grid') -> Dict[str, pd.DataFrame]`
- **Purpose:** Formats tidy DataFrames for direct consumption by Plotly and Streamlit visualization components.

---

## 6. Module Reference: `src/alert_engine.py`

### 6.1 Data Structures

#### `AlertConfig`
- `contingency_reserve_mw: float = 668.0`
- `regulating_reserve_pct: float = 4.0`
- `yellow_alert_mode: str = 'contingency_only'` (`'contingency_only'` or `'contingency_plus_regulating'`)
- `contingency_source: str` (Provenance documentation)
- `regulating_source: str` (Provenance documentation)

#### `AlertAssessment`
- `status: str` (`NORMAL`, `YELLOW ALERT`, `RED ALERT`, `INSUFFICIENT DATA`)
- `supply_mw: Optional[float]`
- `demand_mw: Optional[float]`
- `operating_reserve_mw: Optional[float]`
- `regulating_reserve_mw: Optional[float]`
- `contingency_reserve_mw: float`
- `required_reserve_mw: Optional[float]`
- `reserve_margin_pct: Optional[float]`
- `is_official_ngcp_alert: bool = False`
- `verification_status: str = 'UNVERIFIED_ANALYTICAL_MODEL'`
- `explanation: str`
- `action_recommendation: str`
- `disclaimer: str`

### 6.2 Functions

#### `classify_grid_alert(supply_mw, demand_mw, config=None, timestamp=None, is_officially_verified=False, official_source=None) -> AlertAssessment`
- **Purpose:** Evaluates instantaneous, hourly, or peak supply-demand pairs against grid reliability thresholds.
- **Fault Tolerance:** Safely parses non-numeric, null, or zero inputs into `INSUFFICIENT DATA` without crashing.

#### `batch_classify_dataframe(df, supply_col, demand_col, config=None, timestamp_col=None) -> pd.DataFrame`
- **Purpose:** Applies alert classification across an entire DataFrame, generating structured alert columns.

#### `simulate_generation_outage(base_supply_mw, demand_mw, forced_outage_mw=0.0, config=None, scenario_name='Outage Simulation') -> Dict`
- **Purpose:** Simulates the tripping of power plants (e.g. 668 MW unit) and reports pre- vs post-outage reserves, alert states, and whether the system escalated into Yellow or Red alert.

#### `format_alert_summary(assessment: AlertAssessment) -> str`
- **Purpose:** Outputs a formatted, executive-style text briefing of the assessment.

---

## 7. Module Reference: `src/demand_forecasting.py`

### 7.1 Mathematical Formulations & Forecast Metrics

1. **Mean Absolute Error (MAE):**
   $$\text{MAE} = \frac{1}{H} \sum_{t=1}^H |y_t - \hat{y}_t| \quad [\text{MW}]$$

2. **Root Mean Squared Error (RMSE):**
   $$\text{RMSE} = \sqrt{\frac{1}{H} \sum_{t=1}^H (y_t - \hat{y}_t)^2} \quad [\text{MW}]$$

3. **Mean Absolute Percentage Error (MAPE):**
   $$\text{MAPE} = \frac{1}{H} \sum_{t=1}^H \left|\frac{y_t - \hat{y}_t}{y_t}\right| \times 100\% \quad [\%]$$

4. **Dynamic 95% Uncertainty Prediction Intervals:**
   $$\text{Prediction Interval} = \hat{y}_t \pm 1.96 \cdot \sigma_e \cdot \sqrt{1 + \frac{h}{H}}$$
   Where:
   - $\sigma_e$: Empirical residual standard error computed on training residuals.
   - $h \in [1, H]$: Forecast step index. The uncertainty interval naturally widens as the forecast horizon extends into the future.
   - $\text{Lower Bound} = \max(0, \hat{y}_t - 1.96 \cdot \sigma_e \cdot \sqrt{1 + h/H})$ to enforce physical non-negativity.

### 7.2 Candidate Model Architecture & Empirical Performance

| Model Architecture | Core Method / Design | Best Operational Horizon | Out-of-Sample Performance |
| :--- | :--- | :---: | :--- |
| **Seasonal Naive (168h Baseline)** | Weekly persistence replicator ($\hat{y}_{t+h} = y_{t+h-168}$). | Next 24 Hours & Next 7 Days | **24h:** $\text{MAE} = 156.4\text{ MW}$ ($\text{MAPE} = 2.09\%$). Exceptionally accurate short-term due to temperature/weather persistence. |
| **Multi-Seasonal Harmonic Regression** | OLS regression with 23 hour dummies, 6 day-of-week dummies, 11 month dummies, and normalized annual growth trend. | Next 14 Days & Next 30 Days | **30d:** $\text{MAE} = 630.7\text{ MW}$ ($\text{MAPE} = 7.11\%$). Captures macroeconomic trend and calendar shifts. |
| **Adaptive Hybrid Forecaster** | Smoothly blends Seasonal Naive inertia into Harmonic Regression using exponential transition weights: $w(h) = \exp(-h / 120.0)$. | General Purpose & 30-Day Adequacy | **30d:** $\text{MAE} = 549.4\text{ MW}$ ($\text{MAPE} = 6.28\%$). Outperformed all standalone models over the 720-hour window ($+33.0\%$ improvement over baseline). |

### 7.3 Key Functions

- `prepare_hourly_timeseries(df=None) -> pd.DataFrame`: Validates Luzon scope and constructs monotonic hourly timestamp index.
- `chronological_train_test_split(df, test_hours=720) -> Tuple[pd.DataFrame, pd.DataFrame]`: Strictly chronological splitting preventing data leakage.
- `calculate_forecasting_metrics(y_true, y_pred) -> Dict[str, float]`: Computes MAE, RMSE, and MAPE.
- `evaluate_candidate_models(df, horizon_hours=168) -> pd.DataFrame`: Out-of-sample backtesting leaderboard ranking candidate models.
- `generate_demand_forecast(df=None, horizon_str='Next 7 Days', model_choice='Auto-Select Best Model') -> Dict`: Production forecast generator returning forward predictions, uncertainty bounds, summary KPIs, and regulatory disclaimers.

---

## 8. Verification & Automated Test Suite

A comprehensive test suite is located in `tests/` and executed via `tests/run_tests.py`:

```bash
python tests/run_tests.py
```

### Test Coverage Summary (31 Tests, 100% Passing):
1. **Supply-Demand Testing (`tests/test_supply_demand.py` - 10 Tests):**
   - Arithmetic verification of operating reserve with positive, negative, and zero margins.
   - Robust handling of `None`, `NaN`, and non-numeric inputs.
   - Exact mathematical check of reserve margin:
     $$\text{2025 Luzon Example: } \frac{20,340\text{ MW} - 13,839\text{ MW}}{13,839\text{ MW}} \times 100 = 46.9759\%$$
   - Division by zero and non-positive peak demand guards.
   - Luzon-only geographic filtering (validating retention of Luzon and rejection/filtering of Visayas and Mindanao).
   - Capacity derating check (confirming dependable $\le$ installed across all years).
   - Incompatible time horizon handling (pre-2008 missing peak, post-2025 missing capacity).
   - Hourly demand distribution analysis over 113,952 records.
   - Chart-ready dataset generation.
2. **Alert Engine Testing (`tests/test_alert_engine.py` - 11 Tests):**
   - Normal condition verification ($OR \ge CR$).
   - Yellow alert condition verification ($0 < OR < CR$).
   - Red alert condition verification for both deficit ($OR < 0$) and exact balance ($OR = 0$).
   - Insufficient data handling (null, NaN, non-numeric strings, negative demand).
   - Configurable mode toggle (`contingency_only` vs `contingency_plus_regulating`).
   - Configuration parameter validation bounds.
   - Official verification metadata tracking (`is_official_ngcp_alert`).
   - Batch DataFrame classification.
   - Generation outage simulation and state escalation.
3. **Demand Forecasting Testing (`tests/test_demand_forecasting.py` - 10 Tests):**
   - Dataset loading and continuous hourly timestamp synthesis.
   - Chronological train-test splitting (zero data leakage, strictly non-random).
   - Mathematical accuracy of MAE, RMSE, and MAPE calculations against verified analytical vectors.
   - Invalid and edge-case metric calculations (length mismatches, NaN handling).
   - Seasonal Naive 168-hour weekly replication integrity.
   - Verification of all 4 supported horizons ($24\text{h}$, $168\text{h}$, $336\text{h}$, $720\text{h}$) with ordered $95\%$ prediction intervals.
   - Out-of-sample backtesting leaderboard ranking and baseline comparison.
   - Luzon-only geographic boundary validation.
   - Forward forecast summary KPIs and regulatory disclaimer presence.

---

## 9. Operational Limitations & Boundaries

1. **Macro vs Micro Time Horizon:** Annual dependable capacity is a macro capability indicator published by the DOE. Real-time available capacity on any given day is lower due to planned maintenance, forced outages, ambient temperature derating, and gas curtailment.
2. **Forecast Uncertainty & Weather Volatility:** Forward forecasts assume normal seasonal weather patterns. Severe unseasonal typhoons or extreme El Niño temperature anomalies will cause actual demand to diverge from baseline forecasts towards the upper prediction bounds.
3. **Transmission Congestion:** KISLAP currently evaluates system-wide Luzon grid supply-demand balance. Localized transmission constraints (e.g., North Luzon to Metro Manila 500 kV corridor congestion) are not modeled as individual substation power flow equations.
4. **Official Advisory Precedence:** KISLAP's alert classifications and forecasts are analytical evaluations intended for monitoring, research, and simulation. In all operational contexts, official advisories issued by the NGCP System Operator take absolute legal and operational precedence.
