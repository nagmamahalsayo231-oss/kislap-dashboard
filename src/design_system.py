"""
src/design_system.py
KISLAP: Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring & Power Shortage Alerts
Master Design System Foundation & Component Library

Design Direction:
Editorial Data Visualization, Energy Grid Intelligence, Technical Information Design, & Modern Research Analytics.
"""

from typing import Dict, Any, Optional
import plotly.graph_objects as go


# ==============================================================================
# 1. COLOR SYSTEM TOKENS
# ==============================================================================

# Core Background & Surface Tokens
COLOR_DEEP_MIDNIGHT = "#111827"    # Deep Midnight (Canvas)
COLOR_SLATE_NAVY = "#17243A"       # Slate Navy (Secondary Bg / Sidebar)
COLOR_DARK_STEEL_BLUE = "#20334D"  # Dark Steel Blue (Structural Containers & Muted Panels)
COLOR_ELEVATED_PANELS = "#26364D"  # Elevated Panels (Cards, Drawers, Focus Elements)
COLOR_MUTED_BLUE_GRAY = "#34465E"  # Muted Blue Gray (Dividers, Borders, Axes)

# Brand & Domain Accent Tokens
COLOR_CYAN = "#36C5E8"             # Electric Cyan (Primary Accent / Telemetry Traces)
COLOR_TEAL = "#45C4B0"             # Soft Teal (Supporting Accent / Efficiency / Hydro)
COLOR_VIOLET = "#9B8AFB"           # Violet (Geothermal / Nuclear / Analytical Classes)
COLOR_AMBER = "#F4B942"            # Warm Amber (Solar / Caution / Fuel Constraints)
COLOR_ELECTRIC_BLUE = "#4285F4"    # Energy Blue (High Voltage Backbone / 500kV)

# Typography Tokens
COLOR_PRIMARY_TEXT = "#F8FAFC"     # Primary Text (High-Contrast Clean White)
COLOR_SECONDARY_TEXT = "#D1DCE8"   # Secondary Text (Legible Light Slate)
COLOR_MUTED_TEXT = "#AAB8C8"       # Muted Text (Labels, Metadata, Units)

# Icon System Tokens
COLOR_ICON_INACTIVE = "#8A99AD"    # Inactive Icon State (Muted Blue-Gray)
COLOR_ICON_HOVER = "#D1DCE8"       # Hover Icon State (Brightened Light Slate)
COLOR_ICON_ACTIVE = "#36C5E8"      # Active Icon State (Electric Cyan Accent)

# Button System Tokens
COLOR_BTN_PRIMARY_BG = "#36C5E8"       # Primary Action Fill (Electric Cyan)
COLOR_BTN_PRIMARY_TEXT = "#111827"     # Primary Action Text (Deep Midnight for 12.8:1 Contrast)
COLOR_BTN_PRIMARY_HOVER = "#5FE3FF"    # Primary Action Hover Fill
COLOR_BTN_SECONDARY_BG = "#17243A"     # Secondary Action Fill (Slate Navy)
COLOR_BTN_SECONDARY_BORDER = "#34465E" # Secondary Action Border
COLOR_BTN_SECONDARY_TEXT = "#F8FAFC"   # Secondary Action Text
COLOR_BTN_GHOST_TEXT = "#D1DCE8"       # Ghost Action Text

# Operational Status & Regulatory Severity Tokens
COLOR_NORMAL = "#36C5E8"           # Normal Grid Status (Cyan)
COLOR_SUCCESS = "#4ADE80"          # PGC Compliant / Adequate Reserves (Emerald)
COLOR_WARNING = "#F4B942"          # Yellow Alert / Operating Reserve Deficit (Amber)
COLOR_CRITICAL = "#F87171"         # Red Alert / Forced Outage / Brownout Risk (Coral Red)

KISLAP_PALETTE: Dict[str, str] = {
    "deep_midnight": COLOR_DEEP_MIDNIGHT,
    "slate_navy": COLOR_SLATE_NAVY,
    "dark_steel_blue": COLOR_DARK_STEEL_BLUE,
    "elevated_panels": COLOR_ELEVATED_PANELS,
    "muted_blue_gray": COLOR_MUTED_BLUE_GRAY,
    "cyan": COLOR_CYAN,
    "teal": COLOR_TEAL,
    "violet": COLOR_VIOLET,
    "amber": COLOR_AMBER,
    "electric_blue": COLOR_ELECTRIC_BLUE,
    "primary_text": COLOR_PRIMARY_TEXT,
    "secondary_text": COLOR_SECONDARY_TEXT,
    "muted_text": COLOR_MUTED_TEXT,
    "icon_inactive": COLOR_ICON_INACTIVE,
    "icon_hover": COLOR_ICON_HOVER,
    "icon_active": COLOR_ICON_ACTIVE,
    "btn_primary_bg": COLOR_BTN_PRIMARY_BG,
    "btn_primary_text": COLOR_BTN_PRIMARY_TEXT,
    "btn_secondary_bg": COLOR_BTN_SECONDARY_BG,
    "normal": COLOR_NORMAL,
    "success": COLOR_SUCCESS,
    "warning": COLOR_WARNING,
    "critical": COLOR_CRITICAL
}


# ==============================================================================
# 2. TYPOGRAPHIC SPECIFICATIONS & HIERARCHY
# ==============================================================================

FONT_STACK_UI = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
FONT_STACK_CODE = "'JetBrains Mono', 'Fira Code', 'SF Mono', Consolas, 'Courier New', monospace"

TYPOGRAPHY_RULES = {
    "dashboard_title": {"size": "clamp(1.75rem, 3.2vw, 2.25rem)", "weight": "900", "tracking": "1.5px", "line_height": "1.1"},
    "page_title": {"size": "clamp(1.15rem, 2.0vw, 1.45rem)", "weight": "800", "tracking": "-0.2px", "line_height": "1.2"},
    "section_heading": {"size": "1.18rem", "weight": "750", "tracking": "0.4px", "line_height": "1.3"},
    "kpi_value": {"size": "clamp(1.5rem, 2.4vw, 1.95rem)", "weight": "800", "tracking": "-0.4px", "line_height": "1.15"},
    "kpi_label": {"size": "0.74rem", "weight": "700", "tracking": "0.85px", "line_height": "1.2"},
    "chart_title": {"size": "0.96rem", "weight": "700", "tracking": "0.2px", "line_height": "1.25"},
    "body_text": {"size": "0.875rem", "weight": "400", "tracking": "0px", "line_height": "1.55"},
    "caption_metadata": {"size": "0.72rem", "weight": "600", "tracking": "0.5px", "line_height": "1.3"}
}


# ==============================================================================
# 2.5. LUCIDE OUTLINE ICON ENGINE & MASTER MODULE REGISTRY
# ==============================================================================

