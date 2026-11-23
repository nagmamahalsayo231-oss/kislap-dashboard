# KISLAP STRUCTURAL RISK METHODOLOGY AUDIT
**Standard:** Scientific Data Integrity, Formula Component Decomposition & Refusal Protocols  
**System:** Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts (KISLAP)  
**Geographic Scope:** Strictly LUZON ONLY (NCR, CAR, Regions I–V, MIMAROPA Off-Grid)  
**Audit Date:** November 2026  
**Module Audited:** `evaluate_province_supply_shortage_risk()` in `src/province_monitoring.py`

---

## 1. Executive Summary & Scientific Integrity Mandate

The Provincial Electricity Monitoring module in KISLAP includes an assessment of sub-national electricity supply vulnerability. This audit examines the theoretical formula, inspects the available vs. unrecorded input variables in repository datasets, establishes missing-data refusal boundaries, and documents the scientific justification for decoupling structural grid vulnerability from empirical customer interruption probabilities.

> [!CRITICAL]
> **Scientific Integrity Ruling:**  
> In engineering and statistics, a quantitative index $S = \sum w_i x_i$ is only as valid as its empirical inputs. Assigning synthetic numbers to unrecorded transmission line impedances, unmetered sub-transmission power flows, or absent feeder-level outage logs is strictly prohibited.  
> Whenever required physical input variables are missing, KISLAP refuses to emit a pseudo-exact quantitative risk score and displays:  
> **`INSUFFICIENT DATA FOR STRUCTURAL RISK SCORING`**  
> Any risk classification emitted by the system is explicitly designated as an **Exploratory, Assumption-Based Screening Framework**, NOT an empirical interruption probability model.

---

## 2. Theoretical Formula Decomposition & Component Audit

The exploratory structural risk model considers five physical infrastructure factors:
$$S_{\text{structural}} = w_{\text{offgrid}} I_{\text{offgrid}} + w_{\text{deficit}} R_{\text{deficit}} + w_{\text{contingency}} C_{\text{contingency}} + w_{\text{topo}} H_{\text{topo}} + w_{\text{bottleneck}} T_{\text{bottleneck}}$$

| Component | Variable Name | Weight ($w_i$) | Definition & Mathematical Calculation | Actual Input Variables | Data Source in Repo | Measurement Period | Data Availability Status | Missing-Data Handling |
|:---|:---:|:---:|:---|:---|:---|:---:|:---:|:---|
| **1. Off-Grid Isolation** | $I_{\text{offgrid}}$ | 35% | Binary indicator of physical disconnection from the synchronized Luzon 500/230 kV AC transmission backbone: <br>$I_{\text{offgrid}} \in \{0.0, 1.0\}$ | Transmission Interconnection topology | Official TransCo / NPC-SPUG registries in `src/province_monitoring.py` | Static Infrastructure Baseline | **Verified Available** | Default to verified transmission status |
| **2. Regional Energy Balance Deficit** | $R_{\text{deficit}}$ | 25% | Ratio of parent administrative regional demand to local regional dependable capacity: <br>$\max\left(0, \min\left(1, \frac{D_{\text{reg}} - G_{\text{reg}}}{D_{\text{reg}}}\right)\right)$ | Regional annual energy delivery ($D_{\text{reg}}$), regional accredited generation ($G_{\text{reg}}$) | `cleaned_datasets/luzon_energy_delivery_monthly_2013_2025.csv` | 2013–2025 (Annual/Monthly) | **Partially Available (Regional Proxy Only)** | Provincial-level metered demand is unrecorded. Refuse sub-provincial disaggregation. |
| **3. Generation Contingency Exposure** | $C_{\text{contingency}}$ | 20% | Local single-point-of-failure ratio: capacity of single largest generating unit relative to local/regional supply pool: <br>$\frac{\text{Capacity}_{\text{N-1 Unit}}}{\text{Capacity}_{\text{Local}}}$ | Unit-level dependable MW, single contingency threshold | `cleaned_datasets/luzon_genco_capacity_portfolio.csv` | Static Nameplate / Dependable | **Partially Available (Plant Nameplate Only)** | Sub-transmission N-1 local reserve margin is unrecorded. |
| **4. Transmission Topographical Vulnerability** | $H_{\text{topo}}$ | 10% | Topographical vulnerability proxy (overhead transmission line exposure through typhoon corridors and mountain passes) | Line km, radial spur configuration, exposure index | Transmission corridor description in `LUZON_PROVINCES` | Static Metadata | **Data Gap (Unquantified Telemetry)** | Substation outage logs and line fault frequency are unrecorded. |
| **5. Transmission Bottleneck Exposure** | $T_{\text{bottleneck}}$ | 10% | Thermal line loading constraint index: peak power flow relative to line thermal limit (MVA) on critical import corridors | Substation bus loading, branch flow MVA | NGCP Transmission Development Plan (TDP) | Real-time EMS / SCADA (Not in repo) | **Data Gap (SCADA Telemetry Unavailable)** | Power flow telemetry is not recorded in repository datasets. |

---

## 3. Detailed Audit of Formula Components

