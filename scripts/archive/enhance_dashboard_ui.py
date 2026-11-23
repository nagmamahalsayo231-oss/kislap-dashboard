"""
scripts/enhance_dashboard_ui.py - Professional UI/UX & Visual Design Enhancement for KISLAP
Applies consistent Dark Navy / Electric Blue theme, executive command layout,
standardized KPI cards, and refined Plotly styling.
"""

import os
import re

APP_PATH = "app.py"
SRC_APP_PATH = "src/app.py"

# Enhanced CSS Block
ENHANCED_CSS = """
<style>
    /* ==========================================================================
       KISLAP DESIGN SYSTEM — DARK NAVY & ELECTRIC BLUE OPERATIONS CENTER
       ========================================================================== */
    
    /* Root App Background & Font Settings */
    .stApp {
        background-color: #080E21;
        color: #F8FAFC;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    /* Sleek Custom Scrollbars */
    ::-webkit-scrollbar {
        width: 7px;
        height: 7px;
    }
    ::-webkit-scrollbar-track {
        background: #080E21;
    }
    ::-webkit-scrollbar-thumb {
        background: #1E2D5A;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #00F0FF;
    }

    /* Sidebar Operations Console Styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0C142A 0%, #080E21 100%) !important;
        border-right: 1px solid #1A284D !important;
    }
    section[data-testid="stSidebar"] .stMarkdown h1, 
    section[data-testid="stSidebar"] .stMarkdown h2, 
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #38BDF8 !important;
        letter-spacing: -0.3px;
    }
    
    /* Navigation Radio Items in Sidebar */
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background-color: transparent;
        padding: 0.45rem 0.75rem;
        border-radius: 8px;
        margin-bottom: 0.2rem;
        transition: all 0.15s ease-in-out;
        border: 1px solid transparent;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background-color: rgba(56, 189, 248, 0.08);
        border-color: rgba(56, 189, 248, 0.2);
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] {
        background: linear-gradient(90deg, rgba(0, 240, 255, 0.12) 0%, rgba(56, 189, 248, 0.04) 100%);
        border-left: 3px solid #00F0FF !important;
        border-color: rgba(0, 240, 255, 0.3);
    }

    /* Brand Header Console Box */
    .brand-container {
        padding: 1.25rem 1.6rem;
        background: linear-gradient(135deg, #0F1A36 0%, #14224A 100%);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 12px;
        margin-bottom: 1.4rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.45);
    }
    .brand-title {
        font-size: 2.15rem;
        font-weight: 800;
        letter-spacing: -0.5px;
        color: #00F0FF;
        margin: 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .brand-subtitle {
        font-size: 0.92rem;
        color: #94A3B8;
        margin-top: 0.35rem;
        line-height: 1.4;
    }
    .scope-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        background-color: rgba(2, 132, 199, 0.25);
        border: 1px solid rgba(56, 189, 248, 0.4);
        color: #E0F2FE;
        font-size: 0.72rem;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 9999px;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        margin-top: 0.45rem;
    }

    /* Standardized Operations KPI Card System */
    .kpi-card {
        background: linear-gradient(180deg, #101B37 0%, #0C152B 100%);
        border: 1px solid rgba(56, 189, 248, 0.16);
        border-radius: 10px;
        padding: 1rem 1.2rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.32);
        transition: transform 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .kpi-card:hover {
        border-color: #00F0FF;
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 240, 255, 0.18);
    }
    .kpi-label {
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.85px;
        color: #94A3B8;
        font-weight: 700;
        margin-bottom: 0.3rem;
    }
    .kpi-value {
        font-size: 1.85rem;
        font-weight: 800;
        color: #FFFFFF;
        line-height: 1.15;
    }
    .kpi-subtext {
        font-size: 0.75rem;
        color: #64748B;
        margin-top: 0.4rem;
        line-height: 1.35;
    }

    /* Native Streamlit Metric Styling */
    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, #101B37 0%, #0C152B 100%) !important;
        border: 1px solid rgba(56, 189, 248, 0.16) !important;
        border-left: 4px solid #38BDF8 !important;
        border-radius: 10px !important;
        padding: 0.9rem 1.15rem !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.3) !important;
        transition: transform 0.15s ease, border-color 0.15s ease !important;
    }
    div[data-testid="stMetric"]:hover {
        border-color: #00F0FF !important;
        transform: translateY(-2px) !important;
    }
    div[data-testid="stMetric"] label {
        font-size: 0.76rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.85px !important;
        color: #94A3B8 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        font-size: 1.85rem !important;
        font-weight: 800 !important;
        color: #FFFFFF !important;
        line-height: 1.15 !important;
    }

    /* Alert Banner Components */
    .alert-banner-normal {
        background: linear-gradient(90deg, rgba(16, 185, 129, 0.2) 0%, rgba(16, 185, 129, 0.04) 100%);
        border-left: 5px solid #10B981;
        border: 1px solid rgba(16, 185, 129, 0.25);
        border-left-width: 5px;
        border-radius: 9px;
        padding: 0.95rem 1.25rem;
        margin-bottom: 1.2rem;
    }
    .alert-banner-yellow {
        background: linear-gradient(90deg, rgba(245, 158, 11, 0.22) 0%, rgba(245, 158, 11, 0.05) 100%);
        border-left: 5px solid #F59E0B;
        border: 1px solid rgba(245, 158, 11, 0.3);
        border-left-width: 5px;
        border-radius: 9px;
        padding: 0.95rem 1.25rem;
        margin-bottom: 1.2rem;
    }
    .alert-banner-red {
        background: linear-gradient(90deg, rgba(239, 68, 68, 0.25) 0%, rgba(239, 68, 68, 0.06) 100%);
        border-left: 5px solid #EF4444;
        border: 1px solid rgba(239, 68, 68, 0.35);
        border-left-width: 5px;
        border-radius: 9px;
        padding: 0.95rem 1.25rem;
        margin-bottom: 1.2rem;
    }
    .alert-banner-insufficient {
        background: linear-gradient(90deg, rgba(100, 116, 139, 0.2) 0%, rgba(100, 116, 139, 0.04) 100%);
        border-left: 5px solid #64748B;
        border: 1px solid rgba(100, 116, 139, 0.25);
        border-left-width: 5px;
        border-radius: 9px;
        padding: 0.95rem 1.25rem;
        margin-bottom: 1.2rem;
    }
    .alert-title {
        font-size: 1.12rem;
        font-weight: 800;
        letter-spacing: 0.4px;
        margin-bottom: 0.25rem;
    }
    .alert-desc {
        font-size: 0.88rem;
        color: #E2E8F0;
        line-height: 1.45;
    }
    .disclaimer-text {
        font-size: 0.74rem;
        color: #94A3B8;
        font-style: italic;
        margin-top: 0.45rem;
    }

    /* Section Subheadings */
    .section-header {
        font-size: 1.2rem;
        font-weight: 700;
        color: #38BDF8;
        border-bottom: 1px solid #1E2D5A;
        padding-bottom: 0.45rem;
        margin: 1.4rem 0 1rem 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        letter-spacing: -0.2px;
    }

    /* Quick Navigation Pills Deck */
    .quick-nav-container {
        display: flex;
        gap: 0.6rem;
        flex-wrap: wrap;
        margin-bottom: 1.2rem;
    }

    /* Streamlit Tabs Polish */
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        color: #94A3B8 !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        padding: 0.55rem 1.1rem !important;
        border-radius: 6px 6px 0 0 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #00F0FF !important;
        border-bottom: 2px solid #00F0FF !important;
        background-color: rgba(0, 240, 255, 0.05) !important;
    }

    /* Buttons Styling */
    div.stButton > button, div.stDownloadButton > button {
        background: linear-gradient(135deg, #0284C7 0%, #0369A1 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(56, 189, 248, 0.5) !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        font-size: 0.84rem !important;
        padding: 0.45rem 0.95rem !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 2px 10px rgba(2, 132, 199, 0.25) !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background: linear-gradient(135deg, #0369A1 0%, #0284C7 100%) !important;
        border-color: #00F0FF !important;
        box-shadow: 0 4px 15px rgba(0, 240, 255, 0.4) !important;
        transform: translateY(-1px) !important;
    }

    /* Form Controls */
    div[data-testid="stSelectbox"] > div,
    div[data-testid="stNumberInput"] > div {
        background-color: #0C152B !important;
        border: 1px solid #1E2D5A !important;
        border-radius: 8px !important;
        color: #F8FAFC !important;
    }
</style>
"""