LUCIDE_ICONS: Dict[str, str] = {
    # Main Dashboard & Views
    "layout-dashboard": '<rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/>',
    # Monitoring & Telemetry
    "activity": '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.48 12H2"/>',
    "chart-line": '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="m19 9-5 5-4-4-3 3"/>',
    "trending-up": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "triangle-alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    "map": '<polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/><line x1="15" y1="6" x2="15" y2="21"/>',
    "cloud-sun": '<path d="M12 2v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="M20 12h2"/><path d="m19.07 4.93-1.41 1.41"/><path d="M15.947 12.65a4 4 0 0 0-5.925-4.128"/><path d="M13 22H7a5 5 0 1 1 4.9-6H13a3 3 0 0 1 0 6Z"/>',
    "chart-no-axes-combined": '<path d="M12 16v5"/><path d="M16 14v7"/><path d="M20 10v11"/><path d="m22 3-8.646 8.646a.5.5 0 0 1-.708 0L9.354 8.354a.5.5 0 0 0-.707 0L2 15"/><path d="M4 18v3"/><path d="M8 14v7"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/>',
    "flask-conical": '<path d="M10 2v7.31"/><path d="M14 9.3V2"/><path d="M8.5 2h7"/><path d="M14 9.3a6.5 6.5 0 1 1-4 0"/><path d="M5.52 16h12.96"/>',
    "settings": '<path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>',
    # Supporting Technical & Utility Icons
    "sliders": '<line x1="4" x2="4" y1="21" y2="14"/><line x1="4" x2="4" y1="10" y2="3"/><line x1="12" x2="12" y1="21" y2="12"/><line x1="12" x2="12" y1="8" y2="3"/><line x1="20" x2="20" y1="21" y2="16"/><line x1="20" x2="20" y1="12" y2="3"/><line x1="1" x2="7" y1="14" y2="14"/><line x1="9" x2="15" y1="8" y2="8"/><line x1="17" x2="23" y1="16" y2="16"/>',
    "building-2": '<path d="M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z"/><path d="M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2"/><path d="M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2"/><path d="M10 6h4"/><path d="M10 10h4"/><path d="M10 14h4"/><path d="M10 18h4"/>',
    "factory": '<path d="M2 20a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V8l-7 5V8l-7 5V4a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M17 18h1"/><path d="M12 18h1"/><path d="M7 18h1"/>',
    "radio": '<path d="M4.9 19.1C1 15.2 1 8.8 4.9 4.9"/><path d="M7.8 16.2c-2.3-2.3-2.3-6.1 0-8.5"/><circle cx="12" cy="12" r="2"/><path d="M16.2 7.8c2.3 2.3 2.3 6.1 0 8.5"/><path d="M19.1 4.9C23 8.8 23 15.1 19.1 19"/>',
    "layers": '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
    "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>',
    "search": '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
    "refresh-cw": '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M3 21v-5h5"/>',
    "external-link": '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    "shield-alert": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>',
    "shield-check": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "zap": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    "filter": '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "x": '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
    "trash-2": '<path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/>',
    "chevron-right": '<polyline points="9 18 15 12 9 6"/>',
    "chevron-left": '<polyline points="15 18 9 12 15 6"/>',
    "chevron-down": '<polyline points="6 9 12 15 18 9"/>',
    "file-text": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><line x1="10" y1="9" x2="8" y2="9"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/>',
    "scale": '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>'
}

MODULE_ICON_MAP: Dict[str, Dict[str, str]] = {
    "📊 Executive Overview": {
        "lucide": "layout-dashboard",
        "material": ":material/dashboard:",
        "clean_title": "Executive Overview",
        "category": "Overview"
    },
    "⚡ Electricity Demand Monitoring": {
        "lucide": "chart-line",
        "material": ":material/show_chart:",
        "clean_title": "Electricity Demand Monitoring",
        "category": "Electricity Monitoring"
    },
    "🌱 Power Generation and Supply": {
        "lucide": "activity",
        "material": ":material/vital_signs:",
        "clean_title": "Power Generation & Supply",
        "category": "Electricity Monitoring"
    },
    "🗺️ Regional Electricity Analytics": {
        "lucide": "layers",
        "material": ":material/layers:",
        "clean_title": "Regional Electricity Analytics",
        "category": "Electricity Monitoring"
    },
    "🚨 Grid Alert Center": {
        "lucide": "triangle-alert",
        "material": ":material/warning:",
        "clean_title": "Grid Alert Center",
        "category": "Grid Intelligence"
    },
    "🛠️ Power Shortage Simulator": {
        "lucide": "sliders",
        "material": ":material/tune:",
        "clean_title": "Power Shortage Simulator",
        "category": "Forecasting and Risk"
    },
    "🔮 Electricity Demand Forecasting": {
        "lucide": "trending-up",
        "material": ":material/trending_up:",
        "clean_title": "Electricity Demand Forecasting",
        "category": "Forecasting and Risk"
    },
    "📈 Electricity Supply Forecasting & Reserves": {
        "lucide": "trending-up",
        "material": ":material/analytics:",
        "clean_title": "Supply Forecasting & Reserves",
        "category": "Forecasting and Risk"
    },
    "⚡ Power Interruption Analytics & Risk Prediction": {
        "lucide": "chart-no-axes-combined",
        "material": ":material/bar_chart:",
        "clean_title": "Interruption Analytics & Risk",
        "category": "Grid Intelligence"
    },
    "🌡️ External Factors & Supply Constraints": {
        "lucide": "database",
        "material": ":material/database:",
        "clean_title": "External Factors & Constraints",
        "category": "External Factors"
    },
    "🏛️ Provincial Electricity Monitoring": {
        "lucide": "building-2",
        "material": ":material/apartment:",
        "clean_title": "Provincial Electricity Monitoring",
        "category": "Electricity Monitoring"
    },
    "🗺️ Interactive Geospatial Intelligence Map": {
        "lucide": "map",
        "material": ":material/public:",
        "clean_title": "Interactive Geospatial Map",
        "category": "Grid Intelligence"
    },
    "⚡ Current Brownout Monitoring": {
        "lucide": "radio",
        "material": ":material/sensors:",
        "clean_title": "Current Brownout Monitoring",
        "category": "Grid Intelligence"
    },
    "🏭 Daily GenCo & Power Plant Monitoring": {
        "lucide": "factory",
        "material": ":material/factory:",
        "clean_title": "GenCo Fleet & Plant Dispatch",
        "category": "Electricity Monitoring"
    },
    "🌦️ Weather & Heat Intelligence": {
        "lucide": "cloud-sun",
        "material": ":material/partly_cloudy_day:",
        "clean_title": "Weather & Heat Intelligence",
        "category": "External Factors"
    },
    "🔮 Integrated Shortage & Interruption Prediction": {
        "lucide": "flask-conical",
        "material": ":material/science:",
        "clean_title": "Integrated Shortage Prediction",
        "category": "Forecasting and Risk"
    }
}


