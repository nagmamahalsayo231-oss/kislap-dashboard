"""
scripts/fix_genco_page.py
Fixes the Daily GenCo & Power Plant Monitoring page and global render_kpi_card:
1. Fixes render_kpi_card in app.py to prevent any markdown 4-space code block leakage.
2. In src/generation_monitoring.py, repositions map legend to y=-0.18 and translucent background.
3. In app.py, restructures Page 14 into clean tabbed architecture:
   - Section A: Fleet Overview with 4 clean, high-contrast capacity KPIs.
   - Tab 1: GenCo Corporate Portfolios
   - Tab 2: Power Plant Fleet & Dossiers (direct 4-column filter without nested expander)
   - Tab 3: Generation & Capacity Distribution Analytics (with style_plotly_dark)
   - Tab 4: Geospatial Fleet Map (with scrollZoom: False)
   - Tab 5: Data Quality Matrix & CSV Intake Portal
4. Synchronizes to src/app.py.
"""

from pathlib import Path
import re

# 1. Update src/generation_monitoring.py map layout
GENCO_SRC = Path("src/generation_monitoring.py")
genco_code = GENCO_SRC.read_text(encoding="utf-8")

old_map_layout = """    # Dark cybernetic geospatial layout
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#090B16",
        plot_bgcolor="#111426",
        geo=dict(
            scope="asia",
            resolution=50,
            showland=True,
            landcolor="#0F172A",
            showocean=True,
            oceancolor="#070B19",
            showlakes=True,
            lakecolor="#0A1024",
            showrivers=False,
            showcountries=True,
            countrycolor="#1E293B",
            countrywidth=1,
            showsubunits=True,
            subunitcolor="#1E293B",
            lataxis=dict(range=[7.5, 21.5]),
            lonaxis=dict(range=[116.5, 125.0]),
            center=dict(lat=15.0, lon=121.0),
            projection=dict(type="natural earth")
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(12, 20, 42, 0.8)",
            bordercolor="#1E2D5A",
            borderwidth=1
        ),
        margin=dict(l=0, r=0, t=35, b=0),
        height=580
    )"""

new_map_layout = """    # Dark cybernetic geospatial layout
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(9, 11, 22, 0.82)",
        plot_bgcolor="rgba(17, 20, 38, 0.72)",
        geo=dict(
            scope="asia",
            resolution=50,
            showland=True,
            landcolor="#0F172A",
            showocean=True,
            oceancolor="#070B19",
            showlakes=True,
            lakecolor="#0A1024",
            showrivers=False,
            showcountries=True,
            countrycolor="#1E293B",
            countrywidth=1,
            showsubunits=True,
            subunitcolor="#1E293B",
            lataxis=dict(range=[7.5, 21.5]),
            lonaxis=dict(range=[116.5, 125.0]),
            center=dict(lat=15.0, lon=121.0),
            projection=dict(type="natural earth")
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.18,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(12, 20, 42, 0.85)",
            bordercolor="#202139",
            borderwidth=1,
            font=dict(size=10, color="#F5F5FF")
        ),
        margin=dict(l=0, r=0, t=35, b=0),
        height=580
    )"""

if old_map_layout in genco_code:
    genco_code = genco_code.replace(old_map_layout, new_map_layout)
    GENCO_SRC.write_text(genco_code, encoding="utf-8")
    print("Updated src/generation_monitoring.py map layout.")

# 2. Update render_kpi_card in app.py
APP_PATH = Path("app.py")
app_code = APP_PATH.read_text(encoding="utf-8")

old_render_kpi = """def render_kpi_card(
    title: str,
    value: str,
    unit: str = "",
    subtext: str = "",
    status: str = "neutral",
    badge: Optional[str] = None
) -> str:
    \"\"\"Renders a standardized, high-contrast operations KPI card using KISLAP design tokens.\"\"\"
    border_colors = {
        "normal": "#B7F34A",
        "success": "#B7F34A",
        "warning": "#F5B942",
        "caution": "#F5B942",
        "danger": "#FF647C",
        "critical": "#FF647C",
        "info": "#62E6E0",
        "neutral": "#A78BFA",
        "slate": "#A5A5C2"
    }
    b_color = border_colors.get(status.lower(), "#62E6E0")
    
    badge_html = f'<span style="font-size: 0.68rem; font-weight: 700; background: rgba(255,255,255,0.06); padding: 2px 7px; border-radius: 4px; color: {b_color}; border: 1px solid {b_color}33;">{badge}</span>' if badge else ""
    unit_html = f'<span style="font-size: 0.92rem; font-weight: 500; color: #A5A5C2; margin-left: 0.25rem;">{unit}</span>' if unit else ""
    
    return f\"\"\"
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
    \"\"\""""

