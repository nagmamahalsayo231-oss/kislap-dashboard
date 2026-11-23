# KISLAP DESIGN SYSTEM (v2.5) — LUZON ENERGY INTELLIGENCE PLATFORM
**System:** Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts  
**Version:** 2.5 (Step 19.4 UI/UX Transformation)  
**Scope:** Luzon Grid Only (NCR, CAR, Regions I–V, MIMAROPA Off-Grid) • Visayas & Mindanao Strictly Excluded  
**Document Classification:** Master Design System & Visual Specification

---

## 1. DESIGN PHILOSOPHY & AESTHETIC VISION

KISLAP is a national-grade electricity grid intelligence and shortage prediction platform. Rather than adhering to generic dark-blue admin dashboards or toy software templates, KISLAP establishes a bespoke, high-contrast visual identity inspired by:

1. **National Energy Intelligence Centers:** Deep observational backgrounds with focused, high-contrast telemetry signals.
2. **Futuristic Mission-Critical Grid Operations:** Clean geometry, subtle borders, luminous accents, and crisp typography.
3. **Scientific Rigor & Scientific Fair Presentation:** Uncluttered layouts, explicit uncertainty markers, zero neon bloat, and legible data visualizations.
4. **Anti-Fabrication & Regulatory Transparency:** Strict visual distinctions between empirical historical observations, DOE official benchmarks, and machine learning projections.

---

## 2. COLOR PALETTE & DESIGN TOKENS

The KISLAP color architecture utilizes deep obsidian and cosmic-slate surfaces balanced by electric lime, luminous aqua, and soft violet accents.

### 2.1 Surface & Background Tokens

| Token Name | Hex Code | Semantic Role | Usage & Placement |
|:---|:---|:---|:---|
| `--kislap-bg-main` | `#090B16` | Main App Background | Root viewport canvas, Plotly paper background, scrollbar track |
| `--kislap-bg-secondary` | `#111426` | Secondary Background | Sidebar console body, expandable drawers, secondary panels |
| `--kislap-bg-sidebar` | `#111020` | Sidebar Base | Sidebar navigation container gradient base |
| `--kislap-card-bg` | `#17182C` | Primary Card Surface | KPI cards, alert banners, page insights cards, chat assistant bubbles |
| `--kislap-card-elevated` | `#202139` | Elevated Surface | Hover card state, user chat bubbles, active interactive inputs |
| `--kislap-border-subtle` | `#202139` | Structural Borders | 1px border dividers, section borders, table outline |

### 2.2 Primary & Accent Tokens

| Token Name | Hex Code | Semantic Role | Usage & Placement |
|:---|:---|:---|:---|
| `--kislap-electric-lime` | `#B7F34A` | Electric Lime | Primary brand glyph, normal status, PGC reserve adequacy, active nav marker |
| `--kislap-luminous-aqua` | `#62E6E0` | Luminous Aqua | Primary telemetry traces, interactive focus, dependable capacity bars |
| `--kislap-soft-violet` | `#A78BFA` | Soft Violet | Subtitle branding, analytical categories, fuel mix categorical accents |
| `--kislap-muted-lavender` | `#A5A5C2` | Secondary Text / Muted | Axis tick labels, card labels, timestamps, metadata captions, subtext |
| `--kislap-text-primary` | `#F5F5FF` | Primary Typography | Headers, KPI large values, table data, body text |

### 2.3 Status & Regulatory Severity Tokens