def render_lucide_icon(
    name: str,
    size: int = 18,
    color: str = "currentColor",
    stroke_width: float = 1.75,
    class_name: str = ""
) -> str:
    """Renders a clean, accessible inline Lucide outline SVG icon."""
    path = LUCIDE_ICONS.get(name, LUCIDE_ICONS["activity"])
    classes = f"kislap-icon kislap-icon-{name} {class_name}".strip()
    return (
        f'<svg class="{classes}" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" stroke-width="{stroke_width}" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>'
    )


def get_module_icon_meta(page_str: str) -> Dict[str, str]:
    """Retrieves icon and title metadata for any KISLAP module name."""
    if page_str in MODULE_ICON_MAP:
        return MODULE_ICON_MAP[page_str]
    for k, v in MODULE_ICON_MAP.items():
        if v["clean_title"].lower() in page_str.lower():
            return v
    return {
        "lucide": "activity",
        "material": ":material/timeline:",
        "clean_title": page_str,
        "category": "Overview"
    }


def format_sidebar_nav_label(page_str: str) -> str:
    """
    Formats the radio navigation label with a clean outline Material Symbol and human-readable title.
    Preserves original session state value while transforming UI presentation.
    """
    meta = get_module_icon_meta(page_str)
    return f"{meta['material']}  {meta['clean_title']}"



# ==============================================================================
# 3. GLOBAL CSS GENERATOR (STREAMLIT & RESPONSIVENESS INJECTOR)
# ==============================================================================