### Component 1: Off-Grid Isolation ($I_{\text{offgrid}}$, 35% Weight)
- **Scientific Justification:** Off-grid island systems (SPUG mini-grids in Palawan, Mindoro, Marinduque, Romblon, Batanes, Catanduanes, and Masbate) are physically decoupled from the synchronized Luzon AC grid. They operate independent diesel and hybrid generators without the benefit of the Luzon Grid’s 15,000+ MW spinning reserve cushion or 500 kV transmission backbone. A fuel delivery disruption or single generator trip creates an immediate localized supply crisis.
- **Scientific Integrity Status:** Fully documented and verified. Weight of 35% is justified by physical electrical isolation.

### Component 2: Regional Energy Balance Deficit ($R_{\text{deficit}}$, 25% Weight)
- **Scientific Justification:** Under Kirchhoff's laws and Philippine Grid Code (PGC) market operations, power is pooled and wheeled across provincial boundaries. However, regions that are extreme net consumers (such as NCR, which consumes over 58% of Luzon's energy while hosting only 200 MW of peaking diesel) depend entirely on continuous bulk transmission imports from Central Luzon, Batangas, and Northern Luzon.
- **Data Gap & Limitation:** WESM and TransCo record energy delivery at the **regional** transmission level, NOT at the individual provincial boundary. Any claim to know exact provincial hourly demand is false. Using parent regional delivery as a proxy is an exploratory heuristic.

### Component 3: Generation Contingency Exposure ($C_{\text{contingency}}$, 20% Weight)
- **Scientific Justification:** When a province's generation is concentrated in a single large plant (e.g. Sual in Pangasinan or Masinloc in Zambales), the forced outage of that station removes a massive block of power.
- **Data Gap & Limitation:** While plant ratings are verified in `luzon_genco_capacity_portfolio.csv`, localized spinning reserve requirements and sub-transmission redundancy are managed dynamically by NGCP System Operations and are unrecorded in repository static files.

### Components 4 & 5: Transmission Topography & Bottleneck ($H_{\text{topo}}$ & $T_{\text{bottleneck}}$, 20% Combined Weight)
- **Scientific Justification:** Transmission lines on long radial spurs (e.g. Bongabon-Baler 69 kV to Aurora, Santiago-Lagawe 69 kV to Ifugao, San Esteban-Bangued to Abra) have no loop redundancy; a single downed tower isolates the entire province.
- **Scientific Integrity Ruling:** While qualitative transmission corridor descriptions exist in `LUZON_PROVINCES`, the **quantitative line loading percentages, thermal MVA ratings, and dynamic N-1 power flows are not logged in the repository**. Fabricating numerical values for these terms would violate KISLAP’s anti-fabrication protocol.

---

## 4. Refusal Protocols for Complete Quantitative Scoring

Because 2 of the 5 formula components ($H_{\text{topo}}$ and $T_{\text{bottleneck}}$) lack empirical time-series telemetry and provincial hourly demand is unrecorded:

1. **Refusal to Emit Pseudo-Precise Composite Scores:**  
   KISLAP explicitly refuses to calculate a complete mathematical score (e.g., $73.4/100$) and set `quantitative_score = None`.
2. **Prominent UI Refusal Badge:**  
   In Page 12 (Tab 1 and Tab 2), the system displays:  
   `Quantitative Scoring: INSUFFICIENT DATA FOR STRUCTURAL RISK SCORING`
3. **Exploratory Screening Classification:**  
   The system emits only an **Exploratory Screening Classification** reflecting:
   - For **Off-Grid Island Systems:** `"ELEVATED STRUCTURAL VULNERABILITY (ISOLATED SPUG MINI-GRID)"` (reflects physical isolation, small system inertia, and fuel transport vulnerability).
   - For **Interconnected Bulk Grid Entities:**
     - `"NORMAL (ADEQUATE BULK GRID RESERVES)"` when Luzon Operating Reserves $\ge$ Contingency Reserve (668 MW).
     - `"ELEVATED RISK (BULK GRID YELLOW ALERT ZONE)"` when Luzon Operating Reserves $<$ Contingency Reserve.
     - `"CRITICAL DEFICIT (BULK GRID RESERVES EXHAUSTED)"` when Luzon Operating Reserves $< 0$ MW.

---

## 5. Strict Decoupling: Structural Vulnerability vs. Customer Interruption Probability

A foundational principle of electrical power systems engineering enforced in KISLAP:

$$\text{Structural Grid Vulnerability} \neq \text{Customer Interruption Probability}$$

| Dimension | Structural Grid Vulnerability (Page 12) | Customer Interruption Probability (Refused) |
|:---|:---|:---|
| **Underlying Concept** | Long-term physical exposure based on grid topology, interconnection, and generation assets | Empirical likelihood of an electricity blackout at a specific consumer meter during a specific hour |
| **Primary Driver** | High-voltage transmission configuration (Radial spur vs. 500 kV meshed backbone; interconnected vs. SPUG) | Distribution utility equipment failure, vegetation contact, lightning strikes, scheduled feeder maintenance |
| **Scientific Data Required** | Substation single-line diagrams, interconnection type, accredited plant capacity | Thousands of verified historical feeder trip logs with timestamps, customer counts, SAIFI, SAIDI, CAIDI |
| **KISLAP Availability** | Verified infrastructure registries exist in repository | **0 verified historical interruption event logs exist in repository** |
| **System Action** | Displays qualitative Exploratory Screening Classification | **Formally REFUSES to predict or train machine learning models** |
