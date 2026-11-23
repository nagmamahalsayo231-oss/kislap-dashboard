"""
Script to apply electricity-themed UI enhancements to app.py.
- Adds .grid-hero-card and .hero-stat-* CSS to CSS_TEMPLATE
- Updates style_plotly_dark to use translucent backgrounds
- Updates sidebar header with 500kV/230kV backbone indicator and 60.00 Hz badge
- Updates render_header with telemetry and grid-spec badges
- Defines render_electricity_grid_hero_banner()
- Calls render_electricity_grid_hero_banner() on Page 1 (Executive Overview)
"""

from pathlib import Path
import re
import sys

APP_PATH = Path("app.py")
content = APP_PATH.read_text(encoding="utf-8")

# 1. Add CSS rules to CSS_TEMPLATE if not already present
HERO_CSS = """
    /* Electricity Infrastructure Hero Banner Card */
    .grid-hero-card {
        background: linear-gradient(135deg, rgba(23, 24, 44, 0.82) 0%, rgba(17, 20, 38, 0.90) 100%);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(98, 230, 224, 0.28);
        border-radius: 12px;
        padding: 1.25rem 1.6rem;
        margin-bottom: 1.4rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(183, 243, 74, 0.2);
        position: relative;
        overflow: hidden;
    }
    .grid-hero-card::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 3px;
        background: linear-gradient(90deg, #B7F34A 0%, #62E6E0 50%, #A78BFA 100%);
    }
    .hero-stat-card {
        background: rgba(9, 11, 22, 0.70);
        border: 1px solid rgba(98, 230, 224, 0.20);
        border-radius: 8px;
        padding: 0.75rem 1rem;
        text-align: center;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .hero-stat-card:hover {
        border-color: #62E6E0;
        transform: translateY(-2px);
    }
    .hero-stat-label {
        font-size: 0.70rem;
        font-weight: 700;
        color: #A5A5C2;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    .hero-stat-val {
        font-size: 1.35rem;
        font-weight: 800;
        color: #F5F5FF;
        margin: 0.2rem 0;
    }
    .hero-stat-sub {
        font-size: 0.68rem;
        color: #62E6E0;
        font-weight: 600;
    }
"""

if ".grid-hero-card" not in content:
    target_needle = ".section-header::after {"
    idx = content.find(target_needle)
    if idx != -1:
        # find closing brace of .section-header::after
        close_idx = content.find("}", idx)
        if close_idx != -1:
            content = content[:close_idx+1] + "\n" + HERO_CSS + content[close_idx+1:]
            print("Added HERO_CSS to CSS_TEMPLATE.")

# 2. Update style_plotly_dark
content = content.replace(
    '        paper_bgcolor="#090B16",\n        plot_bgcolor="#111426",',
    '        paper_bgcolor="rgba(9, 11, 22, 0.82)",\n        plot_bgcolor="rgba(17, 20, 38, 0.72)",'
)

# 3. Update sidebar header
old_sidebar_header = """        <div style="margin-top: 0.5rem; display: inline-flex; align-items: center; gap: 0.35rem; background: rgba(183, 243, 74, 0.12); border: 1px solid rgba(183, 243, 74, 0.3); border-radius: 9999px; padding: 2px 8px; font-size: 0.65rem; color: #B7F34A; font-weight: 700; letter-spacing: 0.5px;">
            <span style="width: 6px; height: 6px; border-radius: 50%; background-color: #B7F34A; display: inline-block;"></span> GRID TELEMETRY ACTIVE
        </div>
    </div>"""

new_sidebar_header = """        <div style="margin-top: 0.5rem; display: inline-flex; align-items: center; gap: 0.35rem; background: rgba(183, 243, 74, 0.12); border: 1px solid rgba(183, 243, 74, 0.3); border-radius: 9999px; padding: 2px 8px; font-size: 0.65rem; color: #B7F34A; font-weight: 700; letter-spacing: 0.5px;">
            <span style="width: 6px; height: 6px; border-radius: 50%; background-color: #B7F34A; display: inline-block;"></span> 500kV/230kV BACKBONE ACTIVE
        </div>
        <div style="margin-top: 0.35rem; font-size: 0.65rem; color: #62E6E0; font-weight: 600;">
            ⚡ 60.00 Hz • Synchronous Grid
        </div>
    </div>"""