def get_kislap_design_system_css(substation_bg_base64: Optional[str] = None) -> str:
    """
    Generates the complete KISLAP Design System master CSS.
    Includes:
    - Color tokens & CSS variables
    - Typographic scale & font smoothing
    - Responsive layout constraints (Desktop, Tablet, Mobile)
    - Sidebar navigation enhancements
    - Standardized card, panel, and badge classes
    - Subtle technical background grid patterns
    """
    bg_rule = ""
    if substation_bg_base64:
        bg_rule = f"url('data:image/jpeg;base64,{substation_bg_base64}') no-repeat center top fixed !important;"
    else:
        bg_rule = "none;"

    return f"""
<style>
    /* --------------------------------------------------------------------------
       1. CSS Custom Properties / Design Tokens
       -------------------------------------------------------------------------- */
    :root {{
        --kislap-deep-midnight: {COLOR_DEEP_MIDNIGHT};
        --kislap-slate-navy: {COLOR_SLATE_NAVY};
        --kislap-dark-steel-blue: {COLOR_DARK_STEEL_BLUE};
        --kislap-elevated-panels: {COLOR_ELEVATED_PANELS};
        --kislap-muted-blue-gray: {COLOR_MUTED_BLUE_GRAY};
        --kislap-cyan: {COLOR_CYAN};
        --kislap-teal: {COLOR_TEAL};
        --kislap-violet: {COLOR_VIOLET};
        --kislap-amber: {COLOR_AMBER};
        --kislap-electric-blue: {COLOR_ELECTRIC_BLUE};
        --kislap-primary-text: {COLOR_PRIMARY_TEXT};
        --kislap-secondary-text: {COLOR_SECONDARY_TEXT};
        --kislap-muted-text: {COLOR_MUTED_TEXT};
        --kislap-normal: {COLOR_NORMAL};
        --kislap-success: {COLOR_SUCCESS};
        --kislap-warning: {COLOR_WARNING};
        --kislap-critical: {COLOR_CRITICAL};
        --kislap-font-ui: {FONT_STACK_UI};
        --kislap-font-code: {FONT_STACK_CODE};
    }}

    /* --------------------------------------------------------------------------
       2. Global Canvas & Typography Reset
       -------------------------------------------------------------------------- */
    html, body, .stApp {{
        background: linear-gradient(180deg, rgba(17, 24, 39, 0.45) 0%, rgba(23, 36, 58, 0.55) 35%, rgba(17, 24, 39, 0.85) 100%),
                    {bg_rule}
        background-color: {COLOR_DEEP_MIDNIGHT} !important;
        background-size: cover !important;
        color: {COLOR_PRIMARY_TEXT} !important;
        font-family: var(--kislap-font-ui);
        -webkit-font-smoothing: antialiased;
        -moz-osx-font-smoothing: grayscale;
        text-rendering: optimizeLegibility;
        overflow-x: hidden;
    }}

    header[data-testid="stHeader"] {{
        background: transparent !important;
    }}

    /* Technical grid surface overlay */
    .stApp::before {{
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-image: radial-gradient(rgba(54, 197, 232, 0.035) 1px, transparent 1px);
        background-size: 24px 24px;
        pointer-events: none;
        z-index: 0;
    }}

    /* Main Container Padding & Viewport Width */
    .block-container {{
        position: relative;
        z-index: 1;
        padding-top: 1.5rem !important;
        padding-bottom: 3.5rem !important;
        padding-left: clamp(1.0rem, 3.0vw, 2.5rem) !important;
        padding-right: clamp(1.0rem, 3.0vw, 2.5rem) !important;
        max-width: 100% !important;
    }}

    h1, h2, h3, h4, h5, h6 {{
        color: {COLOR_PRIMARY_TEXT} !important;
        font-family: var(--kislap-font-ui);
        font-weight: 750;
        letter-spacing: -0.25px;
    }}
    p, span, label {{
        color: {COLOR_SECONDARY_TEXT};
        font-family: var(--kislap-font-ui);
    }}

    /* --------------------------------------------------------------------------
       3. Sidebar Navigation & Category Styling
       -------------------------------------------------------------------------- */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {COLOR_SLATE_NAVY} 0%, {COLOR_DEEP_MIDNIGHT} 100%) !important;
        border-right: 1px solid {COLOR_MUTED_BLUE_GRAY} !important;
        box-shadow: 4px 0 20px rgba(17, 24, 39, 0.55) !important;
    }}

    section[data-testid="stSidebar"] .stMarkdown h1, 
    section[data-testid="stSidebar"] .stMarkdown h2, 
    section[data-testid="stSidebar"] .stMarkdown h3 {{
        color: {COLOR_PRIMARY_TEXT} !important;
    }}

    section[data-testid="stSidebar"] .stMarkdown p {{
        color: {COLOR_SECONDARY_TEXT} !important;
    }}

    /* Hide standard circular radio indicator in sidebar */
    section[data-testid="stSidebar"] div[role="radiogroup"] div.e1dm8mpf4,
    section[data-testid="stSidebar"] div[role="radiogroup"] input[type="radio"] {{
        display: none !important;
    }}

    /* Navigation Radio Items in Sidebar (Refined Navigation Button Architecture) */
    section[data-testid="stSidebar"] div[role="radiogroup"] label {{
        background: rgba(23, 36, 58, 0.45) !important;
        border: 1px solid rgba(52, 70, 94, 0.35) !important;
        border-left: 3px solid transparent !important;
        color: {COLOR_MUTED_TEXT} !important;
        border-radius: 6px !important;
        padding: 0.48rem 0.85rem !important;
        margin-bottom: 0.25rem !important;
        transition: all 0.16s cubic-bezier(0.16, 1, 0.3, 1) !important;
        box-shadow: none !important;
        display: flex !important;
        align-items: center !important;
        cursor: pointer !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label span.material-symbols-rounded {{
        font-size: 19px !important;
        color: {COLOR_ICON_INACTIVE} !important;
        margin-right: 0.65rem !important;
        vertical-align: middle !important;
        transition: color 0.16s ease !important;
        display: inline-flex !important;
        align-items: center !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
        background-color: {COLOR_DARK_STEEL_BLUE} !important;
        border-color: rgba(54, 197, 232, 0.45) !important;
        color: {COLOR_PRIMARY_TEXT} !important;
        transform: translateX(2px) !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover span.material-symbols-rounded {{
        color: {COLOR_ICON_HOVER} !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"],
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"],
    section[data-testid="stSidebar"] div[role="radiogroup"] div[data-selected="true"] label {{
        background: linear-gradient(90deg, rgba(54, 197, 232, 0.18) 0%, rgba(32, 51, 77, 0.65) 100%) !important;
        border: 1px solid rgba(54, 197, 232, 0.65) !important;
        border-left: 4px solid {COLOR_CYAN} !important;
        color: #FFFFFF !important;
        font-weight: 750 !important;
        box-shadow: 0 2px 10px rgba(54, 197, 232, 0.18) !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] span.material-symbols-rounded,
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] span.material-symbols-rounded,
    section[data-testid="stSidebar"] div[role="radiogroup"] div[data-selected="true"] label span.material-symbols-rounded {{
        color: {COLOR_CYAN} !important;
        filter: drop-shadow(0 0 4px rgba(54, 197, 232, 0.4)) !important;
    }}

    /* --------------------------------------------------------------------------
       4. Reusable Section Titles & Editorial Rules
       -------------------------------------------------------------------------- */
    .kislap-section-header, .section-header {{
        font-size: 1.18rem;
        font-weight: 750;
        color: {COLOR_CYAN};
        border-bottom: 1px solid {COLOR_MUTED_BLUE_GRAY};
        padding-bottom: 0.45rem;
        margin: 1.5rem 0 1.0rem 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        letter-spacing: -0.2px;
        position: relative;
    }}
    .kislap-section-header::after, .section-header::after {{
        content: "";
        position: absolute;
        bottom: -1px;
        left: 0;
        width: 68px;
        height: 2px;
        background: linear-gradient(90deg, {COLOR_CYAN} 0%, {COLOR_TEAL} 100%);
    }}
    .kislap-section-desc, .section-desc {{
        font-size: 0.84rem;
        color: {COLOR_SECONDARY_TEXT};
        margin-top: -0.55rem;
        margin-bottom: 1.0rem;
        line-height: 1.45;
    }}

    /* --------------------------------------------------------------------------
       5. Standardized KPI Card Deck (.kpi-card & div[data-testid="stMetric"])
       -------------------------------------------------------------------------- */
    .kpi-card {{
        background: linear-gradient(145deg, rgba(38, 54, 77, 0.94) 0%, rgba(32, 51, 77, 0.90) 100%);
        background-image: radial-gradient(rgba(54, 197, 232, 0.04) 1px, transparent 1px);
        background-size: 18px 18px;
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid {COLOR_MUTED_BLUE_GRAY};
        border-radius: 10px;
        padding: 1.05rem 1.25rem;
        box-shadow: 0 4px 16px rgba(17, 24, 39, 0.40);
        transition: transform 0.2s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.2s ease, box-shadow 0.2s ease;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        position: relative;
        overflow: hidden;
    }}
    .kpi-card:hover {{
        border-color: {COLOR_CYAN};
        transform: translateY(-2.5px);
        box-shadow: 0 8px 24px rgba(54, 197, 232, 0.22);
    }}
    .kpi-label {{
        font-size: 0.74rem;
        text-transform: uppercase;
        letter-spacing: 0.85px;
        color: {COLOR_SECONDARY_TEXT};
        font-weight: 700;
        margin-bottom: 0.3rem;
    }}
    .kpi-value {{
        font-size: clamp(1.5rem, 2.4vw, 1.95rem);
        font-weight: 800;
        color: {COLOR_PRIMARY_TEXT};
        line-height: 1.15;
        font-family: var(--kislap-font-ui);
    }}
    .kpi-subtext {{
        font-size: 0.75rem;
        color: {COLOR_MUTED_TEXT};
        margin-top: 0.4rem;
        line-height: 1.35;
    }}

    /* Streamlit Metric Override */
    div[data-testid="stMetric"] {{
        background: rgba(38, 54, 77, 0.90) !important;
        background-image: radial-gradient(rgba(54, 197, 232, 0.04) 1px, transparent 1px) !important;
        background-size: 18px 18px !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border: 1px solid {COLOR_MUTED_BLUE_GRAY} !important;
        border-left: 4px solid {COLOR_CYAN} !important;
        border-radius: 10px !important;
        padding: 0.95rem 1.2rem !important;
        box-shadow: 0 4px 16px rgba(17, 24, 39, 0.35) !important;
        transition: transform 0.2s ease, border-color 0.2s ease !important;
    }}
    div[data-testid="stMetric"]:hover {{
        border-color: {COLOR_CYAN} !important;
        transform: translateY(-2.5px) !important;
        box-shadow: 0 8px 24px rgba(54, 197, 232, 0.20) !important;
    }}
    div[data-testid="stMetric"] label {{
        font-size: 0.74rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.85px !important;
        color: {COLOR_SECONDARY_TEXT} !important;
    }}
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{
        font-size: clamp(1.5rem, 2.4vw, 1.95rem) !important;
        font-weight: 800 !important;
        color: {COLOR_PRIMARY_TEXT} !important;
        line-height: 1.15 !important;
    }}

    /* --------------------------------------------------------------------------
       6. Information Panels & Explanatory Boxes
       -------------------------------------------------------------------------- */
    .kislap-panel, .analytical-callout {{
        background: {COLOR_DARK_STEEL_BLUE};
        background-image: radial-gradient(rgba(54, 197, 232, 0.04) 1px, transparent 1px);
        background-size: 16px 16px;
        border: 1px solid {COLOR_MUTED_BLUE_GRAY};
        border-left: 4px solid {COLOR_CYAN};
        border-radius: 8px;
        padding: 0.85rem 1.15rem;
        margin: 0.65rem 0 1.15rem 0;
        font-size: 0.85rem;
        color: {COLOR_SECONDARY_TEXT};
        line-height: 1.55;
        box-shadow: 0 2px 8px rgba(17, 24, 39, 0.35);
    }}
    .kislap-panel-title {{
        font-size: 0.88rem;
        font-weight: 750;
        color: {COLOR_PRIMARY_TEXT};
        margin-bottom: 0.35rem;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }}
    .kislap-panel-footer {{
        border-top: 1px solid {COLOR_MUTED_BLUE_GRAY};
        margin-top: 0.55rem;
        padding-top: 0.45rem;
        font-size: 0.72rem;
        color: {COLOR_MUTED_TEXT};
    }}

    /* --------------------------------------------------------------------------
       7. Status Badges, Scope Indicators & Data Tags
       -------------------------------------------------------------------------- */
    .kislap-badge, .kislap-status-badge {{
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        font-size: 0.72rem;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 9999px;
        letter-spacing: 0.4px;
        text-transform: uppercase;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.25);
    }}
    .badge-scope {{
        background-color: rgba(66, 133, 244, 0.16);
        border: 1px solid rgba(66, 133, 244, 0.35);
        color: {COLOR_ELECTRIC_BLUE};
    }}
    .badge-telemetry {{
        background-color: rgba(74, 222, 128, 0.16);
        border: 1px solid rgba(74, 222, 128, 0.35);
        color: {COLOR_SUCCESS};
    }}
    .badge-normal {{
        background-color: rgba(54, 197, 232, 0.16);
        border: 1px solid rgba(54, 197, 232, 0.35);
        color: {COLOR_CYAN};
    }}
    .badge-warning {{
        background-color: rgba(244, 185, 66, 0.16);
        border: 1px solid rgba(244, 185, 66, 0.35);
        color: {COLOR_WARNING};
    }}
    .badge-critical {{
        background-color: rgba(248, 113, 113, 0.16);
        border: 1px solid rgba(248, 113, 113, 0.35);
        color: {COLOR_CRITICAL};
    }}

    /* Pulse Dots */
    @keyframes pulse-lime {{
        0% {{ box-shadow: 0 0 0 0 rgba(74, 222, 128, 0.6); }}
        70% {{ box-shadow: 0 0 0 6px rgba(74, 222, 128, 0); }}
        100% {{ box-shadow: 0 0 0 0 rgba(74, 222, 128, 0); }}
    }}
    @keyframes pulse-amber {{
        0% {{ box-shadow: 0 0 0 0 rgba(244, 185, 66, 0.6); }}
        70% {{ box-shadow: 0 0 0 6px rgba(244, 185, 66, 0); }}
        100% {{ box-shadow: 0 0 0 0 rgba(244, 185, 66, 0); }}
    }}
    @keyframes pulse-red {{
        0% {{ box-shadow: 0 0 0 0 rgba(248, 113, 113, 0.6); }}
        70% {{ box-shadow: 0 0 0 6px rgba(248, 113, 113, 0); }}
        100% {{ box-shadow: 0 0 0 0 rgba(248, 113, 113, 0); }}
    }}
    .pulse-dot-lime {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: {COLOR_SUCCESS};
        display: inline-block;
        animation: pulse-lime 2s infinite;
        vertical-align: middle;
        margin-right: 5px;
    }}
    .pulse-dot-amber {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: {COLOR_WARNING};
        display: inline-block;
        animation: pulse-amber 2s infinite;
        vertical-align: middle;
        margin-right: 5px;
    }}
    .pulse-dot-red {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: {COLOR_CRITICAL};
        display: inline-block;
        animation: pulse-red 2s infinite;
        vertical-align: middle;
        margin-right: 5px;
    }}

    /* --------------------------------------------------------------------------
       8. Form Inputs, Selectboxes, Tabs & DataFrames
       -------------------------------------------------------------------------- */
    div[data-testid="stSelectbox"] > div,
    div[data-testid="stNumberInput"] > div,
    div[data-testid="stTextInput"] > div {{
        background-color: {COLOR_DARK_STEEL_BLUE} !important;
        border: 1px solid {COLOR_MUTED_BLUE_GRAY} !important;
        border-radius: 8px !important;
        color: {COLOR_PRIMARY_TEXT} !important;
        box-shadow: 0 1px 3px rgba(17, 24, 39, 0.3) !important;
    }}
    div[data-testid="stSelectbox"] label,
    div[data-testid="stNumberInput"] label,
    div[data-testid="stTextInput"] label {{
        color: {COLOR_SECONDARY_TEXT} !important;
        font-weight: 600 !important;
    }}

    /* --------------------------------------------------------------------------
       8. Reengineered Button Design System (Primary, Secondary, Ghost, Icon-Only)
       -------------------------------------------------------------------------- */
    /* Universal Button Reset & Base Alignment */
    button[data-testid^="baseButton"], 
    div.stButton > button, 
    div.stDownloadButton > button,
    .kislap-btn {{
        font-family: var(--kislap-font-ui) !important;
        border-radius: 6px !important;
        font-weight: 650 !important;
        font-size: 0.84rem !important;
        padding: 0.48rem 1.0rem !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 0.45rem !important;
        letter-spacing: 0.2px !important;
        line-height: 1.25 !important;
        transition: all 0.15s cubic-bezier(0.16, 1, 0.3, 1) !important;
        cursor: pointer !important;
        text-decoration: none !important;
        outline: none !important;
    }}

    /* Material Symbols & Lucide SVGs Inside Buttons */
    button[data-testid^="baseButton"] span.material-symbols-rounded,
    div.stButton > button span.material-symbols-rounded,
    div.stDownloadButton > button span.material-symbols-rounded {{
        font-size: 18px !important;
        line-height: 1 !important;
        vertical-align: middle !important;
        margin-right: 0.25rem !important;
        display: inline-flex !important;
        align-items: center !important;
    }}
    .kislap-icon {{
        display: inline-block;
        vertical-align: -0.15em;
        flex-shrink: 0;
        stroke-width: 1.75;
    }}
    .kislap-icon-sm {{ width: 14px; height: 14px; }}
    .kislap-icon-md {{ width: 18px; height: 18px; }}
    .kislap-icon-lg {{ width: 22px; height: 22px; }}

    /* PRIMARY BUTTONS: For important actions, solid cyan fill, high-contrast text */
    button[data-testid="baseButton-primary"],
    button[kind="primary"],
    .kislap-btn-primary {{
        background: {COLOR_BTN_PRIMARY_BG} !important;
        color: {COLOR_BTN_PRIMARY_TEXT} !important;
        border: 1px solid {COLOR_BTN_PRIMARY_BG} !important;
        font-weight: 750 !important;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.35) !important;
    }}
    button[data-testid="baseButton-primary"] p,
    button[kind="primary"] p,
    button[data-testid="baseButton-primary"] span,
    button[kind="primary"] span,
    .kislap-btn-primary span {{
        color: {COLOR_BTN_PRIMARY_TEXT} !important;
        font-weight: 750 !important;
    }}
    button[data-testid="baseButton-primary"]:hover,
    button[kind="primary"]:hover,
    .kislap-btn-primary:hover {{
        background: {COLOR_BTN_PRIMARY_HOVER} !important;
        border-color: {COLOR_BTN_PRIMARY_HOVER} !important;
        color: {COLOR_BTN_PRIMARY_TEXT} !important;
        box-shadow: 0 4px 14px rgba(54, 197, 232, 0.40) !important;
        transform: translateY(-1px) !important;
    }}
    button[data-testid="baseButton-primary"]:active,
    button[kind="primary"]:active,
    .kislap-btn-primary:active {{
        background: #20A8CC !important;
        transform: scale(0.98) !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.4) !important;
    }}
    button[data-testid="baseButton-primary"]:focus-visible,
    button[kind="primary"]:focus-visible,
    .kislap-btn-primary:focus-visible {{
        outline: 2px solid {COLOR_CYAN} !important;
        outline-offset: 2px !important;
    }}

    /* SECONDARY BUTTONS: For supporting actions, dark navy slate fill, subtle border */
    button[data-testid="baseButton-secondary"],
    button[kind="secondary"],
    div.stButton > button,
    .kislap-btn-secondary {{
        background: linear-gradient(145deg, {COLOR_SLATE_NAVY} 0%, {COLOR_DARK_STEEL_BLUE} 100%) !important;
        color: {COLOR_PRIMARY_TEXT} !important;
        border: 1px solid {COLOR_MUTED_BLUE_GRAY} !important;
        box-shadow: 0 1px 3px rgba(17, 24, 39, 0.4) !important;
    }}
    button[data-testid="baseButton-secondary"] p,
    button[kind="secondary"] p,
    div.stButton > button p {{
        color: {COLOR_PRIMARY_TEXT} !important;
    }}
    button[data-testid="baseButton-secondary"]:hover,
    button[kind="secondary"]:hover,
    div.stButton > button:hover,
    .kislap-btn-secondary:hover {{
        background: {COLOR_ELEVATED_PANELS} !important;
        border-color: {COLOR_CYAN} !important;
        color: #FFFFFF !important;
        box-shadow: 0 3px 10px rgba(17, 24, 39, 0.6) !important;
        transform: translateY(-1px) !important;
    }}
    button[data-testid="baseButton-secondary"]:hover p,
    button[kind="secondary"]:hover p,
    div.stButton > button:hover p {{
        color: #FFFFFF !important;
    }}
    button[data-testid="baseButton-secondary"]:active,
    button[kind="secondary"]:active,
    div.stButton > button:active,
    .kislap-btn-secondary:active {{
        background: {COLOR_SLATE_NAVY} !important;
        transform: scale(0.98) !important;
    }}
    button[data-testid="baseButton-secondary"]:focus-visible,
    button[kind="secondary"]:focus-visible,
    div.stButton > button:focus-visible,
    .kislap-btn-secondary:focus-visible {{
        outline: 2px solid {COLOR_CYAN} !important;
        outline-offset: 2px !important;
    }}

    /* DOWNLOAD / EXPORT BUTTONS: Technical dataset export styling */
    div.stDownloadButton > button,
    .kislap-btn-download {{
        background: linear-gradient(145deg, rgba(23, 36, 58, 0.95) 0%, rgba(32, 51, 77, 0.85) 100%) !important;
        border: 1px solid {COLOR_MUTED_BLUE_GRAY} !important;
        border-left: 3px solid {COLOR_CYAN} !important;
        color: {COLOR_PRIMARY_TEXT} !important;
        font-weight: 700 !important;
        font-size: 0.82rem !important;
        box-shadow: 0 2px 8px rgba(17, 24, 39, 0.35) !important;
    }}
    div.stDownloadButton > button:hover,
    .kislap-btn-download:hover {{
        background: rgba(54, 197, 232, 0.12) !important;
        border-color: {COLOR_CYAN} !important;
        border-left-color: {COLOR_CYAN} !important;
        color: {COLOR_CYAN} !important;
        box-shadow: 0 4px 14px rgba(54, 197, 232, 0.28) !important;
        transform: translateY(-1px) !important;
    }}
    div.stDownloadButton > button:hover p,
    .kislap-btn-download:hover p {{
        color: {COLOR_CYAN} !important;
    }}

    /* GHOST BUTTONS: Lightweight utility actions, borderless until hovered */
    .kislap-btn-ghost {{
        background: transparent !important;
        color: {COLOR_BTN_GHOST_TEXT} !important;
        border: 1px solid transparent !important;
        border-radius: 6px !important;
        padding: 0.42rem 0.85rem !important;
        box-shadow: none !important;
        transition: all 0.15s ease !important;
    }}
    .kislap-btn-ghost:hover {{
        background: rgba(54, 197, 232, 0.08) !important;
        border-color: rgba(54, 197, 232, 0.25) !important;
        color: {COLOR_CYAN} !important;
    }}
    .kislap-btn-ghost:focus-visible {{
        outline: 2px solid {COLOR_CYAN} !important;
        outline-offset: 2px !important;
    }}

    /* ICON-ONLY BUTTONS: Compact square utility controls */
    .kislap-btn-icon {{
        width: 34px !important;
        height: 34px !important;
        min-width: 34px !important;
        padding: 0 !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        border-radius: 6px !important;
        background: {COLOR_SLATE_NAVY} !important;
        border: 1px solid {COLOR_MUTED_BLUE_GRAY} !important;
        color: {COLOR_ICON_INACTIVE} !important;
        transition: all 0.15s ease !important;
    }}
    .kislap-btn-icon:hover {{
        background: {COLOR_DARK_STEEL_BLUE} !important;
        border-color: {COLOR_CYAN} !important;
        color: {COLOR_CYAN} !important;
    }}
    .kislap-btn-icon:focus-visible {{
        outline: 2px solid {COLOR_CYAN} !important;
        outline-offset: 2px !important;
    }}

    /* BUTTON SIZING STANDARDS */
    .kislap-btn-sm {{
        height: 28px !important;
        font-size: 0.76rem !important;
        padding: 0.25rem 0.65rem !important;
    }}
    .kislap-btn-md {{
        height: 36px !important;
        font-size: 0.84rem !important;
        padding: 0.45rem 0.95rem !important;
    }}
    .kislap-btn-lg {{
        height: 44px !important;
        font-size: 0.94rem !important;
        padding: 0.60rem 1.35rem !important;
    }}

    /* DISABLED BUTTON STATES */
    button:disabled,
    button[disabled],
    button[data-testid^="baseButton"]:disabled,
    div.stButton > button:disabled,
    div.stDownloadButton > button:disabled,
    .kislap-btn:disabled {{
        opacity: 0.40 !important;
        cursor: not-allowed !important;
        pointer-events: none !important;
        box-shadow: none !important;
        transform: none !important;
        border-color: {COLOR_DARK_STEEL_BLUE} !important;
    }}

    button[data-baseweb="tab"] {{
        background-color: transparent !important;
        color: {COLOR_MUTED_TEXT} !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        padding: 0.55rem 1.1rem !important;
        border-radius: 6px 6px 0 0 !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {COLOR_CYAN} !important;
        border-bottom: 2px solid {COLOR_CYAN} !important;
        background-color: rgba(54, 197, 232, 0.12) !important;
    }}

    div[data-testid="stDataFrame"] {{
        background-color: rgba(38, 54, 77, 0.88) !important;
        border: 1px solid {COLOR_MUTED_BLUE_GRAY} !important;
        border-radius: 8px !important;
        padding: 0.3rem !important;
        box-shadow: 0 4px 16px rgba(17, 24, 39, 0.35) !important;
    }}

    div[data-testid="stExpander"] {{
        background-color: rgba(38, 54, 77, 0.88) !important;
        border: 1px solid {COLOR_MUTED_BLUE_GRAY} !important;
        border-radius: 8px !important;
        box-shadow: 0 2px 8px rgba(17, 24, 39, 0.35) !important;
    }}

    /* Custom Scrollbars */
    ::-webkit-scrollbar {{
        width: 7px;
        height: 7px;
    }}
    ::-webkit-scrollbar-track {{
        background: {COLOR_DEEP_MIDNIGHT};
    }}
    ::-webkit-scrollbar-thumb {{
        background: {COLOR_MUTED_BLUE_GRAY};
        border-radius: 4px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: {COLOR_CYAN};
    }}

    /* --------------------------------------------------------------------------
       9. Responsive Layout Rules (Desktop, Tablet, Mobile)
       -------------------------------------------------------------------------- */
    @media (max-width: 992px) {{
        .block-container {{
            padding-left: 1.0rem !important;
            padding-right: 1.0rem !important;
        }}
        .kislap-hero-header {{
            padding: 1.1rem 1.25rem !important;
        }}
        .kislap-hero-telemetry-hud {{
            min-width: 100% !important;
            margin-top: 0.8rem !important;
        }}
        .kpi-value {{
            font-size: 1.55rem !important;
        }}
        .js-plotly-plot, .plotly, .plot-container {{
            max-width: 100% !important;
        }}
        div[data-testid="stDataFrame"] {{
            overflow-x: auto !important;
            -webkit-overflow-scrolling: touch;
        }}
    }}

    @media (max-width: 768px) {{
        [data-testid="column"] {{
            min-width: 100% !important;
            margin-bottom: 0.65rem;
        }}
        button[data-baseweb="tab"] {{
            white-space: normal !important;
            padding: 0.45rem 0.75rem !important;
            font-size: 0.82rem !important;
        }}
    }}

    @media (max-width: 640px) {{
        .kislap-hero-title {{
            font-size: 1.65rem !important;
        }}
        .kislap-hero-module-tag {{
            font-size: 0.95rem !important;
        }}
        .kislap-hero-badges-row {{
            gap: 0.3rem !important;
        }}
        .kpi-card {{
            padding: 0.85rem 1.0rem !important;
        }}
        .kpi-value {{
            font-size: 1.35rem !important;
        }}
        .section-header {{
            font-size: 1.05rem !important;
        }}
        div[data-testid="stExpander"] details summary {{
            font-size: 0.85rem !important;
            word-break: break-word;
        }}
    }}
</style>
"""