new_render_kpi = """def render_kpi_card(
    title: str,
    value: str,
    unit: str = "",
    subtext: str = "",
    status: str = "neutral",
    badge: Optional[str] = None
) -> str:
    \"\"\"Renders a standardized, high-contrast operations KPI card using KISLAP design tokens (immune to markdown indentation leak).\"\"\"
    border_colors = {
        "normal": "#B7F34A",
        "success": "#B7F34A",
        "warning": "#F5B942",
        "caution": "#F5B942",
        "danger": "#FF647C",
        "critical": "#FF647C",
        "info": "#62E6E0",
        "neutral": "#A78BFA",
        "slate": "#A5A5C2",
        "positive": "#B7F34A",
        "negative": "#FF647C"
    }
    b_color = border_colors.get(status.lower(), "#62E6E0")
    
    badge_html = f'<span style="font-size: 0.68rem; font-weight: 700; background: rgba(255,255,255,0.06); padding: 2px 7px; border-radius: 4px; color: {b_color}; border: 1px solid {b_color}33;">{badge}</span>' if badge else ""
    unit_html = f'<span style="font-size: 0.92rem; font-weight: 500; color: #A5A5C2; margin-left: 0.25rem;">{unit}</span>' if unit else ""
    
    return (
        f'<div class="kpi-card" style="border-left: 4px solid {b_color};">'
        f'<div style="display: flex; justify-content: space-between; align-items: center;">'
        f'<div class="kpi-label">{title}</div>{badge_html}'
        f'</div>'
        f'<div class="kpi-value">{value}{unit_html}</div>'
        f'<div class="kpi-subtext">{subtext}</div>'
        f'</div>'
    )"""

if old_render_kpi in app_code:
    app_code = app_code.replace(old_render_kpi, new_render_kpi)
    print("Fixed render_kpi_card in app.py to prevent markdown code block leaks.")

# 3. Replace Page 14 block in app.py with clean, high-performance tabbed implementation
page14_start = 'elif page_selection == "🏭 Daily GenCo & Power Plant Monitoring":'
page15_start = 'elif page_selection == "🌦️ Weather & Heat Intelligence":'

p14_idx = app_code.find(page14_start)
p15_idx = app_code.find(page15_start, p14_idx)

