"""
scripts/build_page12_app.py
Upgrades app.py and src/app.py to include Page 12 - Provincial Electricity Monitoring
with all required sections, governance callouts, comparison deck, data availability matrix,
and geographical risk map.
"""

import os
import sys

def build_page12_code():
    code = '''# ===========================================================================
# PAGE 12 – PROVINCIAL-LEVEL ELECTRICITY MONITORING & RISK ANALYTICS
# ===========================================================================

elif page_selection == "🏛️ Provincial Electricity Monitoring":
    render_header(
        "Page 12 — Provincial Electricity Monitoring & Sub-National Grid Analytics",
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

    filter_col1, filter_col2, filter_col3, filter_col4 = st.columns([1.1, 1.2, 1.8, 0.9])

    with filter_col1:
        selected_region = st.selectbox(
            "Filter by Administrative Region:",
            get_all_regions(),
            index=0,
            help="Filter provinces by official administrative region (e.g. NCR, CAR, Region I–V, MIMAROPA)."
        )

    with filter_col2:
        search_kw = st.text_input(
            "Search Province, Capital, or DU:",
            value="",
            placeholder="e.g. Batangas, Meralco, Baguio...",
            help="Filter candidate provinces by name, provincial capital, or franchised electric cooperative/utility."
        )

    # Compute candidate province list based on regional filter and search keyword
    candidate_provinces = search_provinces(search_kw, selected_region)
    if not candidate_provinces:
        st.info(f"No provinces matched search query '{search_kw}' in {selected_region}. Showing all provinces in region.")
        candidate_provinces = get_provinces_by_region(selected_region)

    with filter_col3:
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

    with filter_col4:
        st.markdown('<div style="font-size: 0.78rem; font-weight: 700; color: #94A3B8; margin-bottom: 0.35rem;">⚡ Quick Actions</div>', unsafe_allow_html=True)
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

    # 3. Main Analytical Tabs Deck (4 Tabs)
    tab_single, tab_compare, tab_matrix, tab_map = st.tabs([
        "🏢 Single Province Operations Deep-Dive",
        "⚖️ Side-by-Side Province Comparison",
        "📊 Provincial Data Availability Matrix",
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
        p_comp = calculate_province_data_completeness(focus_province)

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

        # Top Operations KPI Row (6 Metrics)
        kpi_c1, kpi_c2, kpi_c3, kpi_c4, kpi_c5, kpi_c6 = st.columns(6)
        with kpi_c1:
            st.markdown(render_kpi_card(
                title="Dependable Generation",
                value=f"{p_cap['dependable_capacity_mw']:,.0f}",
                unit="MW",
                subtext=f"{p_cap['plant_count']} Commercial Plant(s)",
                status="info" if p_cap['dependable_capacity_mw'] > 0 else "neutral",
                badge="DOE Accredited" if p_cap['dependable_capacity_mw'] > 0 else "0 MW"
            ), unsafe_allow_html=True)

        with kpi_c2:
            st.markdown(render_kpi_card(
                title="Installed Capacity",
                value=f"{p_cap['installed_capacity_mw']:,.0f}",
                unit="MW",
                subtext=f"Derated: {p_cap['derated_capacity_mw']:,.0f} MW",
                status="normal" if p_cap['installed_capacity_mw'] > 0 else "neutral",
                badge=f"{p_cap['accreditation_factor_pct']:.0f}% Factor" if p_cap['installed_capacity_mw'] > 0 else "0 MW"
            ), unsafe_allow_html=True)

        with kpi_c3:
            st.markdown(render_kpi_card(
                title="Regional Off-Take",
                value=f"{p_deliv['latest_annual_twh']:.2f}",
                unit="TWh",
                subtext=f"{p_meta['region']} ({p_deliv['luzon_share_pct']:.1f}% Luzon)",
                status="warning" if p_deliv['luzon_share_pct'] > 10 else "normal",
                badge="Regional Proxy"
            ), unsafe_allow_html=True)

        with kpi_c4:
            st.markdown(render_kpi_card(
                title="PAGASA Temp Normal",
                value=f"{p_wx['mean_temperature_c']:.1f}",
                unit="°C",
                subtext=f"Max: {p_wx['max_temperature_c']:.1f}°C ({p_wx['heat_index_tier']})",
                status="warning" if p_wx['mean_temperature_c'] > 27.5 else "info",
                badge="Climatology"
            ), unsafe_allow_html=True)

        with kpi_c5:
            st.markdown(render_kpi_card(
                title="Interruption Records",
                value="Data Not Available",
                unit="",
                subtext="0 Verified Events in Repo",
                status="danger",
                badge="Data Gap"
            ), unsafe_allow_html=True)

        with kpi_c6:
            st.markdown(render_kpi_card(
                title="Data Completeness",
                value=f"{p_comp['completeness_pct']:.0f}%",
                unit="",
                subtext=f"{p_comp['total_score']:.1f} / {p_comp['total_possible']:.0f} Indicators",
                status="normal" if p_comp['completeness_pct'] >= 40 else "warning",
                badge="Audited"
            ), unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # -------------------------------------------------------------------
        # SECTION 1: PROVINCIAL DEMAND MONITORING
        # -------------------------------------------------------------------
        st.markdown('<div class="section-header">📈 Provincial Electricity Demand Monitoring & Regional Off-Take</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background: rgba(12, 20, 42, 0.75); border: 1px solid #1E2D5A; border-left: 4px solid #38BDF8; border-radius: 8px; padding: 0.85rem 1.25rem; margin-bottom: 1.2rem;">
            <b style="color: #38BDF8; font-size: 0.95rem;">⚡ Official Demand Data Governance: Luzon Grid-Level Demand — Not Provincial Demand</b><br>
            <div style="font-size: 0.82rem; color: #CBD5E1; line-height: 1.5; margin-top: 0.35rem;">
                Official hourly electricity demand is published solely at the <b>Luzon Interconnected Grid level</b> (113,952 hourly observations, 2013–2025; historical peak: 15,006 MW).
                Individual provincial hourly demand time-series are <b>not</b> recorded in official public datasets.
                <b>KISLAP strictly prohibits artificial or equal disaggregation of grid demand among provinces.</b><br>
                Below is the verified historical energy delivery to TransCo transmission substations serving <b>{p_meta['regional_entity']}</b>, utilized as the official parent regional proxy.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if p_deliv["has_regional_series"] and not p_deliv["annual_series"].empty:
            deliv_c1, deliv_c2 = st.columns([1.5, 1])
            with deliv_c1:
                fig_deliv = px.line(
                    p_deliv["annual_series"],
                    x="Year",
                    y="Energy_Delivery_TWh",
                    title=f"Annual Energy Delivered to {p_meta['regional_entity']} TransCo Substations (2013–2025)",
                    markers=True,
                    labels={"Energy_Delivery_TWh": "Energy (TWh)", "Year": "Calendar Year"}
                )
                fig_deliv.update_traces(line_color="#00F0FF", line_width=3, marker=dict(size=7, color="#38BDF8"))
                style_plotly_dark(fig_deliv, height=330)
                st.plotly_chart(fig_deliv, use_container_width=True)

            with deliv_c2:
                if p_deliv["monthly_series"] is not None and not p_deliv["monthly_series"].empty:
                    m_avg = p_deliv["monthly_series"].groupby("Month_Name")["Energy_Delivery_MWh"].mean().reset_index()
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
        else:
            st.info(f"Regional TransCo energy off-take data is unavailable for {p_meta['region']}.")

        st.markdown("<br>", unsafe_allow_html=True)

        # -------------------------------------------------------------------
        # SECTION 2: PROVINCIAL SUPPLY & POWER GENERATION
        # -------------------------------------------------------------------
        st.markdown(f'<div class="section-header">⚡ Commercial Power Generation Assets ({focus_province})</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background: rgba(12, 20, 42, 0.6); border: 1px solid #1E2D5A; border-radius: 8px; padding: 0.75rem 1.1rem; margin-bottom: 1rem; font-size: 0.82rem; color: #CBD5E1; line-height: 1.5;">
            ⚡ <b>Key Engineering Distinctions:</b><br>
            • <b>Installed Capacity ≠ Dependable Capacity:</b> Nameplate rating differs from accredited dependable capacity due to ambient derating and plant degradation.<br>
            • <b>Dependable Capacity ≠ Actual Available Supply:</b> Units undergo planned maintenance, forced outages, and fuel limitations.<br>
            • <b>Actual Generation ≠ Local Electricity Consumption:</b> Luzon operates a synchronized bulk transmission grid. Generating stations wheel bulk power across provincial borders according to Kirchhoff's laws.<br>
            • <b>Interconnection Realism:</b> Power plants in {focus_province} do <b>not</b> exclusively supply {focus_province}.
        </div>
        """, unsafe_allow_html=True)

        prov_plants = get_province_power_plants(focus_province)

        if not prov_plants.empty:
            plant_col_chart, plant_col_table = st.columns([1, 1.4])
            with plant_col_chart:
                fig_tech = px.pie(
                    prov_plants,
                    names="Technology",
                    values="Dependable_Capacity_MW",
                    title=f"Dependable Fuel Mix in {focus_province} ({p_cap['dependable_capacity_mw']:,.0f} MW Total)",
                    hole=0.55,
                    color_discrete_sequence=["#0284C7", "#00F0FF", "#10B981", "#F59E0B", "#EF4444", "#A855F7"]
                )
                fig_tech.update_traces(textinfo="percent+label", hovertemplate="<b>%{label}</b><br>Capacity: %{value:,.1f} MW<br>Share: %{percent}")
                style_plotly_dark(fig_tech, height=330)
                st.plotly_chart(fig_tech, use_container_width=True)

            with plant_col_table:
                display_plants = prov_plants[[
                    "Power_Plant", "Generation_Company", "Technology",
                    "Installed_Capacity_MW", "Dependable_Capacity_MW", "Grid_Connection"
                ]].copy()
                display_plants["Actual_Generation"] = "Data Not Available"
                display_plants["Operational_Status"] = "Commercial Operation"
                display_plants["Data_Source"] = "DOE EPIMB Official Bulletins"
                display_plants.columns = [
                    "Power Plant", "GenCo", "Technology", "Installed (MW)", "Dependable (MW)",
                    "Connection", "Actual Gen", "Status", "Data Source"
                ]
                st.dataframe(
                    display_plants,
                    use_container_width=True,
                    hide_index=True
                )
                st.caption(f"Source: Official DOE Electric Power Industry Management Bureau (EPIMB) Capacity Bulletins • {len(prov_plants)} verified commercial plant(s).")
        else:
            st.info(f"""
            ℹ️ **No Commercial Power Plants Logged in {focus_province}:**
            There are no large-scale commercial generation facilities registered in {focus_province} within the official DOE GenCo portfolio.
            The province relies entirely on high-voltage transmission wheeling from neighboring generating hubs across the interconnected Luzon Grid.
            """)

        st.markdown("<br>", unsafe_allow_html=True)

        # -------------------------------------------------------------------
        # SECTION 3: PROVINCIAL INTERRUPTION ANALYTICS
        # -------------------------------------------------------------------
        st.markdown('<div class="section-header">🚫 Power Interruption Risk Modeling & Refusal Protocol</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background-color: #2D1515; border: 1px solid #7F1D1D; border-left: 6px solid #EF4444; border-radius: 8px; padding: 1rem 1.25rem; margin-bottom: 1rem;">
            <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 0.5rem;">
                <div style="display: flex; align-items: center; gap: 0.6rem;">
                    <span style="font-size: 1.35rem;">🚫</span>
                    <div style="font-size: 1.05rem; font-weight: 800; color: #FCA5A5; letter-spacing: 0.5px;">
                        {p_prob.get('refusal_heading', 'Insufficient Verified Interruption Data for Provincial Prediction')}
                    </div>
                </div>
                <span style="background: rgba(239, 68, 68, 0.25); color: #FECACA; font-size: 0.72rem; font-weight: 700; padding: 2px 8px; border-radius: 4px;">
                    Zero Fabricated Percentages Policy
                </span>
            </div>
            <div style="color: #FECACA; font-size: 0.85rem; margin-top: 0.5rem; line-height: 1.5;">
                {p_prob['refusal_reason']}
            </div>
            <div style="background: rgba(0,0,0,0.3); border-radius: 6px; padding: 0.6rem 0.9rem; margin-top: 0.6rem; font-size: 0.78rem; color: #E2E8F0;">
                🛡️ <b>Regulatory Standard:</b> Under ERC Resolution No. 12 (Series of 2020) and Philippine Distribution Code (PDC), customer SAIFI/SAIDI interruptions are audited by distribution franchise area ({p_meta['distribution_utilities']}).
                Because no verified event logs are bundled with the repository, KISLAP strictly refuses to present synthetic or fabricated brownout probabilities.
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Interruption indicators table
        int_c1, int_c2 = st.columns([1.2, 1])
        with int_c1:
            int_df = pd.DataFrame([
                {"Indicator": "Total Verified Outage Events", "Value": "Data Not Available (0 Verified Records in Repo)", "Classification": "Unavailable Data"},
                {"Indicator": "Interruption Frequency (Events/Year)", "Value": "Data Not Available", "Classification": "Unavailable Data"},
                {"Indicator": "Average Outage Duration (Hours)", "Value": "Data Not Available", "Classification": "Unavailable Data"},
                {"Indicator": "System Average Interruption Frequency Index (SAIFI)", "Value": "Data Not Available (DU Audited Only)", "Classification": "Unavailable Data"},
                {"Indicator": "System Average Interruption Duration Index (SAIDI)", "Value": "Data Not Available (DU Audited Only)", "Classification": "Unavailable Data"},
                {"Indicator": "Customer Average Interruption Duration Index (CAIDI)", "Value": "Data Not Available", "Classification": "Unavailable Data"},
                {"Indicator": "Primary Historical Causes", "Value": "Data Not Available (Requires Utility Feeder Logs)", "Classification": "Unavailable Data"},
                {"Indicator": "Franchised Distribution Utilities", "Value": p_meta['distribution_utilities'], "Classification": "Verified Actual Data"}
            ])
            st.dataframe(int_df, use_container_width=True, hide_index=True)

        with int_c2:
            st.markdown(f"""
            <div style="background: rgba(12, 20, 42, 0.75); border: 1px solid #1E2D5A; border-radius: 8px; padding: 0.85rem 1.1rem; font-size: 0.82rem; color: #CBD5E1; line-height: 1.5;">
                <b style="color: #38BDF8;">Distribution Utility & Regulatory Accountability:</b><br>
                • <b>Franchise Area:</b> {p_meta['distribution_utilities']}<br>
                • <b>Regulatory Standard:</b> ERC Resolution No. 12, Series of 2020<br>
                • <b>Reliability Threshold:</b> Distribution utilities must submit monthly feeder reliability logs to the Energy Regulatory Commission (ERC).<br>
                • <b>Transmission Outage vs. Distribution Outage:</b> Forced outages on NGCP transmission lines affect bulk wheeling, whereas tree branches and local transformer overloads affect distribution feeders.
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # -------------------------------------------------------------------
        # SECTION 4: PROVINCIAL WEATHER & CLIMATOLOGY MONITORING
        # -------------------------------------------------------------------
        st.markdown(f'<div class="section-header">🌡️ Provincial Weather & Climatology Monitoring ({focus_province})</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background: rgba(12, 20, 42, 0.6); border: 1px solid #1E2D5A; border-left: 4px solid #10B981; border-radius: 8px; padding: 0.75rem 1.1rem; margin-bottom: 1rem; font-size: 0.82rem; color: #CBD5E1; line-height: 1.5;">
            🌡️ <b>Data Provenance:</b> Monthly Climatological Normals derived from PAGASA Synoptic Station: <b>{p_wx['station_name']}</b>.<br>
            <i>Notice: These represent 30-year climatological normal baselines, NOT current real-time observations. Current real-time weather feeds require dedicated API integration.</i>
        </div>
        """, unsafe_allow_html=True)

        if p_wx["station_series"] is not None and not p_wx["station_series"].empty:
            wx_col1, wx_col2 = st.columns([1.5, 1])
            with wx_col1:
                fig_wx = px.line(
                    p_wx["station_series"],
                    x="Month_Name",
                    y=["Mean_Temp_C", "Max_Temp_C", "Min_Temp_C"],
                    title=f"Monthly Temperature Climatology ({p_wx['station_name']})",
                    markers=True,
                    labels={"value": "Temperature (°C)", "Month_Name": "Month", "variable": "Metric"},
                    color_discrete_map={"Mean_Temp_C": "#00F0FF", "Max_Temp_C": "#EF4444", "Min_Temp_C": "#38BDF8"}
                )
                style_plotly_dark(fig_wx, height=330)
                st.plotly_chart(fig_wx, use_container_width=True)

            with wx_col2:
                fig_rain = px.bar(
                    p_wx["station_series"],
                    x="Month_Name",
                    y="Rainfall_mm",
                    title=f"Monthly Rainfall Climatology (mm)",
                    labels={"Rainfall_mm": "Rainfall (mm)", "Month_Name": "Month"},
                    color="Rainfall_mm",
                    color_continuous_scale="Teal"
                )
                style_plotly_dark(fig_rain, height=330)
                st.plotly_chart(fig_rain, use_container_width=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # -------------------------------------------------------------------
        # SECTION 5: HEURISTIC SUPPLY SHORTAGE RISK EVALUATION
        # -------------------------------------------------------------------
        st.markdown(f'<div class="section-header">🛡️ Heuristic Supply Shortage Risk Evaluation ({focus_province})</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background: rgba(12, 20, 42, 0.75); border: 1px solid #1E2D5A; border-radius: 8px; padding: 1rem 1.35rem; margin-bottom: 1.2rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.5rem;">
                <div>
                    <span style="font-size: 0.75rem; text-transform: uppercase; color: #94A3B8; font-weight: 700;">Sub-National Shortage Risk Assessment:</span>
                    <span style="font-size: 1.15rem; font-weight: 800; color: {'#EF4444' if 'HIGH' in p_risk['shortage_risk_tier'] else '#F59E0B' if 'ELEVATED' in p_risk['shortage_risk_tier'] else '#10B981'}; margin-left: 0.5rem;">
                        {p_risk['shortage_risk_tier']}
                    </span>
                </div>
                <span style="font-size: 0.72rem; background: rgba(56, 189, 248, 0.1); border: 1px solid rgba(56, 189, 248, 0.3); color: #38BDF8; padding: 2px 8px; border-radius: 4px;">
                    {p_risk['score_label']}
                </span>
            </div>
            <div style="font-size: 0.86rem; color: #E2E8F0; line-height: 1.5;">
                • <b>Transmission Corridor:</b> {p_meta['transmission_corridor']}<br>
                • <b>Interconnected Wheeling Note:</b> {p_risk['supply_demand_gap_note']}<br>
                • <b>Climate Factor:</b> Nearest PAGASA station ({p_wx['station_name']}) indicates peak heat index of {p_wx['warmest_month_heat_index_c']}°C ({p_wx['heat_index_tier']}).
            </div>
            <div class="disclaimer-text" style="margin-top: 0.6rem;">{p_risk['disclaimer']}</div>
        </div>
        """, unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # TAB 2: SIDE-BY-SIDE MULTI-PROVINCE COMPARISON
    # -----------------------------------------------------------------------
    with tab_compare:
        st.markdown(f'<div class="section-header">⚖️ Multi-Province Comparison Deck ({len(selected_provinces)} Provinces Selected)</div>', unsafe_allow_html=True)
        st.caption("Side-by-side comparative matrix across verified generation capacity, parent regional demand off-take, climatology, and heuristic risk tiers.")

        comp_table_df = build_multi_province_comparison(selected_provinces)

        # Style and render comparison table
        display_comp_cols = [
            "Province", "Region", "Grid Type", "Peak Demand", "Actual Generation",
            "Installed Capacity (MW)", "Dependable Capacity (MW)", "Verified Interruptions",
            "Average Interruption Duration", "Temperature (°C)", "Data Completeness (%)",
            "Supply Shortage Risk", "Heuristic Risk Score", "Distribution Utility"
        ]
        available_comp_cols = [c for c in display_comp_cols if c in comp_table_df.columns]

        st.dataframe(
            comp_table_df[available_comp_cols].style.map(
                lambda val: "color: #10B981; font-weight: bold;" if "Normal" in str(val)
                else "color: #F59E0B; font-weight: bold;" if "Elevated" in str(val)
                else "color: #EF4444; font-weight: bold;" if "High" in str(val)
                else "color: #94A3B8; font-style: italic;" if "Data Not Available" in str(val) or "INSUFFICIENT" in str(val) else "",
                subset=[c for c in ["Supply Shortage Risk", "Peak Demand", "Actual Generation", "Verified Interruptions"] if c in available_comp_cols]
            ),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # Comparative Bar Charts (4 Charts)
        c_chart1, c_chart2 = st.columns(2)
        with c_chart1:
            fig_comp_cap = px.bar(
                comp_table_df.sort_values("Dependable Capacity (MW)", ascending=False),
                x="Province",
                y="Dependable Capacity (MW)",
                color="Region",
                title="Accredited Dependable Generation Capacity by Province (MW)",
                labels={"Dependable Capacity (MW)": "Dependable MW", "Province": "Province"}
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
                color_discrete_map={"Interconnected Grid": "#0284C7", "SPUG Island Off-Grid": "#EF4444", "Island Off-Grid Mini-Grid": "#EF4444"}
            )
            style_plotly_dark(fig_comp_score, height=350)
            st.plotly_chart(fig_comp_score, use_container_width=True)

        c_chart3, c_chart4 = st.columns(2)
        with c_chart3:
            fig_comp_wx = px.bar(
                comp_table_df.sort_values("Temperature (°C)", ascending=False),
                x="Province",
                y="Temperature (°C)",
                color="Region",
                title="Climatological Mean Temperature across Selected Provinces (°C)",
                labels={"Temperature (°C)": "Mean Temp (°C)", "Province": "Province"}
            )
            style_plotly_dark(fig_comp_wx, height=350)
            st.plotly_chart(fig_comp_wx, use_container_width=True)

        with c_chart4:
            fig_comp_data = px.bar(
                comp_table_df.sort_values("Data Completeness (%)", ascending=False),
                x="Province",
                y="Data Completeness (%)",
                color="Grid Type",
                title="Data Completeness Score across Selected Provinces (%)",
                labels={"Data Completeness (%)": "Completeness (%)", "Province": "Province"},
                range_y=[0, 100]
            )
            style_plotly_dark(fig_comp_data, height=350)
            st.plotly_chart(fig_comp_data, use_container_width=True)

    # -----------------------------------------------------------------------
    # TAB 3: PROVINCIAL DATA AVAILABILITY MATRIX & ANALYTICS
    # -----------------------------------------------------------------------
    with tab_matrix:
        st.markdown('<div class="section-header">📊 Complete 39-Province Sub-National Data Governance Matrix</div>', unsafe_allow_html=True)
        st.markdown("""
        <div style="font-size: 0.84rem; color: #CBD5E1; margin-bottom: 0.8rem; line-height: 1.5;">
            Auditing all 39 Luzon provincial entities against 9 core operational indicators.
            Classified under KISLAP Data Governance Standards into Verified Actual Data, Historical Data, Proxy/Regional Data, and Unavailable Data.
        </div>
        """, unsafe_allow_html=True)

        matrix_df = get_province_data_availability_matrix()

        # Summary KPIs for matrix
        m_kpi1, m_kpi2, m_kpi3, m_kpi4 = st.columns(4)
        with m_kpi1:
            st.markdown(render_kpi_card(
                title="Total Luzon Entities",
                value="39",
                unit="Provinces",
                subtext="NCR + 38 Provinces",
                status="info",
                badge="100% Luzon"
            ), unsafe_allow_html=True)
        with m_kpi2:
            st.markdown(render_kpi_card(
                title="Generation Hubs",
                value="18",
                unit="Provinces",
                subtext="Host Commercial Plants",
                status="normal",
                badge="13,799.8 MW Dep"
            ), unsafe_allow_html=True)
        with m_kpi3:
            st.markdown(render_kpi_card(
                title="Pure Wheeling Sinks",
                value="21",
                unit="Provinces",
                subtext="0 MW Local Portfolio",
                status="warning",
                badge="Grid Dependent"
            ), unsafe_allow_html=True)
        with m_kpi4:
            st.markdown(render_kpi_card(
                title="Island Off-Grid SPUG",
                value="6",
                unit="Provinces",
                subtext="Isolated from Main Grid",
                status="danger",
                badge="SPUG Mini-Grids"
            ), unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Render complete matrix table
        st.dataframe(
            matrix_df.style.map(
                lambda val: "color: #10B981; font-weight: bold;" if "Verified Available" in str(val) or "PAGASA" in str(val)
                else "color: #38BDF8;" if "Regional Proxy" in str(val) or "Luzon Grid" in str(val)
                else "color: #EF4444; font-style: italic;" if "Data Not Available" in str(val) or "Refused" in str(val) else "",
                subset=["Historical Demand", "Actual Generation", "Installed Capacity", "Dependable Capacity", "Available Supply", "Power Interruptions", "Weather / Temp", "Plant Locations", "Forecasting Ready"]
            ),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("<br>", unsafe_allow_html=True)

        # Completeness Distribution Chart
        m_c1, m_c2 = st.columns(2)
        with m_c1:
            fig_hist = px.histogram(
                matrix_df,
                x="Data Completeness (%)",
                nbins=10,
                color="Region",
                title="Distribution of Data Completeness Scores Across 39 Luzon Provinces",
                labels={"Data Completeness (%)": "Completeness (%)", "count": "Province Count"}
            )
            style_plotly_dark(fig_hist, height=340)
            st.plotly_chart(fig_hist, use_container_width=True)

        with m_c2:
            all_plants_df = load_genco_portfolio_cached()
            fuel_agg = all_plants_df.groupby("Technology")["Dependable_Capacity_MW"].sum().reset_index()
            fig_fleet = px.pie(
                fuel_agg,
                names="Technology",
                values="Dependable_Capacity_MW",
                title="Luzon Commercial Generation Fleet Fuel Mix (Dependable MW)",
                hole=0.5,
                color_discrete_sequence=["#0284C7", "#00F0FF", "#10B981", "#F59E0B", "#EF4444", "#A855F7"]
            )
            style_plotly_dark(fig_fleet, height=340)
            st.plotly_chart(fig_fleet, use_container_width=True)

    # -----------------------------------------------------------------------
    # TAB 4: LUZON PROVINCIAL GRID & GEOGRAPHIC RISK MAP
    # -----------------------------------------------------------------------
    with tab_map:
        st.markdown('<div class="section-header">🗺️ Interactive Luzon Grid Infrastructure & Geographic Risk Map</div>', unsafe_allow_html=True)
        st.markdown("""
        <div style="font-size: 0.84rem; color: #CBD5E1; margin-bottom: 0.8rem;">
            🟢 <b>Green:</b> Normal (Adequate Interconnected Reserves) &nbsp;|&nbsp;
            🟡 <b>Yellow:</b> Elevated Shortage Risk &nbsp;|&nbsp;
            🔴 <b>Red:</b> High Shortage Risk / Stressed Island Mini-Grid &nbsp;|&nbsp;
            🔘 <b>Gray:</b> Insufficient Data.<br>
            <i>Note: Marker sizes scale with accredited generation capacity in megawatts (MW). Selected provinces feature white highlighted borders.</i>
        </div>
        """, unsafe_allow_html=True)

        fig_luzon_map = generate_province_map_figure(selected_provinces=selected_provinces)
        st.plotly_chart(fig_luzon_map, use_container_width=True)

        st.caption("Geographic Scope: Strictly LUZON ONLY (NCR, CAR, Regions I–V, and MIMAROPA Off-Grid). Visayas and Mindanao 100% excluded.")
'''
    return code