| Status Tier | Hex Code | Background Tint | Border Accent | Semantic Meaning in Grid Operations |
|:---|:---|:---|:---|:---|
| **Normal / Adequate** | `#B7F34A` | `rgba(183, 243, 74, 0.12)` | `#B7F34A` | Operating reserves >= 668 MW; reserve margin >= 25%; normal grid state |
| **Warning / Attention** | `#F5B942` | `rgba(245, 185, 66, 0.14)` | `#F5B942` | Yellow Alert; operating reserve < 668 MW; reserve margin 15–25% |
| **Critical / Emergency** | `#FF647C` | `rgba(255, 100, 124, 0.16)` | `#FF647C` | Red Alert; zero/negative reserves; manual load shedding (brownout) risk |
| **Information / Verified** | `#62E6E0` | `rgba(98, 230, 224, 0.12)` | `#62E6E0` | Verified telemetry point; officially published DOE EPIMB benchmark |
| **Limitation / Quarantine**| `#A5A5C2` | `rgba(165, 165, 194, 0.12)` | `#A5A5C2` | Missing observation; model unvalidated warning; sample quarantined |

---

## 3. TYPOGRAPHY HIERARCHY

KISLAP adopts a modern sans-serif typography stack (`'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif`) with strict hierarchy to ensure optimal reading speed across complex multi-table operational dashboards.

```
KISLAP Wordmark           2.00rem (32px)  Weight 900  Tracking: +1.5px  Color: #F5F5FF
Header Subtitle           0.68rem (11px)  Weight 700  Tracking: +1.8px  Color: #A78BFA
Page Title Tag            1.15rem (18px)  Weight 700  Tracking: -0.2px  Color: #62E6E0
Section Headers           1.20rem (19px)  Weight 700  Tracking: -0.2px  Color: #62E6E0
KPI Metrics (Value)       1.85rem (30px)  Weight 800  Line-Height: 1.15 Color: #F5F5FF
KPI Metrics (Label)       0.76rem (12px)  Weight 700  Tracking: +0.85px Color: #A5A5C2 (Uppercase)
KPI Metrics (Subtext)     0.75rem (12px)  Weight 400  Line-Height: 1.35 Color: #A5A5C2
Body Text                 0.88rem (14px)  Weight 400  Line-Height: 1.50 Color: #F5F5FF
Metadata & Captions       0.72rem (11.5px)Weight 500  Tracking: +0.5px  Color: #A5A5C2
```

---

## 4. BRAND IDENTITY & LOGOMARK SPECIFICATION

### 4.1 Logomark
- **Glyph:** Minimalist lightning bolt `⚡` encased in an obsidian rounded squircle (`width: 44px; height: 44px; border-radius: 10px`).
- **Gradient Fill:** `linear-gradient(135deg, rgba(183, 243, 74, 0.2) 0%, rgba(98, 230, 224, 0.1) 100%)`.
- **Border:** `1px solid rgba(183, 243, 74, 0.4)`.
- **Glow Shadow:** `box-shadow: 0 0 12px rgba(183, 243, 74, 0.25)`.
- **Glyph Tint:** `#B7F34A` (Electric Lime).

### 4.2 Wordmark & Subtitle
- **Wordmark:** `KISLAP` in uppercase, weight 900, `#F5F5FF`.
- **Subtitle:** `LUZON ENERGY INTELLIGENCE` in uppercase, weight 700, `#A78BFA`, letter-spacing 1.8px.
- **Telemetry Live Pill:** Green pulsating status pill `GRID TELEMETRY ACTIVE` in `#B7F34A`.

### 4.3 Governance & Geographic Scope Badges
Every page prominently presents three immutable compliance badges:
1. `📍 Scope: Luzon Grid Only (NCR, CAR, Reg I–V, MIMAROPA)`: Cyan border & text (`#62E6E0`).
2. `🟢 Telemetry Synchronized`: Lime border & text (`#B7F34A`).
3. `🔴 Visayas & Mindanao Excluded`: Coral red border & text (`#FF647C`).

---

## 5. STANDARDIZED COMPONENT SPECIFICATIONS

### 5.1 Standard Operations KPI Card (`.kpi-card`)
- **Container:**
  - Background: `linear-gradient(180deg, #17182C 0%, #111426 100%)`
  - Border: `1px solid #202139`
  - Left Accent Border: `4px solid {status_color}`
  - Radius: `10px`
  - Padding: `1.0rem 1.2rem`
  - Shadow: `0 4px 15px rgba(0, 0, 0, 0.32)`
