"""
scripts/patch_add_page13.py
Integrates Page 13 (Interactive Luzon Geospatial Intelligence Map) into app.py and src/app.py:
1. Adds geospatial_engine imports.
2. Adds "🗺️ Interactive Geospatial Intelligence Map" to navigation options.
3. Implements complete Page 13 code block with filters, 8 layers, map visualizer, and 12-point dossier.
4. Keeps both app.py and src/app.py 100% synchronized.
"""

import os

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_PATHS = [
    os.path.join(PROJECT_DIR, "app.py"),
    os.path.join(PROJECT_DIR, "src", "app.py")
]

page13_code = '''

# ===========================================================================
# PAGE 13 - INTERACTIVE LUZON GEOSPATIAL INTELLIGENCE MAP
# ===========================================================================

elif page_selection == "🗺️ Interactive Geospatial Intelligence Map":
    render_header(
        "Page 13 - Interactive Luzon Geospatial Intelligence Map",
        "Geographical Energy Intelligence Platform: Power Generation Infrastructure, Grid Interconnections, Climatology, and Supply Risk"
    )

    # 1. Top Filter Controls
    f_col1, f_col2, f_col3, f_col4 = st.columns([1.2, 1.2, 1.2, 1.2])
    with f_col1:
        map_region = st.selectbox(
            "Filter Region:",
            options=["All Regions", "NCR", "CAR", "Region I", "Region II", "Region III", "Region IV-A", "Region IV-B", "Region V"],
            index=0,
            key="map_region_filter"
        )
    with f_col2:
        map_tech = st.selectbox(
            "Filter Technology:",
            options=[
                "All Technologies",
                "Natural Gas",
                "Coal",
                "Hydro",
                "Geothermal",
                "Wind",
                "Solar",
                "Oil-Based",
                "Battery Energy Storage"
            ],
            index=0,
            key="map_tech_filter"
        )
    with f_col3:
        map_grid = st.selectbox(
            "Filter Grid Connection:",
            options=["All Connections", "Grid-Connected", "Off-Grid / SPUG"],
            index=0,
            key="map_grid_filter"
        )
    with f_col4:
        all_gencos = [
            "All GenCos",
            "San Miguel Global Power",
            "Aboitiz Power",
            "First Gen Corporation",
            "ACEN Corporation",
            "TeaM Energy",
            "DMCI Power (SCPC)",
            "National Power Corporation (NPC-SPUG)",
            "1590 EC / Bauang",
            "San Roque Power Corp",
            "NorthWind Power",
            "North Luzon Renewables"
        ]
        map_genco = st.selectbox(
            "Filter Generating Company:",
            options=all_gencos,
            index=0,
            key="map_genco_filter"
        )

    # Secondary Filter Row: Focused Provinces & Forecast Horizon
    f2_col1, f2_col2, f2_col3 = st.columns([2.5, 1.5, 0.8])
    with f2_col1:
        candidate_provinces = get_provinces_by_region(map_region)
        map_selected_provs = st.multiselect(
            "Select Focused Provinces (Highlights on Map & Dossier):",
            options=candidate_provinces,
            default=candidate_provinces[:5] if len(candidate_provinces) >= 5 else candidate_provinces,
            key="map_prov_multiselect"
        )
    with f2_col2:
        map_horizon = st.selectbox(
            "Layer H Forecast Horizon:",
            options=[
                "24h Ahead (Peak Day)",
                "48h Ahead",
                "72h Ahead",
                "168h Ahead (Weekly)",
                "1-Month Ahead (Peak Outlook)"
            ],
            index=0,
            key="map_forecast_horizon"
        )
    with f2_col3:
        st.markdown("<div style=\'height: 28px;\'></div>", unsafe_allow_html=True)
        if st.button("🔄 Reset", use_container_width=True, key="reset_map_filters"):
            st.session_state["map_region_filter"] = "All Regions"
            st.session_state["map_tech_filter"] = "All Technologies"
            st.session_state["map_grid_filter"] = "All Connections"
            st.session_state["map_genco_filter"] = "All GenCos"
            st.session_state["map_forecast_horizon"] = "24h Ahead (Peak Day)"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # 2. Map Layer Control Center (Task 3)
    st.markdown(\'<div class="section-header">🎛️ Map Layer Control Center</div>\', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size: 0.82rem; color: #94A3B8; margin-bottom: 0.6rem;">
        Activate or deactivate individual thematic map layers. Each layer corresponds to audited empirical infrastructure or exploratory screening models.
    </div>
    """, unsafe_allow_html=True)

    all_map_layers = [
        "Layer A: Provincial Overview",
        "Layer B: Electricity Demand & Delivery",
        "Layer C: Power Generation Plants",
        "Layer D: Generation Capacity",
        "Layer E: Weather & Temperature",
        "Layer F: Verified Current Power Interruptions",
        "Layer G: Supply-Shortage Risk",
        "Layer H: Future Electricity Forecast"
    ]

    selected_layers = st.multiselect(
        "Active Map Layers:",
        options=all_map_layers,
        default=[
            "Layer A: Provincial Overview",
            "Layer C: Power Generation Plants",
            "Layer G: Supply-Shortage Risk"
        ],
        key="active_map_layers_selector",
        help="Select any combination of thematic layers to display on the interactive map."
    )

    # Layer Status Cards (Visual Quick Indicators)
    l_c1, l_c2, l_c3, l_c4 = st.columns(4)
    with l_c1:
        st.markdown(render_kpi_card(
            title="Mapped Plants (Layer C)",
            value=f"{len(load_verified_power_plant_geospatial()):d}",
            unit="Sites",
            subtext="Verified physical coordinates",
            status="info",
            badge="DOE EPIMB"
        ), unsafe_allow_html=True)
    with l_c2:
        st.markdown(render_kpi_card(
            title="Weather Stations (Layer E)",
            value="6",
            unit="PAGASA",
            subtext="1991–2020 Standard Normals",
            status="normal",
            badge="Climatology"
        ), unsafe_allow_html=True)
    with l_c3:
        st.markdown(render_kpi_card(
            title="Current Outages (Layer F)",
            value="0 Verified",
            unit="",
            subtext="No fake outages plotted",
            status="danger",
            badge="Refusal Rule"
        ), unsafe_allow_html=True)
    with l_c4:
        st.markdown(render_kpi_card(
            title="Forecast Horizon (Layer H)",
            value=map_horizon.split(" ")[0],
            unit="",
            subtext="Whole Luzon Grid Pool",
            status="warning",
            badge="Grid-Level"
        ), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. Main Geospatial Intelligence Map Display
    st.markdown(\'<div class="section-header">🗺️ Interactive Luzon Geospatial Intelligence Visualizer</div>\', unsafe_allow_html=True)
    
    # Layer F Callout if active
    if "Layer F: Verified Current Power Interruptions" in selected_layers:
        st.markdown("""
        <div style="background: rgba(100, 116, 139, 0.15); border: 1px solid #475569; border-left: 4px solid #64748B; border-radius: 6px; padding: 0.6rem 0.9rem; margin-bottom: 0.8rem; font-size: 0.82rem; color: #CBD5E1;">
            ℹ️ <b>Layer F Notice:</b> <code>No verified current power interruption reports available.</code><br>
            Under KISLAP anti-fabrication standards, brownouts are not inferred from weather or demand. Zero synthetic outage markers are plotted.
        </div>
        """, unsafe_allow_html=True)

    fig_geo = generate_interactive_luzon_geospatial_map(
        selected_provinces=map_selected_provs,
        visible_layers=selected_layers,
        filter_technology=map_tech,
        filter_genco=map_genco,
        filter_grid_type=map_grid,
        forecast_horizon=map_horizon
    )
    st.plotly_chart(fig_geo, use_container_width=True)

    st.markdown("""
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; font-size: 0.76rem; color: #94A3B8; margin-top: 0.3rem;">
        <div><b>Geographic Scope:</b> Strictly LUZON ONLY (NCR, CAR, Regions I–V, MIMAROPA Off-Grid). Visayas and Mindanao 100% excluded.</div>
        <div><b>Map Engine:</b> Plotly High-Resolution Geospatial Vector Engine (Offline Sandboxed)</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 4. Interactive Province Information Panel (Task 4)
    st.markdown(\'<div class="section-header">📋 Sub-National Electricity Dossier & Infrastructure Panel</div>\', unsafe_allow_html=True)

    active_dossier_provs = map_selected_provs if map_selected_provs else candidate_provinces
    dossier_target = st.selectbox(
        "Select Focus Jurisdiction for Comprehensive 12-Point Dossier:",
        options=active_dossier_provs,
        index=0,
        key="dossier_target_selector"
    )

    dossier = get_geospatial_province_summary(dossier_target)

    # Render Dossier Layout
    dos_c1, dos_c2 = st.columns([1.2, 1.8])

    with dos_c1:
        grid_badge_color = "#EF4444" if dossier["is_offgrid"] else "#10B981"
        st.markdown(f"""
        <div style="background: rgba(12, 20, 42, 0.7); border: 1px solid #1E2D5A; border-radius: 8px; padding: 1.1rem; height: 100%;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.75rem;">
                <div>
                    <h3 style="color: #00F0FF; margin: 0; font-size: 1.3rem;">{dossier['province']}</h3>
                    <span style="font-size: 0.8rem; color: #94A3B8;">{dossier['entity_type']} • {dossier['region']}</span>
                </div>
                <span style="background: rgba(56, 189, 248, 0.15); border: 1px solid rgba(56, 189, 248, 0.4); color: #38BDF8; font-size: 0.72rem; font-weight: 700; padding: 2px 8px; border-radius: 4px;">
                    {dossier['data_completeness_pct']:.0f}% Audited
                </span>
            </div>
            
            <div style="font-size: 0.82rem; color: #E2E8F0; line-height: 1.6;">
                • <b>Provincial Capital:</b> {dossier['capital']}<br>
                • <b>Grid Interconnection:</b> <span style="color: {grid_badge_color}; font-weight: 700;">{dossier['grid_connection_class']}</span><br>
                • <b>Transmission Corridor:</b> {dossier['transmission_corridor']}<br>
                • <b>Franchised DUs:</b> {dossier['distribution_utilities']}<br>
                • <b>Commercial Plant Count:</b> {dossier['verified_plants_count']} verified site(s)<br>
                • <b>Dependable Generation:</b> <b style="color: #38BDF8;">{dossier['dependable_capacity_display']}</b><br>
                • <b>Installed Generation:</b> {dossier['installed_capacity_display']}<br>
                • <b>Primary Generation Mix:</b> {dossier['primary_technology']}
            </div>

            <div style="margin-top: 0.85rem; padding-top: 0.75rem; border-top: 1px solid #1E2D5A; font-size: 0.76rem; color: #94A3B8;">
                <b>Data Completeness Score:</b> {dossier['data_completeness_score']}<br>
                <b>Data Provenance:</b> {dossier['data_provenance_notes']}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with dos_c2:
        st.markdown(f"""
        <div style="background: rgba(12, 20, 42, 0.7); border: 1px solid #1E2D5A; border-radius: 8px; padding: 1.1rem; height: 100%;">
            <h4 style="color: #38BDF8; margin: 0 0 0.6rem 0; font-size: 1.05rem;">Operational & Climatological Intelligence</h4>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; margin-bottom: 0.8rem;">
                <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid #1E293B; border-radius: 6px; padding: 0.6rem 0.8rem;">
                    <div style="font-size: 0.72rem; color: #94A3B8; text-transform: uppercase;">Parent Regional Off-Take</div>
                    <div style="font-size: 1.15rem; font-weight: 800; color: #F59E0B;">{dossier['regional_energy_delivery_twh']:.2f} TWh</div>
                    <div style="font-size: 0.7rem; color: #64748B;">{dossier['regional_entity_name']} ({dossier['regional_delivery_share_pct']:.1f}% of Luzon)</div>
                </div>

                <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid #1E293B; border-radius: 6px; padding: 0.6rem 0.8rem;">
                    <div style="font-size: 0.72rem; color: #94A3B8; text-transform: uppercase;">PAGASA Climatology ({dossier['weather_station_key']})</div>
                    <div style="font-size: 1.15rem; font-weight: 800; color: #38BDF8;">{dossier['weather_mean_temp']} °C</div>
                    <div style="font-size: 0.7rem; color: #64748B;">Peak Heat Index: {dossier['weather_heat_index']} °C ({dossier['weather_heat_index_tier']})</div>
                </div>
            </div>

            <div style="font-size: 0.8rem; color: #CBD5E1; line-height: 1.5;">
                • <b>Actual Sub-Provincial Demand:</b> <i>{dossier['actual_provincial_demand_status']}</i><br>
                • <b>Actual Generation Dispatch:</b> <i>{dossier['actual_generation_status']}</i><br>
                • <b>Historical Interruption Records:</b> <i>{dossier['historical_interruption_status']}</i><br>
                • <b>Sub-National Forecast Status:</b> <i>{dossier['forecasting_availability']} (Provincial disaggregation refused)</i><br>
                • <b>Supply Shortage Screening Tier:</b> <b style="color: {\'#EF4444\' if \'SPUG\' in dossier[\'supply_shortage_risk_tier\'] or \'CRITICAL\' in dossier[\'supply_shortage_risk_tier\'] else \'#F59E0B\' if \'YELLOW\' in dossier[\'supply_shortage_risk_tier\'] else \'#10B981\'};">{dossier['supply_shortage_risk_tier']}</b>
            </div>

            <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.25); border-radius: 6px; padding: 0.5rem 0.75rem; margin-top: 0.65rem; font-size: 0.74rem; color: #FCA5A5;">
                ⚠️ <b>Quantitative Scoring Refusal:</b> <code>{dossier['quantitative_risk_scoring_status']}</code>.<br>
                {dossier['interruption_refusal_reason']}
            </div>
        </div>
        """, unsafe_allow_html=True)

    # 5. Verified Plants Table if plants exist in focused jurisdiction
    if dossier["verified_plants_count"] > 0:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f\'<div class="section-header">⚡ Verified Commercial Power Stations in {dossier_target}</div>\', unsafe_allow_html=True)
        plants_df_all = load_verified_power_plant_geospatial()
        clean_target = dossier_target.replace("Metro Manila (NCR)", "Metro Manila")
        prov_plants_tbl = plants_df_all[plants_df_all["Province"].str.lower() == clean_target.lower()].copy()
        
        display_tbl = prov_plants_tbl[[
            "Power_Plant", "Generation_Company", "Municipality", "Technology",
            "Installed_Capacity_MW", "Dependable_Capacity_MW", "Grid_Connection",
            "Verification_Status", "Source_Document"
        ]].copy()
        display_tbl.columns = [
            "Power Plant", "GenCo", "Host Municipality", "Technology",
            "Installed (MW)", "Dependable (MW)", "Connection", "Verification", "Source Document"
        ]
        st.dataframe(display_tbl, use_container_width=True, hide_index=True)
'''

