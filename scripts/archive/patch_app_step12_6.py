"""
scripts/patch_app_step12_6.py
Synchronizes app.py and src/app.py with Step 12.6 UI integrity enhancements:
1. KPI cards 1 & 2 in Page 12 show "No Verified Plant Records" instead of "0 MW" when plant_count == 0.
2. Exploratory Risk Section displays "INSUFFICIENT DATA FOR STRUCTURAL RISK SCORING" and explicit framework disclaimer.
3. Tab 2 multi-province comparison table formats 0 MW capacity as "No Verified Plant Records".
"""

import os

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_PATHS = [
    os.path.join(PROJECT_DIR, "app.py"),
    os.path.join(PROJECT_DIR, "src", "app.py")
]

for app_path in APP_PATHS:
    print(f"Patching {app_path}...")
    with open(app_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Update KPI cards 1 and 2
    old_kpi_block = '''        with kpi_c1:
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
            ), unsafe_allow_html=True)'''

    new_kpi_block = '''        with kpi_c1:
            st.markdown(render_kpi_card(
                title="Dependable Generation",
                value=f"{p_cap['dependable_capacity_mw']:,.0f}" if p_cap["plant_count"] > 0 else "No Verified Plant Records",
                unit="MW" if p_cap["plant_count"] > 0 else "",
                subtext=f"{p_cap['plant_count']} Commercial Plant(s)" if p_cap["plant_count"] > 0 else "No commercial plants registered in repo",
                status="info" if p_cap["plant_count"] > 0 else "neutral",
                badge="DOE Accredited" if p_cap["plant_count"] > 0 else "Grid-Wheeled"
            ), unsafe_allow_html=True)

        with kpi_c2:
            st.markdown(render_kpi_card(
                title="Installed Capacity",
                value=f"{p_cap['installed_capacity_mw']:,.0f}" if p_cap["plant_count"] > 0 else "No Verified Plant Records",
                unit="MW" if p_cap["plant_count"] > 0 else "",
                subtext=f"Derated: {p_cap['derated_capacity_mw']:,.0f} MW" if p_cap["plant_count"] > 0 else "Dependent on bulk grid",
                status="normal" if p_cap["plant_count"] > 0 else "neutral",
                badge=f"{p_cap['accreditation_factor_pct']:.0f}% Factor" if p_cap["plant_count"] > 0 else "Data Gap"
            ), unsafe_allow_html=True)'''

    if old_kpi_block in content:
        content = content.replace(old_kpi_block, new_kpi_block)
        print("  [OK] Updated KPI cards 1 and 2.")
    else:
        print("  [WARN] old_kpi_block not found.")

    # 2. Update Exploratory Risk Section
    old_risk_block = '''        # -------------------------------------------------------------------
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
        """, unsafe_allow_html=True)'''

    new_risk_block = '''        # -------------------------------------------------------------------
        # SECTION 5: HEURISTIC SUPPLY SHORTAGE RISK EVALUATION
        # -------------------------------------------------------------------
        st.markdown(f'<div class="section-header">🛡️ Exploratory Supply Shortage Risk Evaluation ({focus_province})</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background: rgba(12, 20, 42, 0.75); border: 1px solid #1E2D5A; border-radius: 8px; padding: 1rem 1.35rem; margin-bottom: 1.2rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.5rem;">
                <div>
                    <span style="font-size: 0.75rem; text-transform: uppercase; color: #94A3B8; font-weight: 700;">Exploratory Screening Classification:</span>
                    <span style="font-size: 1.15rem; font-weight: 800; color: {'#EF4444' if 'HIGH' in p_risk['shortage_risk_tier'] else '#F59E0B' if 'ELEVATED' in p_risk['shortage_risk_tier'] else '#10B981'}; margin-left: 0.5rem;">
                        {p_risk['shortage_risk_tier']}
                    </span>
                </div>
                <span style="font-size: 0.72rem; background: rgba(56, 189, 248, 0.1); border: 1px solid rgba(56, 189, 248, 0.3); color: #38BDF8; padding: 2px 8px; border-radius: 4px;">
                    {p_risk['score_label']}
                </span>
            </div>
            <div style="background: rgba(239, 68, 68, 0.12); border: 1px solid rgba(239, 68, 68, 0.35); border-radius: 6px; padding: 0.65rem 0.95rem; margin: 0.6rem 0; font-size: 0.8rem; color: #FCA5A5; line-height: 1.5;">
                ⚠️ <b>Quantitative Mathematical Risk Score:</b> <code>INSUFFICIENT DATA FOR STRUCTURAL RISK SCORING</code><br>
                <b>Scientific Audit Notice:</b> Multi-variable quantitative structural scoring is strictly refused under KISLAP scientific integrity standards because localized transmission N-1 power flows, bus voltage telemetry, and hourly sub-provincial demand are unrecorded in public datasets. The tier above reflects an exploratory screening heuristic.
            </div>
            <div style="font-size: 0.86rem; color: #E2E8F0; line-height: 1.5;">
                • <b>Grid Interconnection:</b> {p_meta.get('interconnection_class', p_meta['grid_type'])}<br>
                • <b>Transmission Corridor:</b> {p_meta['transmission_corridor']}<br>
                • <b>Interconnected Wheeling Note:</b> {p_risk['supply_demand_gap_note']}<br>
                • <b>Climate Factor:</b> Nearest PAGASA station ({p_wx['station_name']}) indicates peak heat index of {p_wx['warmest_month_heat_index_c']}°C ({p_wx['heat_index_tier']}).
            </div>
            <div class="disclaimer-text" style="margin-top: 0.6rem;">{p_risk['disclaimer']}</div>
        </div>
        """, unsafe_allow_html=True)'''

    if old_risk_block in content:
        content = content.replace(old_risk_block, new_risk_block)
        print("  [OK] Updated Exploratory Risk Section.")
    else:
        print("  [WARN] old_risk_block not found.")

    # 3. Update dataframe display in Tab 2
    old_table_render = '''        st.dataframe(
            comp_table_df[available_comp_cols].style.map(
                lambda val: "color: #10B981; font-weight: bold;" if "Normal" in str(val)
                else "color: #F59E0B; font-weight: bold;" if "Elevated" in str(val)
                else "color: #EF4444; font-weight: bold;" if "High" in str(val)
                else "color: #94A3B8; font-style: italic;" if "Data Not Available" in str(val) or "INSUFFICIENT" in str(val) else "",
                subset=[c for c in ["Supply Shortage Risk", "Peak Demand", "Actual Generation", "Verified Interruptions"] if c in available_comp_cols]
            ),
            use_container_width=True,
            hide_index=True
        )'''

    new_table_render = '''        display_comp_df = comp_table_df[available_comp_cols].copy()
        for cap_col in ["Installed Capacity (MW)", "Dependable Capacity (MW)"]:
            if cap_col in display_comp_df.columns:
                display_comp_df[cap_col] = display_comp_df[cap_col].apply(
                    lambda x: "No Verified Plant Records" if x == 0.0 or str(x) == "0.0" else f"{float(x):,.1f}"
                )

        st.dataframe(
            display_comp_df.style.map(
                lambda val: "color: #10B981; font-weight: bold;" if "Normal" in str(val)
                else "color: #F59E0B; font-weight: bold;" if "Elevated" in str(val)
                else "color: #EF4444; font-weight: bold;" if "High" in str(val)
                else "color: #94A3B8; font-style: italic;" if "Data Not Available" in str(val) or "INSUFFICIENT" in str(val) or "No Verified" in str(val) else "",
                subset=[c for c in ["Supply Shortage Risk", "Peak Demand", "Actual Generation", "Verified Interruptions", "Installed Capacity (MW)", "Dependable Capacity (MW)"] if c in display_comp_df.columns]
            ),
            use_container_width=True,
            hide_index=True
        )'''

    if old_table_render in content:
        content = content.replace(old_table_render, new_table_render)
        print("  [OK] Updated Tab 2 comparison table rendering.")
    else:
        print("  [WARN] old_table_render not found.")

    with open(app_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Finished patching {app_path}.")
