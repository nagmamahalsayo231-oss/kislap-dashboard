# KISLAP AI — Electricity Intelligence Assistant Documentation

**System:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Module:** Step 19 KISLAP AI Chatbot (`src/kislap_chatbot.py`)  
**Geographic Scope:** Strictly Luzon Grid Only (NCR, CAR, Regions I–V, MIMAROPA Off-Grid)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid  
**Document Vintage:** 2026-11-16  

---

## 1. Executive Summary & Mandate

The **KISLAP AI Electricity Intelligence Assistant** is an institutional decision-support and educational chatbot tailored specifically for the Luzon power grid. It empowers energy researchers, high school science defense panelists, grid analysts, and policymakers to query complex supply-demand balances, historical peak records, power plant fleets, alert thresholds, and meteorological risks using natural language.

### Core Scientific Mandate & Anti-Hallucination Principles

Unlike generic large language models that are prone to hallucinating facts, fabricating outage statistics, or guessing missing engineering values, KISLAP AI is engineered with rigorous mathematical and scientific guardrails:
1. **Strict Data Grounding:** Answers are formulated directly from verified project datasets (DOE EPIMB, NGCP System Operations, ERC, PAGASA, and WESM/IEMOP).
2. **Deterministic Out-of-Scope Refusal:** Inquiries regarding the Visayas Grid or Mindanao Grid are immediately and politely refused, citing the single-grid calibration of KISLAP.
3. **Refusal of Fabricated Provincial Demand:** Requests to disaggregate bulk Luzon demand into provincial totals are refused with technical explanations of high-voltage transmission topology.
4. **Transparent Outage Data Limitations:** If no verified real-time interruption telemetry is connected, KISLAP AI explicitly outputs `NO VERIFIED CURRENT OUTAGE REPORTS AVAILABLE` rather than inventing rotating brownout events or customer impact numbers.
5. **Statistical Sufficiency Refusal ($N < 30$):** Refuses to produce machine learning outage risk predictions when historical interruption logs are empty or insufficient ($N < 30$), citing overfitting and public safety risks.

---

## 2. Standardized Response Architecture

Every response returned by `query_kislap_assistant()` adheres to a 5-part structured schema:

```
┌────────────────────────────────────────────────────────────────────────┐
│                      STRUCTURED CHATBOT RESPONSE                       │
├────────────────────────────────────────────────────────────────────────┤
│ 1. 💡 Direct Answer                                                    │
│    Clear, authoritative summary addressing the user query directly.    │
├────────────────────────────────────────────────────────────────────────┤
│ 2. 📊 Key Supporting Data & Metrics                                   │
│    Specific numerical values, historical benchmarks, and units.        │
├────────────────────────────────────────────────────────────────────────┤
│ 3. 🔍 Analytical Context & Engineering Meaning                         │
│    Operational interpretation, physical mechanisms, and grid rules.    │
├────────────────────────────────────────────────────────────────────────┤
│ 4. 📜 Official Data Source & Provenance                                │
│    Regulatory standards, government agency citations, or grid code.    │
├────────────────────────────────────────────────────────────────────────┤
│ 5. ⚠️ Scientific Caveats & Scope Boundaries                            │
│    Data boundaries, temporal limitations, and operational disclaimers.  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Pre-Populated Suggested Questions Catalog (16 Pages)

To facilitate intuitive user onboarding, KISLAP AI presents context-aware suggested question chips tailored to whichever page the user is currently inspecting:

- **Executive Overview:**
  - *"What is the historical peak electricity demand for Luzon?"*
  - *"What is the primary baseload generation source for the Luzon grid?"*
  - *"What are the official alert thresholds for Yellow and Red grid alerts?"*
  - *"What geographic areas are covered under KISLAP's monitoring scope?"*

- **Electricity Demand Monitoring:**
  - *"Which hours of the day typically experience peak electricity demand in Luzon?"*
  - *"Why can't bulk grid demand be disaggregated to individual provinces?"*
  - *"What was the all-time system peak demand recorded in 2024?"*
  - *"How do weekend electricity demand profiles differ from weekdays?"*

- **Power Generation and Supply:**
  - *"What is the percentage share of coal in Luzon's dependable capacity?"*
  - *"What is the difference between installed nameplate capacity and dependable capacity?"*
  - *"How much renewable energy capacity is currently operational in Luzon?"*
  - *"What role do natural gas power plants play in Luzon's power grid?"*

- **Regional Electricity Analytics:**
  - *"Which administrative regions are included in KISLAP's Luzon scope?"*
  - *"Why does NCR account for the largest share of electricity consumption?"*
  - *"Are Visayas or Mindanao grids included in this regional breakdown?"*
  - *"How do inter-regional transmission lines deliver power from Northern Luzon?"*

- **Grid Alert Center:**
  - *"What specific reserve conditions trigger a Yellow Alert versus a Red Alert?"*
  - *"What is the minimum operating reserve requirement under the Philippine Grid Code?"*
  - *"Does a Yellow Alert mean customers will immediately experience rotating brownouts?"*
  - *"What operational procedures are initiated during Manual Load Dropping (MLD)?"*

- **Power Shortage Simulator:**
  - *"How does the simulator calculate contingency reserve deficiency?"*
  - *"What happens to grid reserves if a major baseload plant like Sual trips?"*
  - *"Can the simulator predict brownouts for an individual residential feeder?"*
  - *"How does high ambient temperature impact simulated reserve margins?"*

- **Electricity Demand Forecasting:**
  - *"Which forecasting algorithms are utilized in KISLAP's demand models?"*
  - *"How does ambient temperature and heat index influence forecasted demand?"*
  - *"What is the historical error rate (MAPE) of KISLAP demand forecasts?"*
  - *"Why are forecast prediction intervals wider during summer months?"*

- **Electricity Supply Forecasting & Reserves:**
  - *"What is the regulated contingency reserve threshold for the Luzon grid?"*
  - *"How does scheduled power plant maintenance affect summer reserve margins?"*
  - *"What is the difference between spinning reserve and contingency reserve?"*
  - *"Where do the dependable generation capacity baselines come from?"*

- **Power Interruption Analytics & Risk Prediction:**
  - *"Why does the machine learning outage model refuse to predict when data is missing?"*
  - *"What is the minimum sample size (N ≥ 30) required for empirical risk estimation?"*
  - *"What is the difference between transmission outages and distribution brownouts?"*
  - *"Are feeder-level distribution outage datasets publicly available in real time?"*

- **External Factors & Supply Constraints:**
  - *"How does extreme ambient heat degrade thermal power plant efficiency?"*
  - *"What is plant derating and why does it occur during summer peak periods?"*
  - *"How does El Niño or hydrological drought affect Luzon's hydroelectric plants?"*
  - *"What transmission line thermal limits constrain power flow during heatwaves?"*

- **Provincial Electricity Monitoring:**
  - *"Can I view provincial electricity demand in Luzon?"*
  - *"What electricity data is legitimately available at the provincial level?"*
  - *"Which provinces have off-grid missionary electrification (NPC-SPUG)?"*
  - *"Why does KISLAP prohibit proportional population disaggregation of bulk demand?"*

- **Interactive Geospatial Intelligence Map:**
  - *"What power generation assets are mapped across Luzon?"*
  - *"Which provinces host Luzon's major coal and natural gas power plants?"*
  - *"How are transmission corridors and substations represented?"*
  - *"Does the geospatial map display real-time live brownout polygons?"*

- **Current Brownout Monitoring:**
  - *"Are there any verified active brownouts currently reported in Luzon?"*
  - *"Why are demonstration records explicitly labeled as sample data?"*
  - *"Where do official power interruption advisories originate?"*
  - *"Does the absence of outage reports mean zero customers are experiencing outages?"*

- **Daily GenCo & Power Plant Monitoring:**
  - *"Who are the major generation companies (GenCos) operating in Luzon?"*
  - *"What is the total dependable capacity of San Miguel Global Power in Luzon?"*
  - *"How is actual daily plant generation data tracked versus capacity?"*
  - *"What is the operational status of Ilijan and Pagbilao power plants?"*

- **Weather & Heat Intelligence:**
  - *"Which PAGASA synoptic weather stations are verified in KISLAP?"*
  - *"What are the official PAGASA heat index danger tiers?"*
  - *"What is the empirical temperature sensitivity coefficient of Luzon electricity demand?"*
  - *"Is real-time automated weather telemetry active or using historical climate normals?"*

- **Integrated Shortage & Interruption Prediction:**
  - *"How is the Composite Shortage Risk Index calculated across the 6 dimensions?"*
  - *"What conditions warrant a Yellow or Red Alert recommendation?"*
  - *"Why is distribution interruption risk kept distinct from bulk grid shortage risk?"*
  - *"What are the major data limitations of the integrated risk model?"*

---

## 4. Chatbot UI Integration & State Management

The chatbot interface is implemented via `render_kislap_chatbot(current_page, key_suffix)`:
1. **Session State Persistence:** Conversational history is maintained across page switches in `st.session_state["kislap_chat_history"]`.
2. **Contextual Tagging:** Each message logs which dashboard page the user was inspecting when asking the question.
3. **Dual Placement:**
   - Sidebar Expander (`_sidebar`): Provides permanent quick-chat access.
   - Bottom Expander (`_page_bottom`): Offers full-width exploration with suggested question buttons.
4. **Clear History Button:** Provides clean reset of conversation state via `st.session_state["kislap_chat_history"] = []`.