for app_path in APP_PATHS:
    print(f"Adding Page 13 to {app_path}...")
    with open(app_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Add import from geospatial_engine
    import_target = "from province_monitoring import ("
    import_insert = """from geospatial_engine import (
    generate_interactive_luzon_geospatial_map,
    get_geospatial_province_summary,
    load_verified_power_plant_geospatial,
    load_verified_weather_station_geospatial,
    load_provincial_overview_geospatial,
    validate_luzon_coordinates
)
from province_monitoring import ("""
    if import_target in content and "from geospatial_engine import" not in content:
        content = content.replace(import_target, import_insert)
        print("  [OK] Added geospatial_engine import.")

    # 2. Add navigation option to radio list
    radio_target = '''            "🌡️ External Factors & Supply Constraints",
            "🏛️ Provincial Electricity Monitoring"
        ],'''
    radio_replace = '''            "🌡️ External Factors & Supply Constraints",
            "🏛️ Provincial Electricity Monitoring",
            "🗺️ Interactive Geospatial Intelligence Map"
        ],'''
    if radio_target in content:
        content = content.replace(radio_target, radio_replace)
        print("  [OK] Added Page 13 to radio navigation options.")

    # 3. Add alias normalization
    alias_target = '''if page_selection in ["🏛️ Province-Level Electricity Monitoring", "🏛️ Provincial Electricity Monitoring"]:
    page_selection = "🏛️ Provincial Electricity Monitoring"'''
    alias_replace = '''if page_selection in ["🏛️ Province-Level Electricity Monitoring", "🏛️ Provincial Electricity Monitoring"]:
    page_selection = "🏛️ Provincial Electricity Monitoring"
elif page_selection in ["🗺️ Geospatial Intelligence Map", "🗺️ Interactive Luzon Geospatial Intelligence Map"]:
    page_selection = "🗺️ Interactive Geospatial Intelligence Map"'''
    if alias_target in content:
        content = content.replace(alias_target, alias_replace)
        print("  [OK] Added Page 13 alias normalization.")

    # 4. Append Page 13 code block at the end
    if "PAGE 13 - INTERACTIVE LUZON GEOSPATIAL INTELLIGENCE MAP" not in content:
        content = content.rstrip() + "\n" + page13_code + "\n"
        print("  [OK] Appended Page 13 rendering block.")

    with open(app_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Finished updating {app_path}.")