- **Hover State:**
  - Transform: `translateY(-2px)`
  - Border Color: `#62E6E0`
  - Glow: `0 6px 20px rgba(98, 230, 224, 0.14)`

### 5.2 Streamlit Metric System Override (`div[data-testid="stMetric"]`)
Native Streamlit metrics automatically inherit `.kpi-card` styling with `border-left: 4px solid #62E6E0` and uppercase `#A5A5C2` labels.

### 5.3 Alert Banners (`.alert-banner-*`)
Alert banners indicate PGC contingency reserve statuses:
- **Normal Banner (`.alert-banner-normal`):** Left border `#B7F34A`, background `linear-gradient(90deg, rgba(183, 243, 74, 0.12) 0%, rgba(183, 243, 74, 0.02) 100%)`, border `rgba(183, 243, 74, 0.25)`.
- **Yellow Banner (`.alert-banner-yellow`):** Left border `#F5B942`, background `linear-gradient(90deg, rgba(245, 185, 66, 0.14) 0%, rgba(245, 185, 66, 0.03) 100%)`, border `rgba(245, 185, 66, 0.30)`.
- **Red Banner (`.alert-banner-red`):** Left border `#FF647C`, background `linear-gradient(90deg, rgba(255, 100, 124, 0.16) 0%, rgba(255, 100, 124, 0.03) 100%)`, border `rgba(255, 100, 124, 0.35)`.
- **Insufficient / Information Banner (`.alert-banner-insufficient`):** Left border `#62E6E0`, background `linear-gradient(90deg, rgba(98, 230, 224, 0.10) 0%, rgba(98, 230, 224, 0.02) 100%)`, border `rgba(98, 230, 224, 0.25)`.

### 5.4 Page Insights Analytical Findings Cards
- **Container:** Background `#17182C`, border `1px solid #202139`, left border `5px solid {severity_color}`.
- **Card Typography:** Title `#F5F5FF`, Observation `#A5A5C2`, Interpretation `#F5F5FF` with top separator, Source/Timestamp `#A5A5C2`.

### 5.5 AI Chatbot Assistant Container
- **Header:** `linear-gradient(135deg, #17182C 0%, #111426 100%)`, border `1px solid #202139`.
- **User Bubble:** Background `#202139`, left accent `4px solid #62E6E0`, text `#F5F5FF`.
- **Assistant Bubble:** Background `#17182C`, border `1px solid #202139`, left accent `4px solid #B7F34A`, text `#F5F5FF`.
- **Suggested Question Pills:** Secondary buttons styled with `#17182C` background, hover `#B7F34A` border.

### 5.6 Buttons & Form Inputs
- **Buttons (`st.button`):** Gradient `#17182C` to `#202139`, border `1px solid rgba(98, 230, 224, 0.45)`, text `#F5F5FF`. Hover transitions to `#B7F34A` border with subtle glow.
- **Inputs (`st.selectbox`, `st.text_input`, `st.number_input`):** Surface `#111426`, border `1px solid #202139`, text `#F5F5FF`.

---

## 6. DATA VISUALIZATION SPECIFICATION (PLOTLY)

All 16 dashboard modules utilize the standardized `style_plotly_dark()` theme stylizer.

### 6.1 Canvas & Background Specification
- `paper_bgcolor`: `#090B16` (Matches root viewport)
- `plot_bgcolor`: `#111426` (Secondary visual plane for chart contrast)
- `font.family`: `'Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif'`
- `font.color`: `#F5F5FF`
- `xaxis.gridcolor` & `yaxis.gridcolor`: `rgba(165, 165, 194, 0.12)` (Subtle, non-distracting gridlines)
- `xaxis.linecolor` & `yaxis.linecolor`: `#202139`
- `xaxis.tickfont.color` & `yaxis.tickfont.color`: `#A5A5C2`
- `legend.bgcolor`: `rgba(17, 20, 38, 0.85)` with border `1px solid #202139`
- `hoverlabel`: Background `#17182C`, border `#62E6E0`, font color `#F5F5FF`

