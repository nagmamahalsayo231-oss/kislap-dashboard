"""
scripts/patch_add_page14.py - Cleanly integrates Page 14 into app.py and src/app.py
"""

import os
import re

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET_FILES = [
    os.path.join(ROOT_DIR, "app.py"),
    os.path.join(ROOT_DIR, "src", "app.py")
]

PAGE14_IMPORT = """from current_brownout_engine import (
    load_current_brownout_reports,
    calculate_current_brownout_kpis,
    generate_current_brownout_map,
    get_interruption_cause_distribution,
    get_provincial_outage_summary,
    add_or_update_brownout_report,
    STATUS_CATEGORIES,
    STATUS_STYLING,
    INTERRUPTION_TYPES,
    INTERRUPTION_CAUSES,
    AUTHORITATIVE_DATA_SOURCES,
    LUZON_MUNICIPALITY_COORDINATES
)
"""

PAGE14_RADIO_OPTION = '            "🗺️ Interactive Geospatial Intelligence Map",\n            "⚡ Current Brownout Monitoring"'

PAGE14_RENDER_BLOCK = '''

# ===========================================================================
# PAGE 14 – CURRENT BROWNOUT MONITORING
# ===========================================================================

elif page_selection == "⚡ Current Brownout Monitoring":
    render_header(
        "Current Brownout Monitoring",
        "Geographic Outage Tracking, Verified Interruption Telemetry & Feeder-Level Incident Analytics across Luzon"
    )

    # 1. Operational Context & Anti-Data Fabrication Disclosure Box
    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(16, 27, 55, 0.85) 0%, rgba(12, 21, 43, 0.95) 100%);
                border: 1px solid rgba(56, 189, 248, 0.25); border-left: 5px solid #00F0FF;
                border-radius: 10px; padding: 1.1rem 1.4rem; margin-bottom: 1.5rem; box-shadow: 0 4px 15px rgba(0,0,0,0.35);">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.6rem;">
            <div>
                <span style="font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px; color: #38BDF8; font-weight: 700;">
                    🛡️ Official Monitoring & Transparency Mandate
                </span>
                <h4 style="color: #F8FAFC; margin: 0.25rem 0 0.5rem 0; font-size: 1.05rem;">
                    Verified Ground-Truth Interruption Tracking Across Luzon
                </h4>
            </div>
            <span style="background: rgba(0, 240, 255, 0.15); border: 1px solid rgba(0, 240, 255, 0.35); color: #00F0FF; font-size: 0.72rem; font-weight: 700; padding: 4px 10px; border-radius: 9999px;">
                Strict Zero-Data-Fabrication Protocol
            </span>
        </div>
        <div style="font-size: 0.82rem; color: #CBD5E1; line-height: 1.55;">
            • <b>Distinction of Bulk Reserves vs. Customer Outages:</b> Bulk generation/transmission alert status (Yellow/Red Alert) indicates reserve adequacy stress, but does NOT equate to retail blackouts unless Manual Load Dropping is ordered. Over 90% of customer outages stem from localized distribution feeders.<br>
            • <b>Automated Data Access Disclosure:</b> No automated open REST API exists across all 39 Luzon entities. Outage telemetry relies on verified utility notices (Meralco, Electric Cooperatives), NEA situation reports, and audited manual intake.<br>
            • <b>Zero Synthetic Outages:</b> KISLAP never fabricates outage pins or customer numbers. Unquantified customer counts remain explicitly labeled as <code>Data Not Available (Under Assessment)</code>.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Ingest Current Reports
    brownout_df = load_current_brownout_reports()
    kpis = calculate_current_brownout_kpis(brownout_df)

    # -----------------------------------------------------------------------
    # Section A: Current Outage Situation Overview (KPI Cards)
    # -----------------------------------------------------------------------
    st.markdown('<div class="section-header">📊 Section A: Current Outage Situation Overview</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">Real-time summary of verified active interruptions, affected geographic jurisdictions, and customer impact.</div>', unsafe_allow_html=True)

    kpi_col1, kpi_col2, kpi_col3, kpi_col4, kpi_col5, kpi_col6 = st.columns(6)

    with kpi_col1:
        st.markdown(f"""
        <div class="kpi-card" style="border-left: 4px solid #EF4444;">
            <div class="kpi-label">🔴 Verified Active</div>
            <div class="kpi-value" style="color: #EF4444;">{kpis['active_reports']}</div>
            <div class="kpi-subtext">Confirmed active outages</div>
        </div>
        """, unsafe_allow_html=True)

    with kpi_col2:
        st.markdown(f"""
        <div class="kpi-card" style="border-left: 4px solid #F59E0B;">
            <div class="kpi-label">📍 Affected Provinces</div>
            <div class="kpi-value" style="color: #F59E0B;">{kpis['affected_provinces']}</div>
            <div class="kpi-subtext">Provinces with active/investigating</div>
        </div>
        """, unsafe_allow_html=True)

    with kpi_col3:
        st.markdown(f"""
        <div class="kpi-card" style="border-left: 4px solid #38BDF8;">
            <div class="kpi-label">🏙️ Affected Cities / Mun.</div>
            <div class="kpi-value" style="color: #38BDF8;">{kpis['affected_municipalities']}</div>
            <div class="kpi-subtext">Municipalities impacted</div>
        </div>
        """, unsafe_allow_html=True)

    with kpi_col4:
        cust_color = "#F8FAFC" if kpis['affected_customers_total'] is not None else "#94A3B8"
        st.markdown(f"""
        <div class="kpi-card" style="border-left: 4px solid #00F0FF;">
            <div class="kpi-label">👥 Affected Customers</div>
            <div class="kpi-value" style="font-size: 1.45rem; color: {cust_color};">{kpis['affected_customers_display']}</div>
            <div class="kpi-subtext" style="font-size: 0.68rem;">{kpis['customers_coverage_text']}</div>
        </div>
        """, unsafe_allow_html=True)

    with kpi_col5:
        st.markdown(f"""
        <div class="kpi-card" style="border-left: 4px solid #10B981;">
            <div class="kpi-label">🟢 Resolved Incidents</div>
            <div class="kpi-value" style="color: #10B981;">{kpis['resolved_reports']}</div>
            <div class="kpi-subtext">Restored within active cycle</div>
        </div>
        """, unsafe_allow_html=True)

    with kpi_col6:
        st.markdown(f"""
        <div class="kpi-card" style="border-left: 4px solid #A855F7;">
            <div class="kpi-label">🕒 Latest Notice (PST)</div>
            <div class="kpi-value" style="font-size: 1.0rem; color: #CBD5E1; line-height: 1.25;">{kpis['latest_verified_timestamp']}</div>
            <div class="kpi-subtext">Most recent official update</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Section B: Current Brownout Geographic Map
    # -----------------------------------------------------------------------
    st.markdown('<div class="section-header">🗺️ Section B: Current Brownout Geographic Map</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">Interactive geographic tracking across Luzon. Filter by verification status or zoom into a specific province.</div>', unsafe_allow_html=True)

    map_ctrl1, map_ctrl2, map_ctrl3 = st.columns([2.5, 1.8, 1.7])

    with map_ctrl1:
        selected_statuses = st.multiselect(
            "Display Categories",
            options=STATUS_CATEGORIES,
            default=STATUS_CATEGORIES,
            help="Select one or more visual status tiers to render on the map."
        )

    with map_ctrl2:
        province_options = ["All Provinces"] + get_all_entities()
        map_prov_filter = st.selectbox(
            "Focus Province",
            options=province_options,
            index=0,
            help="Filter map markers to a specific province."
        )

    with map_ctrl3:
        show_capitols = st.checkbox(
            "Show Unaffected Jurisdictions (⚪)",
            value=True,
            help="Show markers for provinces with zero current verified reports."
        )

    # Disclaimer on No Report
    st.caption("ℹ️ **Category 5 ('NO CURRENT VERIFIED REPORT'):** Indicates jurisdictions with no active outage advisory filed in the current cycle. *This must not be interpreted as proof that zero power interruptions exist across unmonitored feeders.*")

    # Render Map
    map_fig = generate_current_brownout_map(
        df=brownout_df,
        selected_status=selected_statuses,
        selected_province=map_prov_filter,
        show_province_capitols=show_capitols
    )
    st.plotly_chart(map_fig, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Section C: Active Interruption Table & Incident Inspector
    # -----------------------------------------------------------------------
    st.markdown('<div class="section-header">📋 Section C: Active Interruption Table & Incident Inspector</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">Search, filter, and inspect verified incident reports with primary source documentation.</div>', unsafe_allow_html=True)

    # Filters row
    f_col1, f_col2, f_col3, f_col4, f_col5 = st.columns(5)

    with f_col1:
        tbl_search = st.text_input("🔍 Search Reports", placeholder="ID, City, Utility, Cause...")

    with f_col2:
        all_regs = ["All Regions"] + sorted(list(set(brownout_df["region"].dropna()))) if not brownout_df.empty else ["All Regions"]
        tbl_reg = st.selectbox("Region", all_regs)

    with f_col3:
        all_provs = ["All Provinces"] + sorted(list(set(brownout_df["province"].dropna()))) if not brownout_df.empty else ["All Provinces"]
        tbl_prov = st.selectbox("Province", all_provs)

    with f_col4:
        all_dus = ["All Utilities"] + sorted(list(set(brownout_df["distribution_utility"].dropna()))) if not brownout_df.empty else ["All Utilities"]
        tbl_du = st.selectbox("Distribution Utility", all_dus)

    with f_col5:
        all_types = ["All Types"] + sorted(list(set(brownout_df["interruption_type"].dropna()))) if not brownout_df.empty else ["All Types"]
        tbl_type = st.selectbox("Interruption Type", all_types)

    # Filter DataFrame
    tbl_df = brownout_df.copy() if not brownout_df.empty else pd.DataFrame(columns=BROWNOUT_COLUMNS)

    if tbl_reg != "All Regions":
        tbl_df = tbl_df[tbl_df["region"] == tbl_reg]
    if tbl_prov != "All Provinces":
        tbl_df = tbl_df[tbl_df["province"] == tbl_prov]
    if tbl_du != "All Utilities":
        tbl_df = tbl_df[tbl_df["distribution_utility"] == tbl_du]
    if tbl_type != "All Types":
        tbl_df = tbl_df[tbl_df["interruption_type"] == tbl_type]
    if tbl_search:
        s_lower = tbl_search.lower()
        mask = (
            tbl_df["report_id"].str.lower().str.contains(s_lower, na=False) |
            tbl_df["municipality"].str.lower().str.contains(s_lower, na=False) |
            tbl_df["distribution_utility"].str.lower().str.contains(s_lower, na=False) |
            tbl_df["interruption_cause"].str.lower().str.contains(s_lower, na=False) |
            tbl_df["affected_area"].str.lower().str.contains(s_lower, na=False)
        )
        tbl_df = tbl_df[mask]

    # Present formatted table
    if not tbl_df.empty:
        display_cols = [
            "report_id", "report_timestamp", "region", "province", "municipality",
            "distribution_utility", "interruption_type", "interruption_cause",
            "affected_customers", "interruption_status", "restoration_estimate", "source_name"
        ]
        disp_df = tbl_df[display_cols].copy()
        disp_df["affected_customers"] = disp_df["affected_customers"].apply(
            lambda x: f"{int(x):,}" if pd.notna(x) else "Data Not Available"
        )
        disp_df.columns = [
            "Report ID", "Reported (PST)", "Region", "Province", "City / Mun.",
            "Distribution Utility", "Type", "Cause Category",
            "Customers (Meters)", "Status", "ETR", "Reporting Source"
        ]
        st.dataframe(disp_df, use_container_width=True, hide_index=True)

        # Export CSV
        csv_data = tbl_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Filtered Interruption Records (CSV)",
            data=csv_data,
            file_name=f"kislap_brownout_reports_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )
    else:
        st.info("No outage reports match the selected filters.")

    # Detail Inspector Expander
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("🔎 Incident Detail Inspector & Audit Trail", expanded=False):
        if not brownout_df.empty:
            rep_options = list(brownout_df["report_id"])
            selected_rep_id = st.selectbox("Select Incident to Inspect", options=rep_options)
            sel_row = brownout_df[brownout_df["report_id"] == selected_rep_id].iloc[0]

            d_col1, d_col2 = st.columns([1.5, 1])

            with d_col1:
                st.markdown(f"""
                ### Incident {sel_row['report_id']}
                - **Status:** `{sel_row['interruption_status']}` ({sel_row['verification_status']})
                - **Distribution Utility:** **{sel_row['distribution_utility']}** ({sel_row['region']})
                - **Location:** {sel_row['municipality']}, {sel_row['province']} (Barangay: {sel_row.get('barangay', 'Municipal Scope') or 'Municipal Scope'})
                - **Coordinates:** `{sel_row['latitude']}°N, {sel_row['longitude']}°E`
                - **Affected Feeders / Circuits:** {sel_row.get('affected_area', 'Unspecified')}
                - **Affected Customers:** {f"{int(sel_row['affected_customers']):,} meters" if pd.notna(sel_row['affected_customers']) else 'Data Not Available (Under Assessment)'}
                - **Start Datetime:** `{sel_row['start_datetime']}`
                - **Estimated Restoration Time:** `{sel_row.get('restoration_estimate', 'Under Assessment')}`
                """)

            with d_col2:
                st.markdown(f"""
                ### Source Provenance & Audit
                - **Reporting Source:** {sel_row['source_name']}
                - **Source Identifier:** `{sel_row['source_id']}`
                - **Official URL / Advisory:** [{sel_row.get('source_url', 'Portal Link')}]({sel_row.get('source_url', '#')})
                - **Logged Timestamp:** `{sel_row['report_timestamp']}`
                - **Last Verified:** `{sel_row['last_updated']}`
                - **Engineering Notes:**
                > {sel_row.get('verification_notes', 'No additional technical notes.')}
                """)

    st.markdown("<br>", unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Section D: Interruption Cause Classification Analytics
    # -----------------------------------------------------------------------
    st.markdown('<div class="section-header">⚙️ Section D: Interruption Cause Classification Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">Categorical breakdown of reported power interruptions using documented utility cause taxonomies.</div>', unsafe_allow_html=True)

    cause_df = get_interruption_cause_distribution(brownout_df)
    prov_summary_df = get_provincial_outage_summary(brownout_df)

    c_chart_col, c_tbl_col = st.columns([1.5, 1.2])

    with c_chart_col:
        st.markdown("#### Incidents by Cause Classification")
        if not cause_df.empty:
            cause_fig = px.bar(
                cause_df,
                x="Total_Incidents",
                y="Interruption_Cause",
                orientation="h",
                color="Active",
                color_continuous_scale=["#38BDF8", "#EF4444"],
                labels={"Total_Incidents": "Total Logged Incidents", "Interruption_Cause": "Cause Taxonomy"},
                text="Total_Incidents"
            )
            cause_fig.update_layout(
                paper_bgcolor="#080E21",
                plot_bgcolor="#0C142A",
                font=dict(family="Inter, sans-serif", color="#CBD5E1", size=10),
                margin=dict(l=0, r=10, t=20, b=20),
                height=340,
                xaxis=dict(gridcolor="#1E293B"),
                yaxis=dict(gridcolor="#1E293B", categoryorder="total ascending")
            )
            cause_fig.update_traces(textposition="outside")
            st.plotly_chart(cause_fig, use_container_width=True)
        else:
            st.info("No cause distribution records available.")

    with c_tbl_col:
        st.markdown("#### Provincial Outage Summary")
        prov_disp = prov_summary_df[prov_summary_df["Interruption_Status"] != "NO CURRENT VERIFIED REPORT"][
            ["Province", "Region", "Interruption_Status", "Active_Outages", "Affected_Customers"]
        ]
        if not prov_disp.empty:
            st.dataframe(prov_disp, use_container_width=True, hide_index=True)
        else:
            st.markdown("""
            <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.25); border-radius: 8px; padding: 1rem; color: #A7F3D0; font-size: 0.85rem;">
                🟢 <b>All 39 Luzon entities are currently free of active reported interruptions in the verified repository.</b>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # -----------------------------------------------------------------------
    # Section E: Authoritative Data Sources & Manual Intake Portal
    # -----------------------------------------------------------------------
    st.markdown('<div class="section-header">🛡️ Section E: Data Source Integrity & Manual Incident Intake</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">Documented source provenance and controlled intake portal for authorized grid dispatchers and community submissions.</div>', unsafe_allow_html=True)

    intake_tab1, intake_tab2 = st.tabs(["📚 Authoritative Data Source Registry", "📝 Submit / Update Outage Incident"])

    with intake_tab1:
        st.markdown("##### Evaluated Primary Institutions for Luzon Outage Telemetry")
        src_rows = []
        for k, s in AUTHORITATIVE_DATA_SOURCES.items():
            src_rows.append({
                "Entity": k,
                "Organization": s["organization"],
                "Information Type": s["info_type"],
                "Geographic Scope": s["geographic_coverage"],
                "Update Cadence": s["update_frequency"],
                "Access Method": s["access_type"],
                "Limitations": s["limitations"]
            })
        src_df = pd.DataFrame(src_rows)
        st.dataframe(src_df, use_container_width=True, hide_index=True)

    with intake_tab2:
        st.markdown("##### Controlled Report Intake Portal")
        st.caption("Submit verified utility notices or crowd-sourced reports. Manually submitted reports are tagged `UNVERIFIED REPORT` until cross-referenced against authoritative utility dispatch.")

        with st.form("manual_outage_intake_form"):
            in_col1, in_col2 = st.columns(2)

            with in_col1:
                form_id = st.text_input("Report ID", value=f"LBO-2026-{len(brownout_df)+1:03d}")
                form_prov = st.selectbox("Province", options=get_all_entities())
                form_mun = st.text_input("City / Municipality", placeholder="e.g. Malolos City, Lipa City")
                form_brgy = st.text_input("Barangay / Sitio (Optional)", placeholder="e.g. San Gabriel")
                form_du = st.text_input("Distribution Utility / Electric Coop", placeholder="e.g. Meralco, BATELEC II")
                form_type = st.selectbox("Interruption Type", options=INTERRUPTION_TYPES)
                form_cause = st.selectbox("Interruption Cause", options=INTERRUPTION_CAUSES)

            with in_col2:
                form_lat = st.number_input("Latitude (°N)", min_value=7.5, max_value=21.5, value=14.5995, format="%.4f")
                form_lon = st.number_input("Longitude (°E)", min_value=116.5, max_value=124.8, value=120.9842, format="%.4f")
                form_cust = st.text_input("Affected Customers (Leave blank if unstated)", placeholder="e.g. 1500")
                form_area = st.text_input("Affected Area / Circuits", placeholder="e.g. Feeder 3, Maharlika Highway")
                form_etr = st.text_input("Estimated Restoration Time (ETR)", placeholder="e.g. 2026-11-10T16:00:00 or Under Assessment")
                form_status = st.selectbox("Report Status", options=STATUS_CATEGORIES, index=3)  # Default UNVERIFIED REPORT
                form_notes = st.text_area("Verification Notes / Source Reference", placeholder="Document source URL, notice bulletin, or line crew updates...")

            form_submit = st.form_submit_button("🚀 Submit Outage Report for Ingestion")

            if form_submit:
                # Build dict
                new_rec = {
                    "report_id": form_id,
                    "source_id": "SRC-PORTAL-01",
                    "source_name": "KISLAP Intake Desk",
                    "source_url": "https://kislap.gov.ph/portal",
                    "report_timestamp": datetime.datetime.now().isoformat(),
                    "start_datetime": datetime.datetime.now().isoformat(),
                    "region": get_province_metadata(form_prov).get("region", "Luzon"),
                    "province": form_prov,
                    "municipality": form_mun if form_mun else form_prov,
                    "barangay": form_brgy,
                    "latitude": form_lat,
                    "longitude": form_lon,
                    "distribution_utility": form_du if form_du else "Utility Unspecified",
                    "interruption_type": form_type,
                    "interruption_cause": form_cause,
                    "affected_customers": form_cust,
                    "affected_area": form_area,
                    "restoration_estimate": form_etr,
                    "interruption_status": form_status,
                    "verification_status": "Officially Verified" if "VERIFIED" in form_status else "Unverified Community Submission",
                    "verification_notes": form_notes
                }

                ok, msg, updated_df = add_or_update_brownout_report(new_rec)
                if ok:
                    st.success(f"✅ {msg}")
                    st.info("Report logged successfully. The map and situation overview will reflect this report upon re-render.")
                else:
                    st.error(f"❌ {msg}")
'''