# ==============================================================================
# 4. PLOTLY VISUALIZATION THEME STYLIZER
# ==============================================================================

def style_plotly_kislap(fig: go.Figure, height: int = 420) -> go.Figure:
    """
    Applies the KISLAP Editorial Energy Intelligence design theme to a Plotly figure.
    Enforces the master colorway, dark slate surfaces, subtle gridlines, and typography.
    """
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(23, 36, 58, 0.82)",       # Slate Navy
        plot_bgcolor="rgba(32, 51, 77, 0.88)",        # Dark Steel Blue
        height=height,
        margin=dict(l=45, r=25, t=55, b=45),
        colorway=[
            COLOR_CYAN,
            COLOR_TEAL,
            COLOR_VIOLET,
            COLOR_AMBER,
            COLOR_ELECTRIC_BLUE,
            COLOR_SUCCESS,
            COLOR_CRITICAL
        ],
        font=dict(
            family=FONT_STACK_UI,
            color=COLOR_PRIMARY_TEXT,
            size=11
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(23, 36, 58, 0.92)",
            bordercolor=COLOR_MUTED_BLUE_GRAY,
            borderwidth=1,
            font=dict(size=10.5, color=COLOR_PRIMARY_TEXT)
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor="rgba(52, 70, 94, 0.45)",
            linecolor=COLOR_MUTED_BLUE_GRAY,
            tickcolor=COLOR_MUTED_BLUE_GRAY,
            tickfont=dict(color=COLOR_SECONDARY_TEXT, size=10)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(52, 70, 94, 0.45)",
            linecolor=COLOR_MUTED_BLUE_GRAY,
            tickcolor=COLOR_MUTED_BLUE_GRAY,
            tickfont=dict(color=COLOR_SECONDARY_TEXT, size=10)
        ),
        hoverlabel=dict(
            bgcolor=COLOR_SLATE_NAVY,
            bordercolor=COLOR_CYAN,
            font=dict(family=FONT_STACK_UI, size=11.5, color=COLOR_PRIMARY_TEXT)
        )
    )
    return fig


