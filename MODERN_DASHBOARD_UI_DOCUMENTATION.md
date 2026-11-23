# KISLAP — Modern Dashboard UI/UX Design System Documentation

**System:** KISLAP (Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts)  
**Module:** Step 19 Modern Dashboard UI/UX Architecture (`app.py`, `src/app.py`)  
**Geographic Scope:** Strictly Luzon Grid Only (NCR, CAR, Regions I–V, MIMAROPA Off-Grid)  
**Strict Exclusion:** Visayas Grid and Mindanao Grid  
**Document Vintage:** 2026-11-16  

---

## 1. Executive Summary & Design System Identity

Step 19 introduces a comprehensive modernization of the KISLAP user interface and user experience, transforming it into an advanced **Dark Navy Operations Command Center**. The system combines aerospace-grade data density, institutional aesthetic consistency, and high-contrast accessibility.

### Visual Palette & Design Tokens

| Token Name | Hex Code | Semantic Role |
| :--- | :--- | :--- |
| **Deep Space Navy** | `#080E21` | Root application background |
| **Console Navy** | `#0C142A` | Card backgrounds, panel containers, sidebars |
| **Surface Slate** | `#1E2D5A` | Interactive borders, gridlines, container outlines |
| **Electric Cyan** | `#00F0FF` | Primary brand accent, live telemetry badges, highlights |
| **Sky Blue** | `#38BDF8` | Informational cards, metric labels, category indicators |
| **Operational Green** | `#10B981` | Normal grid state, compliant reserves, validated metrics |
| **Warning Amber** | `#F59E0B` | Yellow alert indicators, elevated heat index, caveats |
| **Critical Red** | `#EF4444` | Red alert states, contingency reserve depletion, supply deficits |

---

## 2. Standardized 4-Category Navigation Architecture

To streamline navigation across all 16 operational modules without losing direct route integrity, KISLAP groups pages into four intuitive operational categories:

```
┌────────────────────────────────────────────────────────────────────────┐
│                   KISLAP MASTER NAVIGATION TAXONOMY                    │
├───────────────────────────────┬────────────────────────────────────────┤
│ CATEGORY                      │ MODULES INCLUDED                       │
├───────────────────────────────┼────────────────────────────────────────┤
│ 1. Overview                   │ • 📊 Executive Overview                │
├───────────────────────────────┼────────────────────────────────────────┤
│ 2. Monitoring                 │ • ⚡ Electricity Demand Monitoring     │
│                               │ • 🌱 Power Generation and Supply       │
│                               │ • 🗺️ Regional Electricity Analytics   │
│                               │ • 🏛️ Provincial Electricity Monitoring  │
│                               │ • ⚡ Current Brownout Monitoring       │
│                               │ • 🏭 Daily GenCo & Power Plant Mon.    │
├───────────────────────────────┼────────────────────────────────────────┤
│ 3. Forecasting & Intelligence │ • 🔮 Electricity Demand Forecasting    │
│                               │ • 📈 Electricity Supply Forecasting    │
│                               │ • 🌦️ Weather & Heat Intelligence       │
│                               │ • 🔮 Integrated Shortage Prediction    │
├───────────────────────────────┼────────────────────────────────────────┤
│ 4. Analytics & Alerts         │ • 🚨 Grid Alert Center                 │
│                               │ • 🛠️ Power Shortage Simulator          │
│                               │ • ⚡ Interruption Analytics & Risk     │
│                               │ • 🌡️ External Factors & Constraints   │
│                               │ • 🗺️ Geospatial Intelligence Map       │
└───────────────────────────────┴────────────────────────────────────────┘
```

### Navigation State Synchronization Engine

The sidebar navigation engine in `app.py` features bidirectional state synchronization:
1. **Category Filtering:** Users can select any category from the `📂 Category Group` dropdown (`All Modules (16)`, `Overview`, `Monitoring`, `Forecasting and Intelligence`, `Analytics and Alerts`).
2. **Deep-Link Auto-Detection:** When an internal component (such as the Quick Access Dashboard or Shortage Simulator) updates `st.session_state["nav_selection"]`, the category selector automatically detects the parent category and updates without losing context.
3. **Registry Preservation:** The underlying master array `NAVIGATION_PAGES` preserves all 16 exact string titles, ensuring complete backward compatibility with all external scripts, test suites, and bookmarks.

---

## 3. High-Contrast Standardized KPI Cards

All primary metrics across the 16 pages utilize the standardized `render_kpi_card()` component:
- **Left Severity Border:** Color-coded according to status (`#10B981` for normal, `#F59E0B` for caution, `#EF4444` for critical, `#00F0FF` for info).
- **Subtext Data Context:** Provides baseline comparisons (e.g., historical peak delta, seasonal normal, DOE benchmark reference).
- **Metadata Badges:** Displays data vintage or operational flags (e.g., `2024 SCADA`, `DOE 2024`).

---

## 4. Header Metadata & Telemetry Indicators

Every page displays a standardized command header with:
- **Sub-System Title & Operational Scope:** Distinct module identification with concise subtitle.
- **Geographic Scope Pill:** `📍 Scope: Luzon Grid Only (NCR, CAR, Reg I–V, MIMAROPA)`
- **Telemetry State Badge:** `🟢 Telemetry Synchronized` or `⚠️ Historical Archive Mode` (ensuring no false claims of active telemetry when disconnected).
- **PST Live Operations Clock:** Real-time Philippine Standard Time display and archive coverage window (`2008–2026`).

---

## 5. Dual AI Assistant Accessibility

To ensure fluid interaction during analysis:
- **Sidebar AI Assistant:** Embedded in a collapsible expander in the sidebar, accessible across any screen resolution without scrolling.
- **In-Page AI Assistant:** Located at the bottom of each page with pre-populated suggested questions tailored specifically to the active page's subject matter.
