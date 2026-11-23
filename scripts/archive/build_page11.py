"""
scripts/build_page11.py - Constructs and integrates Page 11 (Province-Level Electricity Monitoring)
into app.py and src/app.py while preserving all 10 existing pages.
"""

import os

APP_PATH = "app.py"
SRC_APP_PATH = "src/app.py"

PAGE11_CODE = '''

# ===========================================================================
# PAGE 11 – PROVINCE-LEVEL ELECTRICITY MONITORING & RISK ANALYTICS
# ===========================================================================

elif page_selection == "🗺️ Province-Level Electricity Monitoring":
    render_header(
        "Province-Level Electricity Monitoring, Supply-Demand & Risk Analytics",
        "Comprehensive Sub-National Infrastructure Audit, Generation Mapping, Regional Demand Off-Take, and Heuristic Vulnerability"
    )

    # 1. Scope Governance & Scientific Integrity Callout
    st.markdown("""
    <div style="background: linear-gradient(90deg, rgba(15, 26, 54, 0.95) 0%, rgba(20, 34, 74, 0.85) 100%); border-left: 5px solid #00F0FF; border: 1px solid rgba(56, 189, 248, 0.25); border-left-width: 5px; border-radius: 9px; padding: 0.95rem 1.35rem; margin-bottom: 1.4rem;">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.6rem;">
            <div>
                <span style="font-size: 0.72rem; font-weight: 700; background: rgba(0, 240, 255, 0.15); border: 1px solid rgba(0, 240, 255, 0.35); color: #00F0FF; padding: 2px 7px; border-radius: 4px; text-transform: uppercase;">
                    Official Scope: 39 Luzon Provincial Entities (NCR + 38 Provinces)
                </span>
                <div style="font-size: 1.05rem; font-weight: 800; color: #F8FAFC; margin-top: 0.35rem;">
                    Sub-National Grid Architecture, Physical Wheeling & Data Governance
                </div>
            </div>
            <div style="text-align: right; background: rgba(0,0,0,0.3); padding: 4px 10px; border-radius: 6px;">
                <span style="font-size: 0.75rem; color: #94A3B8;">Interruption Modeling Protocol: </span>
                <span style="font-size: 0.75rem; font-weight: 700; color: #EF4444;">FORMAL REFUSAL (0 Verified Events)</span>
            </div>
        </div>
        <div style="font-size: 0.83rem; color: #CBD5E1; line-height: 1.5; margin-top: 0.5rem;">
            ⚡ <b>Physical Grid Principle:</b> Bulk electricity flows across high-voltage transmission backbones (500 kV, 230 kV, 115 kV, 69 kV) according to Kirchhoff's laws. 
            Generating stations in Pangasinan, Bataan, and Batangas wheel bulk power to load sinks in Metro Manila and CALABARZON. 
            Local generation deficiency does <b>NOT</b> equal a local power deficit on the interconnected grid.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 2. Interactive Province Selection & Region Filter Deck
    st.markdown('<div class="section-header">🔍 Interactive Province Selection & Filtering Console</div>', unsafe_allow_html=True)

    filter_col1, filter_col2, filter_col3 = st.columns([1.1, 1.8, 1.1])

    with filter_col1:
        selected_region = st.selectbox(
            "Filter by Administrative Region:",
            get_all_regions(),
            index=0,
            help="Filter provinces by official administrative region (e.g. NCR, CAR, Region I–V, MIMAROPA)."
        )

    # Compute candidate province list based on regional filter
    candidate_provinces = get_provinces_by_region(selected_region)

    with filter_col2:
        # Multi-select control
        default_selection = [p for p in ["Metro Manila (NCR)", "Batangas", "Pangasinan", "Bataan", "Benguet", "Palawan"] if p in candidate_provinces]
        if not default_selection and candidate_provinces:
            default_selection = [candidate_provinces[0]]

        # Session state for selection buttons
        if "prov_selected_list" not in st.session_state:
            st.session_state["prov_selected_list"] = default_selection

        # Ensure selected provinces are in candidates
        valid_current = [p for p in st.session_state["prov_selected_list"] if p in candidate_provinces]
        if not valid_current and candidate_provinces:
            valid_current = candidate_provinces[:min(5, len(candidate_provinces))]

        selected_provinces = st.multiselect(
            "Select One or Multiple Provinces to Monitor:",
            options=candidate_provinces,
            default=valid_current,
            help="Choose any combination of Luzon provinces to evaluate or compare."
        )

    with filter_col3:
        st.markdown('<div style="font-size: 0.78rem; font-weight: 700; color: #94A3B8; margin-bottom: 0.35rem;">⚡ Quick Selection Actions</div>', unsafe_allow_html=True)
        btn_c1, btn_c2 = st.columns(2)
        with btn_c1:
            if st.button("Select All", use_container_width=True, key="btn_sel_all"):
                st.session_state["prov_selected_list"] = candidate_provinces
                st.rerun()
        with btn_c2:
            if st.button("Clear", use_container_width=True, key="btn_clr_all"):
                st.session_state["prov_selected_list"] = [candidate_provinces[0]] if candidate_provinces else []
                st.rerun()

    if not selected_provinces:
        st.warning("⚠️ Please select at least one province to view monitoring metrics.")
        selected_provinces = [candidate_provinces[0]] if candidate_provinces else ["Metro Manila (NCR)"]

    # 3. Main Analytical Tabs Deck
    tab_single, tab_compare, tab_map = st.tabs([
        "🏢 Single Province Operations Deep-Dive",
        "⚖️ Side-by-Side Province Comparison",
        "🗺️ Luzon Provincial Grid & Geographic Risk Map"
    ])

    # -----------------------------------------------------------------------
    # TAB 1: SINGLE PROVINCE OPERATIONS DEEP-DIVE
    # -----------------------------------------------------------------------
    with tab_single:
        # Province selector for single view
        focus_col1, focus_col2 = st.columns([1.5, 2.5])
        with focus_col1:
            focus_province = st.selectbox(
                "Select Focus Province for Detailed Audit:",
                options=selected_provinces,
                index=0,
                key="focus_province_selector"
            )

        # Retrieve all analytical models for the focused province
        p_meta = get_province_metadata(focus_province)
        p_cap = calculate_province_capacity_summary(focus_province)
        p_deliv = get_province_regional_energy_delivery(focus_province)
        p_wx = get_province_weather_profile(focus_province)
        p_risk = evaluate_province_supply_shortage_risk(focus_province)
        p_prob = evaluate_province_interruption_probability(focus_province)

        with focus_col2:
            grid_badge = (
                '<span style="background: rgba(239, 68, 68, 0.2); border: 1px solid rgba(239, 68, 68, 0.4); color: #FCA5A5; padding: 3px 8px; border-radius: 4px; font-size: 0.74rem; font-weight: 700;">🏝️ Isolated Island Mini-Grid</span>'
                if p_meta["is_offgrid"] else
                '<span style="background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.35); color: #A7F3D0; padding: 3px 8px; border-radius: 4px; font-size: 0.74rem; font-weight: 700;">🟢 Interconnected Luzon Grid</span>'
            )
            st.markdown(f"""
            <div style="background: rgba(12, 20, 42, 0.6); border: 1px solid #1E2D5A; border-radius: 8px; padding: 0.6rem 1rem; margin-top: 0.5rem;">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;">
                    <div>
                        <b style="color: #00F0FF; font-size: 1.05rem;">{focus_province}</b> 
                        <span style="color: #94A3B8; font-size: 0.85rem;">({p_meta['region']} • Capital: {p_meta['capital']})</span>
                    </div>
                    <div>{grid_badge}</div>
                </div>
                <div style="font-size: 0.75rem; color: #CBD5E1; margin-top: 0.3rem;">
                    <b>Franchised Distribution Utilities:</b> <span style="color: #38BDF8;">{p_meta['distribution_utilities']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Top Operations KPI Row (5 Metrics)
        kpi_c1, kpi_c2, kpi_c3, kpi_c4, kpi_c5 = st.columns(5)
        with kpi_c1:
            st.markdown(render_kpi_card(
                title="Dependable Generation",
                value=f"{p_cap['dependable_capacity_mw']:,.0f}",
                unit="MW",
                subtext=f"{p_cap['plant_count']} Commercial Plant(s)",
                status="info" if p_cap['dependable_capacity_mw'] > 0 else "neutral",
                badge=f"DOE Accredited" if p_cap['dependable_capacity_mw'] > 0 else "0 MW"
            ), unsafe_allow_html=True)

        with kpi_c2:
            st.markdown(render_kpi_card(
                title="Installed Nameplate",
                value=f"{p_cap['installed_capacity_mw']:,.0f}",
                unit="MW",
                subtext=f"Derating: -{p_cap['derated_capacity_mw']:,.0f} MW",
                status="neutral",
                badge=f"{p_cap['accreditation_factor_pct']:.0f}% Factor" if p_cap['installed_capacity_mw'] > 0 else "Nameplate"
            ), unsafe_allow_html=True)

        with kpi_c3:
            st.markdown(render_kpi_card(
                title="Regional Energy Off-Take",
                value=f"{p_deliv['latest_annual_twh']:.2f}",
                unit="TWh",
                subtext=f"{p_meta['region']} ({p_deliv['luzon_share_pct']:.1f}% Luzon)",
                status="warning" if p_deliv['luzon_share_pct'] > 10 else "normal",
                badge=f"TransCo {p_deliv['latest_year']}"
            ), unsafe_allow_html=True)

        with kpi_c4:
            st.markdown(render_kpi_card(
                title="PAGASA Normal Max Temp",
                value=f"{p_wx['max_temperature_c']:.1f}",
                unit="°C",
                subtext=f"HI: {p_wx['warmest_month_heat_index_c']:.1f} °C ({p_wx['heat_index_tier']})",
                status="danger" if "DANGER" in p_wx['heat_index_tier'] else "warning",
                badge="Climatology"
            ), unsafe_allow_html=True)

        with kpi_c5:
            st.markdown(render_kpi_card(
                title="Shortage Risk Tier",
                value=p_risk['shortage_risk_tier'].split()[0],
                unit="",
                subtext=f"Heuristic Score: {p_risk['heuristic_score']:.2f} / 1.0",
                status="danger" if "HIGH" in p_risk['shortage_risk_tier'] else "warning" if "ELEVATED" in p_risk['shortage_risk_tier'] else "normal",
                badge="Heuristic Tier"
            ), unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # 1. Power Generation Assets in Province
        st.markdown(f'<div class="section-header">⚡ Commercial Power Generation Assets ({focus_province})</div>', unsafe_allow_html=True)
        prov_plants = get_province_power_plants(focus_province)

        if not prov_plants.empty:
            plant_col_chart, plant_col_table = st.columns([1, 1.4])
            with plant_col_chart:
                fig_tech = px.pie(
                    prov_plants,
                    names="Technology",
                    values="Dependable_Capacity_MW",
                    title=f"Dependable Fuel Mix in {focus_province} ({p_cap['dependable_capacity_mw']:,.0f} MW)",
                    hole=0.55,
                    color_discrete_sequence=["#0284C7", "#00F0FF", "#10B981", "#F59E0B", "#EF4444", "#A855F7"]
                )
                fig_tech.update_traces(textinfo="percent+label", hovertemplate="<b>%{label}</b><br>Capacity: %{value:,.0f} MW<extra></extra>")
                style_plotly_dark(fig_tech, height=330)
                st.plotly_chart(fig_tech, use_container_width=True)

            with plant_col_table:
                display_plants = prov_plants[[
                    "Power_Plant", "Generation_Company", "Technology", 
                    "Installed_Capacity_MW", "Dependable_Capacity_MW", "Primary_Fuel"
                ]].copy()
                st.dataframe(
                    display_plants,
                    use_container_width=True,
                    hide_index=True
                )
                st.caption(f"Source: Official DOE Electric Power Industry Management Bureau (EPIMB) Capacity Bulletin & Verified GenCo Portfolios.")
        else:
            st.info(f"""
            ℹ️ **No Commercial Power Plants Logged in {focus_province}:**  
            There are no large-scale commercial generation facilities registered in {focus_province} within the official DOE 38-plant portfolio.  
            The province relies on high-voltage transmission wheeling from neighboring generating hubs across the Luzon 230/115/69 kV grid.
            """)

        # 2. Regional Energy Delivery & Demand Dynamics
        st.markdown(f'<div class="section-header">📈 Parent Regional Energy Off-Take Dynamics ({p_meta["region"]})</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="font-size: 0.82rem; color: #94A3B8; margin-bottom: 0.75rem;">
            {p_deliv['disclosure']}
        </div>
        """, unsafe_allow_html=True)

        if p_deliv["has_regional_series"] and not p_deliv["annual_series"].empty:
            deliv_c1, deliv_c2 = st.columns([1.5, 1])
            with deliv_c1:
                fig_deliv = px.line(
                    p_deliv["annual_series"],
                    x="Year",
                    y="Energy_Delivery_TWh",
                    title=f"Annual Energy Delivered to {p_meta['regional_entity']} (2013–2025)",
                    markers=True,
                    labels={"Energy_Delivery_TWh": "Energy (TWh)", "Year": "Calendar Year"}
                )
                fig_deliv.update_traces(line_color="#00F0FF", line_width=3, marker=dict(size=7, color="#38BDF8"))
                style_plotly_dark(fig_deliv, height=330)
                st.plotly_chart(fig_deliv, use_container_width=True)

            with deliv_c2:
                # Seasonality of Parent Region
                m_series = p_deliv["monthly_series"]
                if not m_series.empty:
                    m_avg = m_series.groupby("Month_Name")["Energy_Delivery_MWh"].mean().reset_index()
                    m_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
                    m_avg["Month_Name"] = pd.Categorical(m_avg["Month_Name"], categories=m_order, ordered=True)
                    m_avg = m_avg.sort_values("Month_Name")
                    m_avg["Avg_TWh"] = m_avg["Energy_Delivery_MWh"] / 1e6

                    fig_m = px.bar(
                        m_avg,
                        x="Month_Name",
                        y="Avg_TWh",
                        title=f"Monthly Energy Delivery Cycle ({p_meta['regional_entity']})",
                        labels={"Avg_TWh": "Mean (TWh)", "Month_Name": "Month"},
                        color="Avg_TWh",
                        color_continuous_scale="Viridis"
                    )
                    style_plotly_dark(fig_m, height=330)
                    st.plotly_chart(fig_m, use_container_width=True)

        # 3. Interruption Refusal & Scientific Governance Banner
        st.markdown(f'<div class="section-header">🚫 Power Interruption Risk Modeling & Refusal Protocol</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background-color: #2D1515; border: 1px solid #7F1D1D; border-left: 6px solid #EF4444; border-radius: 8px; padding: 1.1rem 1.4rem; margin-bottom: 1.2rem;">
            <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 0.5rem;">
                <div style="display: flex; align-items: center; gap: 0.6rem;">
                    <span style="font-size: 1.35rem;">🚫</span>
                    <div style="font-size: 1.1rem; font-weight: 800; color: #FCA5A5; letter-spacing: 0.5px;">
                        {p_prob['status']}
                    </div>
                </div>
                <span style="background: rgba(239, 68, 68, 0.25); color: #FECACA; font-size: 0.72rem; font-weight: 700; padding: 3px 8px; border-radius: 4px;">
                    Zero Fabricated Percentages Policy
                </span>
            </div>
            <div style="color: #FECACA; font-size: 0.88rem; margin-top: 0.45rem; line-height: 1.5;">
                {p_prob['refusal_reason']}
            </div>
            <div style="background: rgba(0,0,0,0.3); border-radius: 6px; padding: 0.6rem 0.9rem; margin-top: 0.7rem; font-size: 0.78rem; color: #F87171;">
                🛡️ <b>Methodological Boundary:</b> Under ERC Resolution No. 12 (Series of 2020) and Philippine Distribution Code (PDC) standards, 
                customer SAIFI/SAIDI interruptions are audited by franchise area ({p_meta['distribution_utilities']}). 
                Because no verified event logs are bundled with the repository, KISLAP strictly refuses to present synthetic machine learning probabilities as actual interruption risk.
            </div>
        </div>
        """, unsafe_allow_html=True)

        # 4. Heuristic Supply Shortage Risk & Decoupling Declaration
        st.markdown(f'<div class="section-header">🛡️ Heuristic Supply Shortage Risk Evaluation ({focus_province})</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background: rgba(12, 20, 42, 0.75); border: 1px solid #1E2D5A; border-radius: 8px; padding: 1.1rem 1.4rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.6rem;">
                <div>
                    <span style="font-size: 0.75rem; text-transform: uppercase; color: #94A3B8; font-weight: 700;">Shortage Risk Tier:</span>
                    <span style="font-size: 1.15rem; font-weight: 800; color: {'#EF4444' if 'HIGH' in p_risk['shortage_risk_tier'] else '#F59E0B' if 'ELEVATED' in p_risk['shortage_risk_tier'] else '#10B981'}; margin-left: 0.4rem;">
                        {p_risk['shortage_risk_tier']}
                    </span>
                </div>
                <span style="font-size: 0.72rem; background: rgba(56, 189, 248, 0.1); border: 1px solid rgba(56, 189, 248, 0.3); color: #38BDF8; padding: 3px 8px; border-radius: 4px;">
                    {p_risk['score_label']}
                </span>
            </div>
            <div style="font-size: 0.86rem; color: #E2E8F0; line-height: 1.5;">
                • <b>Transmission Corridor:</b> {p_meta['transmission_corridor']}<br>
                • <b>Interconnected Wheeling Note:</b> {p_risk['supply_demand_gap_note']}<br>
                • <b>Climate Factor:</b> Nearest PAGASA station ({p_wx['station_name']}) indicates peak heat index of {p_wx['warmest_month_heat_index_c']} °C ({p_wx['heat_index_tier']}).
            </div>
            <div class="disclaimer-text" style="margin-top: 0.6rem;">{p_risk['disclaimer']}</div>
        </div>
        """, unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # TAB 2: SIDE-BY-SIDE MULTI-PROVINCE COMPARISON
    # -----------------------------------------------------------------------
    with tab_compare:
        st.markdown(f'<div class="section-header">⚖️ Multi-Province Comparison Deck ({len(selected_provinces)} Provinces Selected)</div>', unsafe_allow_html=True)
        st.caption("Side-by-side comparative matrix across verified generation capacity, parent regional demand off-take, and heuristic risk tiers.")

        comp_table_df = build_multi_province_comparison(selected_provinces)

        # Style and render comparison table
        st.dataframe(
            comp_table_df[[
                "Province", "Region", "Grid Type", "Dependable Supply (MW)", 
                "Installed Supply (MW)", "Historical Demand", "Supply Shortage Risk", 
                "Interruption Probability", "Distribution Utility"
            ]].style.map(
                lambda val: "color: #10B981; font-weight: bold;" if "Normal" in str(val)
                else "color: #F59E0B; font-weight: bold;" if "Elevated" in str(val)
                else "color: #EF4444; font-weight: bold;" if "High" in str(val)
                else "color: #94A3B8; font-style: italic;" if "INSUFFICIENT" in str(val) else "",
                subset=["Supply Shortage Risk", "Interruption Probability"]
            ),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # Comparative Bar Charts
        c_chart1, c_chart2 = st.columns(2)
        with c_chart1:
            fig_comp_cap = px.bar(
                comp_table_df.sort_values("Dependable Supply (MW)", ascending=False),
                x="Province",
                y="Dependable Supply (MW)",
                color="Region",
                title="Accredited Dependable Generation Capacity by Province (MW)",
                labels={"Dependable Supply (MW)": "Dependable MW", "Province": "Province"}
            )
            style_plotly_dark(fig_comp_cap, height=350)
            st.plotly_chart(fig_comp_cap, use_container_width=True)

        with c_chart2:
            fig_comp_score = px.bar(
                comp_table_df.sort_values("Heuristic Risk Score", ascending=False),
                x="Province",
                y="Heuristic Risk Score",
                color="Grid Type",
                title="Heuristic Supply Shortage Risk Score (0.0 – 1.0)",
                labels={"Heuristic Risk Score": "Heuristic Score", "Province": "Province"},
                range_y=[0.0, 1.0],
                color_discrete_map={"Interconnected Grid": "#0284C7", "SPUG Island Off-Grid": "#EF4444", "Island Grid": "#F59E0B"}
            )
            style_plotly_dark(fig_comp_score, height=350)
            st.plotly_chart(fig_comp_score, use_container_width=True)

    # -----------------------------------------------------------------------
    # TAB 3: LUZON PROVINCIAL GRID & GEOGRAPHIC RISK MAP
    # -----------------------------------------------------------------------
    with tab_map:
        st.markdown('<div class="section-header">🗺️ Interactive Luzon Grid Infrastructure & Geographic Risk Map</div>', unsafe_allow_html=True)
        st.markdown("""
        <div style="font-size: 0.84rem; color: #CBD5E1; margin-bottom: 0.8rem;">
            🟢 <b>Green:</b> Normal (Adequate Interconnected Reserves) &nbsp;|&nbsp; 
            🟡 <b>Yellow:</b> Elevated Shortage Risk &nbsp;|&nbsp; 
            🔴 <b>Red:</b> High Shortage Risk / Stressed Island Mini-Grid &nbsp;|&nbsp; 
            🔘 <b>Gray:</b> Insufficient Data.<br>
            <i>Note: Marker sizes scale with accredited generation capacity in megawatts (MW). Selected provinces appear highlighted.</i>
        </div>
        """, unsafe_allow_html=True)

        fig_luzon_map = generate_province_map_figure(selected_provinces=selected_provinces)
        st.plotly_chart(fig_luzon_map, use_container_width=True)

        st.caption("Geographic Scope: Strictly LUZON ONLY (NCR, CAR, Regions I–V, and MIMAROPA Off-Grid). Visayas and Mindanao are 100% excluded.")
'''