if old_sidebar_header in content:
    content = content.replace(old_sidebar_header, new_sidebar_header)
    print("Updated sidebar header.")

# 4. Update render_header
old_render_header = """def render_header(page_title: str, subtitle: Optional[str] = None):
    sub = subtitle if subtitle else "Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts"
    st.markdown(f\"\"\"
    <div class="brand-container">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.8rem;">
            <div>
                <div style="display: flex; align-items: center; gap: 0.6rem; flex-wrap: wrap;">
                    <span style="display: inline-flex; align-items: center; justify-content: center; width: 34px; height: 34px; border-radius: 8px; background: rgba(183, 243, 74, 0.15); border: 1px solid rgba(183, 243, 74, 0.4); font-size: 1.15rem; color: #B7F34A;">⚡</span>
                    <span class="brand-wordmark">KISLAP</span>
                    <span class="brand-divider">/</span>
                    <span class="brand-page-tag">{page_title}</span>
                </div>
                <div class="brand-subtitle">{sub}</div>
                <div style="display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.55rem;">
                    <span class="scope-badge">📍 Scope: Luzon Grid Only (NCR, CAR, Reg I–V, MIMAROPA)</span>
                    <span class="telemetry-badge">🟢 Telemetry Synchronized</span>
                    <span class="exclusion-badge">🔴 Visayas & Mindanao Excluded</span>
                </div>
            </div>
            <div class="system-info-panel">
                <div class="system-info-label">Philippine Standard Time (PST)</div>
                <div class="system-info-clock">{datetime.datetime.now().strftime('%B %d, %Y')}</div>
                <div class="system-info-archive">Archive Coverage: 2008–2026</div>
            </div>
        </div>
    </div>
    \"\"\", unsafe_allow_html=True)"""

new_render_header = """def render_header(page_title: str, subtitle: Optional[str] = None):
    sub = subtitle if subtitle else "Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts"
    st.markdown(f\"\"\"
    <div class="brand-container">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.8rem;">
            <div>
                <div style="display: flex; align-items: center; gap: 0.6rem; flex-wrap: wrap;">
                    <span style="display: inline-flex; align-items: center; justify-content: center; width: 34px; height: 34px; border-radius: 8px; background: rgba(183, 243, 74, 0.15); border: 1px solid rgba(183, 243, 74, 0.4); font-size: 1.15rem; color: #B7F34A;">⚡</span>
                    <span class="brand-wordmark">KISLAP</span>
                    <span class="brand-divider">/</span>
                    <span class="brand-page-tag">{page_title}</span>
                </div>
                <div class="brand-subtitle">{sub}</div>
                <div style="display: flex; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.55rem;">
                    <span class="scope-badge">📍 Scope: Luzon Grid Only (NCR, CAR, Reg I–V, MIMAROPA)</span>
                    <span class="telemetry-badge">🟢 Synchronous 60.00 Hz</span>
                    <span class="grid-spec-badge">⚡ 500kV / 230kV Backbone</span>
                    <span class="exclusion-badge">🔴 Visayas & Mindanao Excluded</span>
                </div>
            </div>
            <div class="system-info-panel">
                <div class="system-info-label">Grid Telemetry Status</div>
                <div class="system-info-clock">⚡ ENERGIZED • 60.00 Hz</div>
                <div class="system-info-archive">PST: {datetime.datetime.now().strftime('%B %d, %Y')} • 2008–2026 Archive</div>
            </div>
        </div>
    </div>
    \"\"\", unsafe_allow_html=True)"""

if old_render_header in content:
    content = content.replace(old_render_header, new_render_header)
    print("Updated render_header.")