def update_app_py():
    with open(APP_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Replace CSS block
    css_start = content.find("<style>")
    css_end = content.find("</style>") + len("</style>")
    if css_start != -1 and css_end != -1:
        # Include outer triple quotes
        st_markdown_start = content.rfind("st.markdown(\"\"\"", 0, css_start)
        st_markdown_end = content.find("\"\"\", unsafe_allow_html=True)", css_end) + len("\"\"\", unsafe_allow_html=True)")
        old_css_full = content[st_markdown_start:st_markdown_end]
        new_css_full = f'st.markdown("""{ENHANCED_CSS}""", unsafe_allow_html=True)'
        content = content.replace(old_css_full, new_css_full, 1)
        print("CSS successfully modernized.")

    # 2. Add render_kpi_card helper if not already present
    if "def render_kpi_card(" not in content:
        helper_code = '''
# ---------------------------------------------------------------------------
# Reusable Standardized KPI Card Helper
# ---------------------------------------------------------------------------

def render_kpi_card(
    title: str,
    value: str,
    unit: str = "",
    subtext: str = "",
    status: str = "neutral",
    badge: Optional[str] = None
) -> str:
    """Renders a standardized, high-contrast operations KPI card."""
    border_colors = {
        "normal": "#10B981",
        "success": "#10B981",
        "warning": "#F59E0B",
        "caution": "#F59E0B",
        "danger": "#EF4444",
        "critical": "#EF4444",
        "info": "#00F0FF",
        "neutral": "#38BDF8",
        "slate": "#64748B"
    }
    b_color = border_colors.get(status.lower(), "#38BDF8")
    
    badge_html = f\'<span style="font-size: 0.68rem; font-weight: 700; background: rgba(255,255,255,0.08); padding: 2px 6px; border-radius: 4px; color: {b_color};">{badge}</span>\' if badge else ""
    unit_html = f\'<span style="font-size: 0.92rem; font-weight: 500; color: #94A3B8; margin-left: 0.25rem;">{unit}</span>\' if unit else ""
    
    return f"""
    <div class="kpi-card" style="border-left: 4px solid {b_color};">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div class="kpi-label">{title}</div>
            {badge_html}
        </div>
        <div class="kpi-value">
            {value}{unit_html}
        </div>
        <div class="kpi-subtext">{subtext}</div>
    </div>
    """
'''
        # Insert before style_plotly_dark
        loc = content.find("def style_plotly_dark(")
        content = content[:loc] + helper_code + "\n\n" + content[loc:]
        print("render_kpi_card helper added.")

    # 3. Modernize style_plotly_dark
    old_style_fn = '''# Plotly Dark Theme Stylizer
def style_plotly_dark(fig: go.Figure, height: int = 420) -> go.Figure:'''
    new_style_fn = '''# Plotly Dark Theme Stylizer
def style_plotly_dark(fig: go.Figure, height: int = 420) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0C142A",
        plot_bgcolor="#080E21",
        height=height,
        margin=dict(l=45, r=25, t=55, b=45),
        font=dict(family="Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif", color="#CBD5E1", size=11),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            bgcolor="rgba(12, 20, 42, 0.75)",
            bordercolor="rgba(56, 189, 248, 0.2)",
            borderwidth=1,
            font=dict(size=10.5, color="#E2E8F0")
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor="rgba(255, 255, 255, 0.06)",
            linecolor="#1E2D5A",
            tickcolor="#1E2D5A",
            tickfont=dict(color="#94A3B8")
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="rgba(255, 255, 255, 0.06)",
            linecolor="#1E2D5A",
            tickcolor="#1E2D5A",
            tickfont=dict(color="#94A3B8")
        ),
        hoverlabel=dict(
            bgcolor="#0F1A36",
            bordercolor="#00F0FF",
            font=dict(family="Inter, sans-serif", size=11.5, color="#F8FAFC")
        )
    )
    return fig'''

    # Replace style_plotly_dark definition
    start_idx = content.find("def style_plotly_dark(fig: go.Figure")
    if start_idx != -1:
        end_idx = content.find("return fig", start_idx) + len("return fig")
        # Find start of comment
        comment_start = content.rfind("# Plotly Dark Theme", 0, start_idx)
        old_block = content[comment_start:end_idx]
        content = content.replace(old_block, new_style_fn, 1)
        print("style_plotly_dark modernized.")

    # 4. Modernize render_header
    old_header_pat = content.find("def render_header(page_title: str):")
    if old_header_pat != -1:
        header_end = content.find('""", unsafe_allow_html=True)', old_header_pat) + len('""", unsafe_allow_html=True)')
        new_header = '''def render_header(page_title: str, subtitle: Optional[str] = None):
    sub = subtitle if subtitle else "Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts"
    st.markdown(f"""
    <div class="brand-container">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.8rem;">
            <div>
                <div class="brand-title">
                    ⚡ KISLAP <span style="font-size: 1.1rem; color: #38BDF8; font-weight: 600;">| {page_title}</span>
                </div>
                <div class="brand-subtitle">{sub}</div>
                <div style="display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.5rem;">
                    <span class="scope-badge">📍 Scope: Luzon Grid Only (NCR, CAR, Reg I–V, MIMAROPA)</span>
                    <span style="display: inline-flex; align-items: center; background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.35); color: #A7F3D0; font-size: 0.72rem; font-weight: 700; padding: 3px 8px; border-radius: 9999px;">🟢 Telemetry Synchronized</span>
                </div>
            </div>
            <div style="text-align: right; background: rgba(0,0,0,0.25); padding: 0.5rem 0.9rem; border-radius: 8px; border: 1px solid rgba(56, 189, 248, 0.15);">
                <div style="font-size: 0.72rem; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.75px;">Philippine Standard Time (PST)</div>
                <div style="font-size: 0.92rem; font-weight: 700; color: #00F0FF;">{datetime.datetime.now().strftime('%B %d, %Y')}</div>
                <div style="font-size: 0.7rem; color: #64748B;">Archive Coverage: 2008–2026</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)'''
        old_header_block = content[old_header_pat:header_end]
        content = content.replace(old_header_block, new_header, 1)
        print("render_header modernized.")

    # Write back to app.py and src/app.py
    with open(APP_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    with open(SRC_APP_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    print("Successfully synchronized app.py and src/app.py.")

if __name__ == "__main__":
    update_app_py()