def update_app_files():
    with open(APP_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Update navigation radio options to include Page 11
    old_nav_block = '''        [
            "📊 Executive Overview",
            "⚡ Electricity Demand Monitoring",
            "🌱 Power Generation and Supply",
            "🗺️ Regional Electricity Analytics",
            "🚨 Grid Alert Center",
            "🛠️ Power Shortage Simulator",
            "🔮 Electricity Demand Forecasting",
            "📈 Electricity Supply Forecasting & Reserves",
            "⚡ Power Interruption Analytics & Risk Prediction",
            "🌡️ External Factors & Supply Constraints"
        ],'''

    new_nav_block = '''        [
            "📊 Executive Overview",
            "⚡ Electricity Demand Monitoring",
            "🌱 Power Generation and Supply",
            "🗺️ Regional Electricity Analytics",
            "🚨 Grid Alert Center",
            "🛠️ Power Shortage Simulator",
            "🔮 Electricity Demand Forecasting",
            "📈 Electricity Supply Forecasting & Reserves",
            "⚡ Power Interruption Analytics & Risk Prediction",
            "🌡️ External Factors & Supply Constraints",
            "🗺️ Province-Level Electricity Monitoring"
        ],'''

    if old_nav_block in content:
        content = content.replace(old_nav_block, new_nav_block, 1)
        print("Navigation radio updated with Page 11.")
    else:
        print("Warning: Navigation block not found.")

    # 2. Add imports for province_monitoring
    import_stmt = '''from province_monitoring import (
    LUZON_PROVINCES,
    validate_luzon_province_scope,
    get_all_provinces,
    get_all_regions,
    get_provinces_by_region,
    get_province_metadata,
    get_province_power_plants,
    calculate_province_capacity_summary,
    get_province_regional_energy_delivery,
    get_province_weather_profile,
    evaluate_province_supply_shortage_risk,
    evaluate_province_interruption_probability,
    build_multi_province_comparison,
    generate_province_map_figure
)
'''
    if "from province_monitoring import" not in content:
        loc = content.find("from pipeline import")
        content = content[:loc] + import_stmt + "\n" + content[loc:]
        print("Imports for province_monitoring added.")

    # 3. Append Page 11 code
    if "elif page_selection == \"🗺️ Province-Level Electricity Monitoring\":" not in content:
        content = content + PAGE11_CODE
        print("Page 11 code appended.")

    # Synchronize to app.py and src/app.py
    with open(APP_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    with open(SRC_APP_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    print("Successfully synchronized app.py and src/app.py!")

if __name__ == "__main__":
    update_app_files()