def patch_app_file(filepath):
    print(f"Patching {filepath}...")
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Update imports
    old_import_target = "generate_province_map_figure"
    new_imports = "generate_province_map_figure,\n    search_provinces,\n    calculate_province_data_completeness,\n    get_province_data_availability_matrix,\n    load_genco_portfolio_cached"
    if "load_genco_portfolio_cached" not in content and old_import_target in content:
        content = content.replace(old_import_target, new_imports, 1)
        print("Updated province_monitoring imports with load_genco_portfolio_cached.")

    # 2. Update navigation radio
    old_radio = '"🗺️ Province-Level Electricity Monitoring"'
    new_radio = '"🏛️ Provincial Electricity Monitoring"'
    if old_radio in content:
        content = content.replace(old_radio, new_radio, 1)
        print("Updated sidebar radio label to '🏛️ Provincial Electricity Monitoring'.")

    # 3. Add normalization alias before Page 1
    norm_alias = """
# Alias normalization for provincial monitoring navigation
if page_selection in ["🗺️ Province-Level Electricity Monitoring", "🗺️ Provincial Electricity Monitoring"]:
    page_selection = "🏛️ Provincial Electricity Monitoring"
"""
    if "Alias normalization for provincial monitoring" not in content:
        page1_target = 'if page_selection == "📊 Executive Overview":'
        if page1_target in content:
            content = content.replace(page1_target, norm_alias.strip() + "\n\n" + page1_target, 1)
            print("Added navigation alias normalization.")

    # 4. Replace Page 11/12 block
    page_start_target = 'elif page_selection == "🏛️ Provincial Electricity Monitoring":'
    pos_start = content.find(page_start_target)
    if pos_start == -1:
        page_start_target = 'elif (\n    page_selection == "🗺️ Province-Level Electricity Monitoring"'
        pos_start = content.find(page_start_target)
    if pos_start == -1:
        page_start_target = 'elif page_selection == "🗺️ Province-Level Electricity Monitoring":'
        pos_start = content.find(page_start_target)

    if pos_start != -1:
        new_page_code = build_page12_code()
        content = content[:pos_start] + new_page_code + "\n"
        print(f"Successfully replaced Page 12 implementation in {filepath}.")
    else:
        print(f"ERROR: Could not locate page start pattern in {filepath}!")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Saved {filepath}.")

if __name__ == "__main__":
    patch_app_file("app.py")
    patch_app_file("src/app.py")
    print("Done!")