# ==============================================================================
# 5. REUSABLE UI COMPONENT RENDERERS
# ==============================================================================

def clean_html(html_str: str) -> str:
    """
    Strips leading/trailing whitespace from each line of HTML and removes standalone HTML comments
    to prevent Markdown parsers from interpreting indented HTML lines as code blocks.
    """
    lines = []
    for line in html_str.splitlines():
        trimmed = line.strip()
        if trimmed and not (trimmed.startswith("<!--") and trimmed.endswith("-->")):
            lines.append(trimmed)
    return "\n".join(lines)


def render_section_heading(
    title: str,
    subtitle: Optional[str] = None,
    badge: Optional[str] = None,
    icon: Optional[str] = None
) -> str:
    """Renders a standardized section heading with technical underline, Lucide/custom icon, and metadata."""
    icon_str = ""
    if icon:
        if icon in LUCIDE_ICONS:
            icon_str = f"{render_lucide_icon(icon, size=18, color=COLOR_CYAN)} "
        else:
            icon_str = f"<span>{icon}</span> "
    badge_html = f'<span style="font-size: 0.68rem; font-weight: 700; background: {COLOR_DARK_STEEL_BLUE}; border: 1px solid {COLOR_MUTED_BLUE_GRAY}; color: {COLOR_CYAN}; padding: 2px 7px; border-radius: 4px; margin-left: auto;">{badge}</span>' if badge else ""
    desc_html = f'<div class="kislap-section-desc">{subtitle}</div>' if subtitle else ""

    return f"""
    <div class="kislap-section-header">
        {icon_str}{title}
        {badge_html}
    </div>
    {desc_html}
    """