### 6.2 Standard Categorical Palette Sequences
```python
KISLAP_COLOR_SEQUENCE = [
    "#B7F34A",  # Trace 1: Electric Lime (Primary Baseline / Normal / Actuals)
    "#62E6E0",  # Trace 2: Luminous Aqua (Dependable Capacity / Benchmark)
    "#A78BFA",  # Trace 3: Soft Violet (Analytical Forecast / Model Projection)
    "#F5B942",  # Trace 4: Warning Amber (Peak Load / Stress Scenario)
    "#FF647C",  # Trace 5: Coral Red (Deficit / Outage / Critical Threshold)
    "#38BDF8",  # Trace 6: Sky Blue (Wheeling / Hydrology / Auxiliary Metric)
    "#818CF8",  # Trace 7: Indigo (Long-term Trend / Thermal Capacity)
    "#34D399"   # Trace 8: Emerald (Renewable Generation / Biomass / Solar)
]
```

### 6.3 Fuel Technology Color Map (DOE Standard)
```python
TECHNOLOGY_COLORS = {
    "Coal": "#A5A5C2",          # Muted slate/charcoal
    "Natural Gas": "#62E6E0",   # Luminous aqua
    "Geothermal": "#FF647C",    # Coral red (geothermal volcanic heat)
    "Hydro": "#38BDF8",         # Sky blue (flowing water)
    "Oil-based": "#F5B942",     # Amber / fuel oil
    "Solar": "#B7F34A",         # Electric lime / high-energy solar
    "Wind": "#A78BFA",          # Soft violet / atmospheric wind
    "Biomass": "#34D399"        # Emerald green / organic biomass
}
```

---

## 7. GEOSPATIAL MAP SPECIFICATION (LUZON SCOPE)

Interactive maps on Page 11 (Provincial Monitoring) and Page 12 (Geospatial Intelligence Map) follow strict cartographic guidelines:
1. **Canvas Bounding:** Dark Carto / Scattergeo projection bounded to Luzon coordinates (11.5°N to 21.5°N, 119.0°E to 124.5°E).
2. **Background Surface:** Map canvas `bgcolor="#090B16"`, `paper_bgcolor="#090B16"`.
3. **Coastlines & Borders:** Coastlines `#38BDF8` with opacity 0.45; provincial boundaries `#202139`.
4. **Plant Markers:** Sized strictly proportional to dependable capacity (`sqrt(MW) * factor`), colored by DOE fuel technology palette.
5. **Off-Grid Demarcation:** Island missionary systems (Palawan, Mindoro, Marinduque, Romblon, Batanes) are explicitly flagged with dashed bounding indicators to preserve physical grid decoupling.
6. **Anti-Fabrication Enforcement:** If no verified outage coordinates exist in the reporting cycle, zero markers are drawn and a certified notice is rendered.

---

## 8. RESPONSIVE DESIGN & ADAPTABILITY RULES

1. **Grid Column Collapse:** KPI cards use Streamlit flexible column matrices (`st.columns(5)` on desktop, automatically collapsing cleanly to stacked cards on mobile/tablets).
2. **Horizontal Overflow Prevention:** Tables use `st.dataframe(..., use_container_width=True)` with hidden index and truncated columns to prevent horizontal scrollbar explosions.
3. **Plotly Responsive Resizing:** All chart containers specify `use_container_width=True` and bounded heights (360–420px) to prevent vertical layout runaway.
4. **Contrast Compliance:** All text and background combinations exceed WCAG AAA requirements for large headers (ratio > 7:1) and AA for operational body text (ratio > 4.5:1).