# 5. Define render_electricity_grid_hero_banner()
HERO_BANNER_FUNC = """def render_electricity_grid_hero_banner():
    \"\"\"Renders the high-voltage transmission substation hero card on the Executive Command Center.\"\"\"
    st.markdown(\"\"\"
    <div class="grid-hero-card">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.8rem; margin-bottom: 0.9rem;">
            <div>
                <div style="display: flex; align-items: center; gap: 0.5rem;">
                    <span style="font-size: 1.25rem; color: #B7F34A;">⚡</span>
                    <span style="font-size: 1.15rem; font-weight: 800; color: #F5F5FF; letter-spacing: 0.5px;">LUZON BULK TRANSMISSION & SUBSTATION INFRASTRUCTURE</span>
                </div>
                <div style="font-size: 0.82rem; color: #A5A5C2; margin-top: 0.2rem;">
                    Extra-High Voltage (500 kV EHV) & High Voltage (230 kV HV) Transmission Spine • Grid Command Telemetry
                </div>
            </div>
            <div style="display: flex; gap: 0.4rem; flex-wrap: wrap;">
                <span class="telemetry-badge">⚡ Synchronized 60.00 Hz</span>
                <span class="grid-spec-badge">🌐 Kadampat–San Manuel–San Jose Corridor</span>
            </div>
        </div>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 0.75rem; margin-bottom: 0.9rem;">
            <div class="hero-stat-card" style="border-left: 3px solid #B7F34A;">
                <div class="hero-stat-label">Synchronous Frequency</div>
                <div class="hero-stat-val" style="color: #B7F34A;">60.00 Hz</div>
                <div class="hero-stat-sub">Normal: 59.70 – 60.30 Hz (PGC §3.2.2)</div>
            </div>
            <div class="hero-stat-card" style="border-left: 3px solid #62E6E0;">
                <div class="hero-stat-label">Bulk Transmission Backbone</div>
                <div class="hero-stat-val" style="color: #62E6E0;">500 / 230 kV</div>
                <div class="hero-stat-sub">Luzon EHV / HV Synchronous Ring</div>
            </div>
            <div class="hero-stat-card" style="border-left: 3px solid #F5B942;">
                <div class="hero-stat-label">N-1 Single Contingency</div>
                <div class="hero-stat-val" style="color: #F5B942;">668 MW</div>
                <div class="hero-stat-sub">Largest Synchronized Generating Unit</div>
            </div>
            <div class="hero-stat-card" style="border-left: 3px solid #A78BFA;">
                <div class="hero-stat-label">Grid Balancing Status</div>
                <div class="hero-stat-val" style="color: #A78BFA;">STABLE</div>
                <div class="hero-stat-sub">Real-Time Supply-Demand Equilibrium</div>
            </div>
        </div>
        <div style="font-size: 0.78rem; color: #A5A5C2; line-height: 1.5; border-top: 1px solid rgba(98, 230, 224, 0.15); padding-top: 0.65rem;">
            <strong style="color: #F5F5FF;">Operational Architecture:</strong> Extra-High Voltage (500 kV) transmission lines, step-up substation transformers, and 230 kV regional sub-transmission gantries (featured in the background grid canvas) connect Northern Luzon hydro and baseload plants with the Metro Manila load center and Southern Luzon generation hubs. KISLAP continuously tracks available dependable supply, reserve margins, and contingency thresholds to anticipate grid stress before outages occur.
        </div>
    </div>
    \"\"\", unsafe_allow_html=True)

"""

if "def render_electricity_grid_hero_banner():" not in content:
    target_header_func = "def render_header(page_title: str, subtitle: Optional[str] = None):"
    if target_header_func in content:
        content = content.replace(target_header_func, HERO_BANNER_FUNC + target_header_func)
        print("Defined render_electricity_grid_hero_banner().")

# 6. Call render_electricity_grid_hero_banner() on Page 1
old_p1_call = """if page_selection == "📊 Executive Overview":
    render_header(
        "Executive Operations Command Center",
        "Comprehensive Bulk Electricity Supply-Demand Intelligence, Operating Reserve Margins & Alert Status for the Luzon Interconnected Grid"
    )
    render_page_insights(page_selection)"""

new_p1_call = """if page_selection == "📊 Executive Overview":
    render_header(
        "Executive Operations Command Center",
        "Comprehensive Bulk Electricity Supply-Demand Intelligence, Operating Reserve Margins & Alert Status for the Luzon Interconnected Grid"
    )
    render_page_insights(page_selection)
    render_electricity_grid_hero_banner()"""

if old_p1_call in content:
    content = content.replace(old_p1_call, new_p1_call)
    print("Added render_electricity_grid_hero_banner() to Page 1.")

APP_PATH.write_text(content, encoding="utf-8")
print("app.py successfully updated!")