def render_info_panel(
    title: str,
    content: str,
    variant: str = "info",
    icon: str = "info",
    footer: Optional[str] = None
) -> str:
    """
    Renders an elevated technical information panel.
    variant: 'info' (cyan), 'success' (green), 'warning' (amber), 'critical' (red)
    """
    border_accent = {
        "info": COLOR_CYAN,
        "success": COLOR_SUCCESS,
        "warning": COLOR_WARNING,
        "critical": COLOR_CRITICAL
    }.get(variant.lower(), COLOR_CYAN)

    if icon in LUCIDE_ICONS:
        icon_html = render_lucide_icon(icon, size=18, color=border_accent)
    else:
        icon_html = f"<span>{icon}</span>"

    footer_html = f'<div class="kislap-panel-footer">{footer}</div>' if footer else ""

    return f"""
    <div class="kislap-panel" style="border-left-color: {border_accent};">
        <div class="kislap-panel-title">
            {icon_html} <span>{title}</span>
        </div>
        <div>{content}</div>
        {footer_html}
    </div>
    """


def render_status_badge(label: str, status: str = "normal", pulse: bool = True) -> str:
    """Renders a standardized pill status badge."""
    badge_classes = {
        "normal": "badge-normal",
        "success": "badge-telemetry",
        "warning": "badge-warning",
        "critical": "badge-critical",
        "scope": "badge-scope"
    }
    cls = badge_classes.get(status.lower(), "badge-normal")

    pulse_cls = "pulse-dot-lime" if status.lower() in ["success", "telemetry"] else "pulse-dot-amber" if status.lower() in ["warning", "caution"] else "pulse-dot-red" if status.lower() in ["critical", "danger"] else ""
    pulse_html = f'<span class="{pulse_cls}"></span>' if (pulse and pulse_cls) else ""

    return f'<span class="kislap-badge {cls}">{pulse_html}{label}</span>'