if p14_idx != -1 and p15_idx != -1:
    new_page14_code = '''elif page_selection == "🏭 Daily GenCo & Power Plant Monitoring":
    render_header(
        "🏭 Daily Generation Company & Power Plant Monitoring",
        "Comprehensive Power Plant Fleet Tracking, Generation Company Analytics, and Daily Dispatch Monitoring for Luzon"
    )
    render_page_insights(page_selection)

    # Operational Mode Selector & Data Loading
    mode_col1, mode_col2 = st.columns([0.60, 0.40])
    with mode_col1:
        st.markdown("""
        <div style="font-size: 0.85rem; color: #94A3B8; margin-top: 0.35rem;">
            <b>Geographic Scope:</b> Strictly Luzon Only (38 Verified Power Plants Across 8 Regions) |
            <b>Standard:</b> DOE EPIMB 2024 & ERC Registry
        </div>
        """, unsafe_allow_html=True)
    with mode_col2:
        genco_view_mode = st.radio(
            "Operational Mode",
            ["🟢 Live Operational Mode (Verified Real Data)", "🔬 Demonstration / Benchmark View (Sample Scenarios)"],
            horizontal=True,
            key="genco_monitoring_view_mode"
        )

    is_demo_mode = "Demonstration" in genco_view_mode

    # Load datasets
    plants_df = load_power_plant_registry()
    if is_demo_mode:
        gen_df = load_sample_daily_generation_reports()
        st.markdown("""
        <div class="alert-banner-red" style="margin-top: 0.8rem; margin-bottom: 1.2rem;">
            <div class="alert-title" style="color: #EF4444;">⚠️ SAMPLE DATA — NOT REAL GENERATION RECORDS</div>
            <div class="alert-desc">
                You are currently viewing <b>simulated benchmark daily generation scenarios</b> for analytical demonstration.
                These records do <b>NOT</b> represent actual metered power plant production. Live WESM metered dispatch telemetry
                is confidential and not available via open-access public APIs.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        gen_df = load_daily_generation_reports(include_samples=False)

    # Date selector for daily analytics
    available_dates = sorted(gen_df["date"].dropna().unique(), reverse=True) if not gen_df.empty else []
    selected_date = None
    if available_dates:
        col_date_sel, _ = st.columns([0.35, 0.65])
        with col_date_sel:
            selected_date = st.selectbox("📅 Reporting Date for Generation Analytics", options=available_dates, index=0)

    # Compute Overview KPIs
    kpis = calculate_generation_overview_kpis(date_str=selected_date, df_gen=gen_df, df_plants=plants_df)

    # -----------------------------------------------------------------------
    # SECTION A: Generation Overview (4 Core Capacity KPIs)
    # -----------------------------------------------------------------------
    st.markdown('<div class="section-header"><span>📊</span> Section A: Generation Fleet Overview</div>', unsafe_allow_html=True)
    if not is_demo_mode and gen_df.empty:
        render_data_availability_callout("daily_power_generation")

    # Primary Fleet Metrics Row
    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    with kpi_col1:
        st.markdown(render_kpi_card(
            title="Total Registered Plants",
            value=f"{kpis['total_registered_plants']}",
            unit="Plants",
            subtext="Luzon Grid & Off-Grid Portfolios",
            status="info",
            badge="Verified Fleet"
        ), unsafe_allow_html=True)
    with kpi_col2:
        st.markdown(render_kpi_card(
            title="Registered GenCos",
            value=f"{kpis['total_registered_gencos']}",
            unit="Companies",
            subtext="Independent Power Producers",
            status="info",
            badge="IPPs"
        ), unsafe_allow_html=True)
    with kpi_col3:
        st.markdown(render_kpi_card(
            title="Total Installed Capacity",
            value=f"{kpis['total_installed_capacity_mw']:,.1f}",
            unit="MW",
            subtext="Nameplate Rated Capacity",
            status="neutral",
            badge="Installed"
        ), unsafe_allow_html=True)
    with kpi_col4:
        st.markdown(render_kpi_card(
            title="Total Dependable Capacity",
            value=f"{kpis['total_dependable_capacity_mw']:,.1f}",
            unit="MW",
            subtext=f"On-Grid: {kpis['on_grid_dependable_mw']:,.0f} | Off-Grid: {kpis['off_grid_dependable_mw']:,.0f} MW",
            status="positive",
            badge="Dependable"
        ), unsafe_allow_html=True)

    # If actual daily generation is available (e.g. in demonstration mode or uploaded files), show secondary telemetry row
    if kpis["has_actual_data"]:
        st.markdown("<br>", unsafe_allow_html=True)
        kpi_col5, kpi_col6, kpi_col7, kpi_col8 = st.columns(4)
        with kpi_col5:
            st.markdown(render_kpi_card(
                title="Total Available Capacity",
                value=f"{kpis['total_available_capacity_mw']:,.1f}",
                unit="MW",
                subtext="Dependable less mechanical deratings",
                status="neutral",
                badge="Available"
            ), unsafe_allow_html=True)
        with kpi_col6:
            st.markdown(render_kpi_card(
                title="Total Actual Generation",
                value=f"{kpis['actual_generation_mwh']:,.1f}",
                unit="MWh",
                subtext=f"Date: {kpis['reporting_date']} (Metered)",
                status="positive",
                badge="Metered"
            ), unsafe_allow_html=True)
        with kpi_col7:
            cov_pct = (kpis['plants_with_verified_generation'] / max(1, kpis['total_registered_plants'])) * 100.0
            st.markdown(render_kpi_card(
                title="Active Reporting Plants",
                value=f"{kpis['plants_with_verified_generation']}",
                unit=f"/ {kpis['total_registered_plants']}",
                subtext=f"{cov_pct:.1f}% telemetry reporting coverage",
                status="positive",
                badge="Coverage"
            ), unsafe_allow_html=True)
        with kpi_col8:
            cf_val = (kpis['actual_generation_mwh'] / (max(1.0, kpis['total_dependable_capacity_mw']) * 24.0) * 100.0)
            st.markdown(render_kpi_card(
                title="Fleet Capacity Factor",
                value=f"{cf_val:.1f}",
                unit="%",
                subtext="Actual generation vs Dependable 24h",
                status="normal" if cf_val > 40 else "warning",
                badge="Dispatch"
            ), unsafe_allow_html=True)

    # Operational status headline box
    if not kpis["has_actual_data"]:
        st.markdown(f"""
        <div class="alert-banner-yellow" style="margin-top: 1rem; margin-bottom: 1.2rem;">
            <div class="alert-title" style="color: #F59E0B;">⚠️ {kpis['status_headline']}</div>
            <div class="alert-desc">{kpis['status_subtext']}</div>
            <div class="disclaimer-text">
                Source Baseline: DOE EPIMB Existing Power Plants (Dec 2024) • ERC IPPA Registry • NGCP Grid Operations.
                Installed or dependable capacity is NOT substituted for actual daily generation.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="alert-banner-normal" style="margin-top: 1rem; margin-bottom: 1.2rem;">
            <div class="alert-title" style="color: #B7F34A;">🟢 {kpis['status_headline']}</div>
            <div class="alert-desc">{kpis['status_subtext']}</div>
        </div>
        """, unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # 5 Structured Operational Tabs (Step 19.5 Clean Architecture)
    # -----------------------------------------------------------------------
    tab_gencos, tab_plants, tab_analytics, tab_map, tab_intake = st.tabs([
        "🏢 GenCo Portfolios",
        "🏭 Power Plant Fleet",
        "📈 Generation Analytics",
        "🗺️ Geospatial Fleet Map",
        "🛡️ Data Quality & Intake"
    ])

    # -----------------------------------------------------------------------
    # TAB 1: GenCo Corporate Portfolios
    # -----------------------------------------------------------------------
    with tab_gencos:
        st.markdown("#### 🏢 Generation Company (GenCo) Portfolio Monitoring")
        st.caption("Fleet portfolio distribution, installed vs. dependable capacities, and operational status across Luzon generating companies.")
        genco_summary = summarize_generation_by_company(plants_df, gen_df, selected_date)
        
        # In live mode without metered dispatch, display clean capacity columns without redundant 'Data Not Available'
        display_genco = genco_summary.copy()
        if not kpis["has_actual_data"] and "Actual Generation (MWh)" in display_genco.columns:
            display_genco = display_genco.drop(columns=["Actual Generation (MWh)"])
            
        st.dataframe(display_genco, use_container_width=True, hide_index=True)

        with st.expander("🔍 Inspect Registered Plants by Generation Company", expanded=False):
            all_gencos = sorted(plants_df["generation_company"].dropna().unique())
            selected_genco = st.selectbox("Select Generation Company to Inspect", options=all_gencos, key="genco_inspect_select")
            genco_plants = plants_df[plants_df["generation_company"] == selected_genco]
            st.markdown(f"**{selected_genco}** operates **{len(genco_plants)}** registered power station(s) in Luzon:")
            st.dataframe(
                genco_plants[[
                    "plant_id", "plant_name", "province", "municipality", "technology",
                    "fuel_type", "grid_connection", "installed_capacity_mw", "dependable_capacity_mw",
                    "operational_status", "verification_status"
                ]],
                use_container_width=True,
                hide_index=True
            )

    # -----------------------------------------------------------------------
    # TAB 2: Power Plant Fleet & Technical Dossiers
    # -----------------------------------------------------------------------
    with tab_plants:
        st.markdown("#### 🏭 Individual Power Plant Fleet Directory")
        st.caption("Browse, filter, and inspect verified generating assets across Luzon regions, provinces, technologies, and grid connections.")
        
        # Clean 4-column filter row (no redundant nesting expander)
        f_col1, f_col2, f_col3, f_col4 = st.columns(4)
        with f_col1:
            all_regions = ["All Regions"] + sorted(plants_df["region"].dropna().unique().tolist())
            filt_region = st.selectbox("Filter Region", options=all_regions, key="p14_filt_region")
        with f_col2:
            if filt_region != "All Regions":
                prov_opts = ["All Provinces"] + sorted(plants_df[plants_df["region"] == filt_region]["province"].dropna().unique().tolist())
            else:
                prov_opts = ["All Provinces"] + sorted(plants_df["province"].dropna().unique().tolist())
            filt_province = st.selectbox("Filter Province", options=prov_opts, key="p14_filt_province")
        with f_col3:
            tech_opts = ["All Technologies"] + sorted(plants_df["technology"].dropna().unique().tolist())
            filt_tech = st.selectbox("Filter Technology", options=tech_opts, key="p14_filt_tech")
        with f_col4:
            grid_opts = ["All Connections"] + sorted(plants_df["grid_connection"].dropna().unique().tolist())
            filt_grid = st.selectbox("Filter Grid Topology", options=grid_opts, key="p14_filt_grid")

        # Apply filters
        filtered_plants = plants_df.copy()
        if filt_region != "All Regions":
            filtered_plants = filtered_plants[filtered_plants["region"] == filt_region]
        if filt_province != "All Provinces":
            filtered_plants = filtered_plants[filtered_plants["province"] == filt_province]
        if filt_tech != "All Technologies":
            filtered_plants = filtered_plants[filtered_plants["technology"] == filt_tech]
        if filt_grid != "All Connections":
            filtered_plants = filtered_plants[filtered_plants["grid_connection"] == filt_grid]

        plant_table = summarize_plants(filtered_plants, gen_df, selected_date)
        display_plants = plant_table.copy()
        if not kpis["has_actual_data"] and "Daily MWh" in display_plants.columns:
            display_plants = display_plants.drop(columns=["Daily MWh"])

        st.dataframe(display_plants, use_container_width=True, hide_index=True)

        with st.expander("📋 Detailed Plant Technical Dossier Inspector", expanded=False):
            if not filtered_plants.empty:
                p_choices = {f"{r['plant_name']} ({r['plant_id']})": r for _, r in filtered_plants.iterrows()}
                chosen_plant_name = st.selectbox("Select Plant for Deep Dossier Inspection", options=list(p_choices.keys()), key="p14_dossier_select")
                chosen_p = p_choices[chosen_plant_name]

                d_col1, d_col2 = st.columns(2)
                with d_col1:
                    st.markdown(f"### ⚡ {chosen_p['plant_name']}")
                    st.markdown(f"- **Plant ID:** `{chosen_p['plant_id']}`")
                    st.markdown(f"- **Generation Company:** {chosen_p['generation_company']}")
                    st.markdown(f"- **Operating Entity:** {chosen_p['plant_operator']}")
                    st.markdown(f"- **Host Location:** {chosen_p['municipality']}, {chosen_p['province']} ({chosen_p['region']})")
                    st.markdown(f"- **Coordinates:** ({chosen_p['latitude']:.4f}°N, {chosen_p['longitude']:.4f}°E)")
                    st.markdown(f"- **Spatial Resolution:** {chosen_p['location_resolution']}")
                with d_col2:
                    st.markdown("### 🔌 Generation Ratings & Status")
                    st.markdown(f"- **Technology:** {chosen_p['technology']} ({chosen_p['fuel_type']})")
                    st.markdown(f"- **Grid Topology:** {chosen_p['grid_connection']}")
                    st.markdown(f"- **Installed Nameplate:** **{chosen_p['installed_capacity_mw']:,.1f} MW**")
                    st.markdown(f"- **Dependable Net:** **{chosen_p['dependable_capacity_mw']:,.1f} MW**")
                    st.markdown(f"- **Operational Status:** `{chosen_p['operational_status']}`")
                    st.markdown(f"- **Official Source:** [{chosen_p['source_name']}]({chosen_p['source_url']}) ({chosen_p['source_date']})")
                    st.markdown(f"- **Verification Trail:** `{chosen_p['verification_status']}` (Audited: {chosen_p['last_verified']})")

    # -----------------------------------------------------------------------
    # TAB 3: Generation Analytics & Dispatch
    # -----------------------------------------------------------------------
    with tab_analytics:
        st.markdown("#### 📈 Fleet Generation & Capacity Distribution Analytics")
        if kpis["has_actual_data"] and not gen_df.empty:
            st.markdown("##### 1. Daily Electrical Energy Generation Trend (MWh)")
            trend_group = st.radio("Group Trend By:", ["Technology", "Generation Company"], horizontal=True, key="p14_trend_group_by")
            trend_fig = generate_daily_generation_trend_chart(gen_df, group_by="technology" if trend_group == "Technology" else "generation_company")
            style_plotly_dark(trend_fig, height=420)
            st.plotly_chart(trend_fig, use_container_width=True)

            chart_col1, chart_col2 = st.columns(2)
            with chart_col1:
                st.markdown(f"##### 2. Actual Generation by Company ({selected_date})")
                comp_fig = generate_company_generation_chart(gen_df, selected_date)
                style_plotly_dark(comp_fig, height=380)
                st.plotly_chart(comp_fig, use_container_width=True)
            with chart_col2:
                st.markdown(f"##### 3. Top Generating Power Plants ({selected_date})")
                plant_fig = generate_plant_generation_chart(gen_df, selected_date, top_n=10)
                style_plotly_dark(plant_fig, height=380)
                st.plotly_chart(plant_fig, use_container_width=True)

            st.markdown("##### 4. Generator Output vs Dependable Capacity Comparison")
            sub_gen = gen_df[gen_df["date"] == selected_date]
            if not sub_gen.empty:
                merged_comp = sub_gen.merge(plants_df[["plant_id", "technology"]], on="plant_id", how="left")
                merged_comp["capacity_factor_pct"] = (merged_comp["actual_generation_mwh"] / (merged_comp["dependable_capacity_mw"] * 24.0) * 100).clip(0, 100)
                st.dataframe(
                    merged_comp[[
                        "plant_name", "generation_company", "technology_x", "dependable_capacity_mw",
                        "average_generation_mw", "peak_generation_mw", "actual_generation_mwh", "capacity_factor_pct"
                    ]].rename(columns={
                        "technology_x": "Technology",
                        "dependable_capacity_mw": "Dependable (MW)",
                        "average_generation_mw": "Avg Power (MW)",
                        "peak_generation_mw": "Peak Power (MW)",
                        "actual_generation_mwh": "Energy (MWh)",
                        "capacity_factor_pct": "Capacity Factor (%)"
                    }),
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.info("ℹ️ Displaying **Verified Generation Capacity Distribution Analytics** (Daily generation time-series is currently unavailable in live mode).")
            cap_col1, cap_col2 = st.columns(2)
            with cap_col1:
                st.markdown("##### Dependable Generation Capacity by Technology (MW)")
                tech_cap = summarize_capacity_by_technology(plants_df)
                fig_tech = px.bar(
                    tech_cap,
                    x="Dependable Capacity (MW)",
                    y="Technology",
                    orientation="h",
                    color="Technology",
                    color_discrete_map=TECHNOLOGY_COLORS,
                    text="Dependable Capacity (MW)"
                )
                style_plotly_dark(fig_tech, height=380)
                fig_tech.update_layout(showlegend=False, margin=dict(l=130, r=20, t=20, b=40))
                st.plotly_chart(fig_tech, use_container_width=True)

            with cap_col2:
                st.markdown("##### Grid Topology Breakdown (Interconnected vs Off-Grid)")
                grid_dist = plants_df.groupby("grid_connection")["dependable_capacity_mw"].sum().reset_index()
                fig_grid = px.pie(
                    grid_dist,
                    names="grid_connection",
                    values="dependable_capacity_mw",
                    hole=0.45,
                    color_discrete_sequence=["#62E6E0", "#F5B942"]
                )
                style_plotly_dark(fig_grid, height=380)
                fig_grid.update_layout(margin=dict(l=20, r=20, t=20, b=20))
                st.plotly_chart(fig_grid, use_container_width=True)

    # -----------------------------------------------------------------------
    # TAB 4: Geospatial Fleet Map
    # -----------------------------------------------------------------------
    with tab_map:
        st.markdown("#### 🗺️ Luzon Power Plant Fleet Geospatial Cartography")
        st.caption("Interactive geospatial mapping of all 38 verified power plants across Luzon. Marker sizes correspond to Dependable Generating Capacity (MW).")
        
        map_col1, map_col2, map_col3 = st.columns(3)
        with map_col1:
            map_genco = st.selectbox("Map GenCo Filter", options=["All Companies"] + sorted(plants_df["generation_company"].dropna().unique().tolist()), key="p14_map_genco_filt")
        with map_col2:
            map_tech = st.selectbox("Map Technology Filter", options=["All Technologies"] + sorted(plants_df["technology"].dropna().unique().tolist()), key="p14_map_tech_filt")
        with map_col3:
            map_grid = st.selectbox("Map Grid Connection Filter", options=["All Connections", "Grid-Connected", "Off-Grid / SPUG"], key="p14_map_grid_filt")

        plant_map_fig = generate_power_plant_map(
            plants_df,
            selected_genco=map_genco,
            selected_tech=map_tech,
            selected_grid=map_grid
        )
        st.plotly_chart(plant_map_fig, use_container_width=True, config={"scrollZoom": False})
        st.caption("📍 Scroll wheel zoom is disabled on map canvas to allow smooth page navigation. Use map controls or double-click to zoom. Off-grid systems in MIMAROPA & Batanes are anchored to island municipal centroids.")

    # -----------------------------------------------------------------------
    # TAB 5: Data Quality Matrix & CSV Intake Portal
    # -----------------------------------------------------------------------
    with tab_intake:
        st.markdown("#### 🛡️ Generation Data Availability & Quality Matrix")
        st.caption("Official dataset lineage, audit timestamps, and telemetry availability scoring across registered generating assets.")
        matrix_df = build_generation_availability_matrix(plants_df, gen_df)
        st.dataframe(matrix_df, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.markdown("#### 📥 Verified Generation Log CSV Intake Portal")
        st.markdown("""
        Authorized grid dispatchers and power analysts may import verified plant-level daily generation CSV files.
        All incoming records are strictly validated against the **Luzon Power Plant Registry**, verified dates, non-negative numbers,
        and mathematical consistency between energy ($MWh$) and average power ($MW$).
        """)

        up_col1, up_col2 = st.columns([0.65, 0.35])
        with up_col1:
            uploaded_gen_file = st.file_uploader(
                "Upload Verified Daily Generation CSV",
                type=["csv"],
                help="CSV must contain date (YYYY-MM-DD), plant_id, and actual_generation_mwh.",
                key="p14_file_uploader"
            )
            overwrite_opt = st.checkbox("Overwrite existing records for matching (date, plant_id) keys", value=False, key="p14_overwrite_opt")

        with up_col2:
            st.markdown("##### 📄 Template & Reference")
            template_cols = DAILY_GENERATION_COLUMNS
            sample_row = {c: "" for c in template_cols}
            sample_row["record_id"] = "GEN-20261111-PLANT-001"
            sample_row["date"] = "2026-11-11"
            sample_row["plant_id"] = "PLANT-001"
            sample_row["plant_name"] = "Sual Coal-Fired Thermal Power Station"
            sample_row["generation_company"] = "San Miguel Global Power"
            sample_row["province"] = "Pangasinan"
            sample_row["technology"] = "Coal"
            sample_row["actual_generation_mwh"] = 24500.0
            sample_row["average_generation_mw"] = 1020.83
            sample_row["peak_generation_mw"] = 1150.0
            sample_row["dependable_capacity_mw"] = 1218.0
            sample_row["available_capacity_mw"] = 1218.0
            sample_row["data_source"] = "Official Utility Dispatch Notice"
            sample_row["source_url"] = "https://www.doe.gov.ph"
            sample_row["retrieval_timestamp"] = "2026-11-11T09:00:00"
            sample_row["verification_status"] = "Officially verified"
            sample_row["is_sample_record"] = False
            template_csv = pd.DataFrame([sample_row]).to_csv(index=False)
            st.download_button(
                "⬇️ Download Ingestion CSV Template",
                data=template_csv,
                file_name="kislap_daily_generation_template.csv",
                mime="text/csv",
                key="p14_dl_btn"
            )

        if uploaded_gen_file is not None:
            if st.button("🚀 Process & Ingest Daily Generation Records", key="p14_ingest_btn"):
                success, msg, updated_gen_df, report = import_generation_csv(
                    uploaded_gen_file,
                    df_plants=plants_df,
                    current_df_gen=gen_df,
                    overwrite_existing=overwrite_opt
                )
                if success:
                    st.success(f"✅ {msg}")
                    st.metric("Valid Rows Accepted", report["valid_rows_accepted"])
                    if report["duplicate_rows_skipped"] > 0:
                        st.warning(f"Skipped {report['duplicate_rows_skipped']} duplicate record(s). Check 'Overwrite' option to update them.")
                else:
                    st.error(f"❌ {msg}")
                    if report["error_details"]:
                        with st.expander("⚠️ View Detailed Validation Errors", expanded=True):
                            for err in report["error_details"][:20]:
                                st.write(f"- {err}")

'''

    app_code = app_code[:p14_idx] + new_page14_code + app_code[p15_idx:]
    APP_PATH.write_text(app_code, encoding="utf-8")
    print("Page 14 successfully updated with clean tabbed architecture!")
else:
    print(f"Error: p14_idx={p14_idx}, p15_idx={p15_idx}")