def apply_patch():
    for fpath in TARGET_FILES:
        print(f"Patching {fpath}...")
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()

        # 1. Add import
        if "from current_brownout_engine import" not in content:
            # Insert after geospatial_engine import
            p = content.find("from geospatial_engine import")
            if p != -1:
                # Find end of geospatial import statement
                end_p = content.find(")", p)
                if end_p != -1:
                    insert_pos = end_p + 2
                    content = content[:insert_pos] + PAGE14_IMPORT + content[insert_pos:]
                    print("  [OK] Added current_brownout_engine import.")
                else:
                    content = PAGE14_IMPORT + content
                    print("  [OK] Prepended current_brownout_engine import.")
            else:
                content = PAGE14_IMPORT + content
                print("  [OK] Prepended current_brownout_engine import.")

        # 2. Add radio navigation option
        target_radio = '"🗺️ Interactive Geospatial Intelligence Map"'
        if target_radio in content and '"⚡ Current Brownout Monitoring"' not in content:
            content = content.replace(target_radio, PAGE14_RADIO_OPTION, 1)
            print("  [OK] Added Page 14 to navigation radio.")

        # 3. Add Page 14 rendering block
        if 'elif page_selection == "⚡ Current Brownout Monitoring":' not in content:
            content = content + PAGE14_RENDER_BLOCK
            print("  [OK] Appended Page 14 rendering block.")

        with open(fpath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Finished patching {fpath}.\n")


if __name__ == "__main__":
    apply_patch()