def render_data_source_tag(
    source_name: str,
    classification: str = "Verified Telemetry",
    coverage: Optional[str] = None
) -> str:
    """Renders a standardized data source provenance badge with outline database icon."""
    cov_str = f" • {coverage}" if coverage else ""
    db_icon = render_lucide_icon("database", size=13, color=COLOR_CYAN)
    return f"""
    <div style="font-size: 0.67rem; color: {COLOR_CYAN}; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; display: inline-flex; align-items: center; gap: 0.35rem; background: {COLOR_DARK_STEEL_BLUE}; border: 1px solid {COLOR_MUTED_BLUE_GRAY}; padding: 2px 7px; border-radius: 4px;">
        {db_icon} {source_name} ({classification}{cov_str})
    </div>
    """


def render_explanatory_note(
    text: str,
    note_type: str = "methodology",
    title: Optional[str] = None
) -> str:
    """Renders a standardized explanatory note box for research transparency with Lucide outline icons."""
    type_lucide = {
        "methodology": "flask-conical",
        "compliance": "shield-check",
        "datagap": "info",
        "disclaimer": "scale"
    }
    lucide_name = type_lucide.get(note_type.lower(), "info")
    icon_svg = render_lucide_icon(lucide_name, size=16, color=COLOR_TEAL)
    title_str = title if title else note_type.capitalize() + " Transparency Note"

    return f"""
    <div class="kislap-panel" style="border-left-color: {COLOR_TEAL}; margin: 0.5rem 0;">
        <div class="kislap-panel-title" style="color: {COLOR_TEAL};">
            {icon_svg} <span>{title_str}</span>
        </div>
        <div style="font-size: 0.80rem; color: {COLOR_SECONDARY_TEXT}; line-height: 1.45;">{text}</div>
    </div>
    """


def render_button_html(
    label: str,
    icon: Optional[str] = None,
    variant: str = "primary",
    size: str = "md",
    href: Optional[str] = None,
    extra_class: str = "",
    disabled: bool = False
) -> str:
    """
    Renders a distinctive, accessible custom KISLAP button in HTML.
    variant: 'primary', 'secondary', 'ghost', 'download'
    size: 'sm', 'md', 'lg'
    """
    size_cls = f"kislap-btn-{size}"
    variant_cls = f"kislap-btn-{variant}"
    dis_attr = 'aria-disabled="true" disabled' if disabled else ""
    
    icon_html = ""
    if icon:
        if icon in LUCIDE_ICONS:
            icon_color = COLOR_BTN_PRIMARY_TEXT if variant == "primary" else COLOR_CYAN if variant in ["ghost", "download"] else "currentColor"
            icon_html = f"{render_lucide_icon(icon, size=16 if size == 'sm' else 18, color=icon_color)} "
        else:
            icon_html = f"<span>{icon}</span> "

    tag = "a" if href else "button"
    href_attr = f'href="{href}"' if href else 'type="button"'

    return f"""<{tag} {href_attr} class="kislap-btn {variant_cls} {size_cls} {extra_class}" {dis_attr}>{icon_html}<span>{label}</span></{tag}>"""


def render_icon_button_html(
    icon: str,
    tooltip: Optional[str] = None,
    variant: str = "ghost",
    size: str = "md",
    href: Optional[str] = None,
    extra_class: str = "",
    disabled: bool = False
) -> str:
    """
    Renders a compact square icon-only button with equal width & height.
    variant: 'primary', 'secondary', 'ghost'
    size: 'sm', 'md', 'lg'
    """
    variant_cls = f"kislap-btn-{variant}"
    title_attr = f'title="{tooltip}" aria-label="{tooltip}"' if tooltip else ""
    dis_attr = 'aria-disabled="true" disabled' if disabled else ""
    tag = "a" if href else "button"
    href_attr = f'href="{href}"' if href else 'type="button"'

    icon_color = COLOR_BTN_PRIMARY_TEXT if variant == "primary" else COLOR_CYAN if variant == "ghost" else COLOR_ICON_INACTIVE
    icon_svg = render_lucide_icon(icon, size=16 if size == "sm" else 18, color=icon_color)

    return f"""<{tag} {href_attr} class="kislap-btn-icon {variant_cls} {extra_class}" {title_attr} {dis_attr}>{icon_svg}</{tag}>"""
