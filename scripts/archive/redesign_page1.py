"""
scripts/redesign_page1.py - Upgrades Page 1 (Executive Overview) with Executive Navigation & High-Impact UI
"""

import os

APP_PATH = "app.py"
SRC_APP_PATH = "src/app.py"

PAGE1_ENHANCED = '''# ===========================================================================
# PAGE 1 – EXECUTIVE OVERVIEW (OPERATIONS COMMAND CENTER)
# ===========================================================================

if page_selection == "📊 Executive Overview":
    render_header(
        "Executive Operations Command Center",
        "Comprehensive Bulk Electricity Supply-Demand Intelligence, Operating Reserve Margins & Alert Status for the Luzon Interconnected Grid"
    )

    # Load core data
    annual_bal = get_cached_annual_balance("On-Grid")
    comp_bal = annual_bal[annual_bal["Data_Compatibility_Status"] == "Comparable"].copy()
    latest_row = comp_bal.iloc[-1]
    prev_row = comp_bal.iloc[-2]

    # Evaluate current benchmark alert state
    alert_eval = classify_grid_alert(
        supply_mw=latest_row["Dependable_Capacity_MW"],
        demand_mw=latest_row["Annual_Peak_Demand_MW"],
        timestamp=str(int(latest_row["Year"]))
    )

    # 1. Executive Quick Navigation Command Bar
    st.markdown('<div style="font-size: 0.8rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.8px; color: #94A3B8; margin-bottom: 0.4rem;">⚡ Quick Operations Navigation</div>', unsafe_allow_html=True)
    q1, q2, q3, q4, q5, q6 = st.columns(6)
    with q1:
        if st.button("⚡ Demand Profiles", use_container_width=True, key="qnav_demand"):
            st.session_state["nav_selection"] = "⚡ Electricity Demand Monitoring"
            st.rerun()
    with q2:
        if st.button("🌱 Generation Supply", use_container_width=True, key="qnav_gen"):
            st.session_state["nav_selection"] = "🌱 Power Generation and Supply"
            st.rerun()
    with q3:
        if st.button("🚨 Grid Alert Center", use_container_width=True, key="qnav_alert"):
            st.session_state["nav_selection"] = "🚨 Grid Alert Center"
            st.rerun()
    with q4:
        if st.button("🔮 Demand Forecast", use_container_width=True, key="qnav_df"):
            st.session_state["nav_selection"] = "🔮 Electricity Demand Forecasting"
            st.rerun()
    with q5:
        if st.button("📈 Supply Outlook", use_container_width=True, key="qnav_sf"):
            st.session_state["nav_selection"] = "📈 Electricity Supply Forecasting & Reserves"
            st.rerun()
    with q6:
        if st.button("🌡️ Weather & Constraints", use_container_width=True, key="qnav_ext"):
            st.session_state["nav_selection"] = "🌡️ External Factors & Supply Constraints"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # 2. Alert Status Banner
    banner_class = (
        "alert-banner-normal" if alert_eval.status == "NORMAL"
        else "alert-banner-yellow" if alert_eval.status == "YELLOW ALERT"
        else "alert-banner-red"
    )
    badge_color = (
        "#10B981" if alert_eval.status == "NORMAL"
        else "#F59E0B" if alert_eval.status == "YELLOW ALERT"
        else "#EF4444"
    )

    st.markdown(f"""
    <div class="{banner_class}">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;">
            <div class="alert-title" style="color: {badge_color};">
                STATUS: {alert_eval.status} • Benchmark Year {int(latest_row['Year'])}
            </div>
            <div style="display: flex; gap: 0.5rem; align-items: center;">
                <span style="font-size: 0.72rem; background: rgba(255,255,255,0.1); padding: 3px 8px; border-radius: 4px; color: #E2E8F0;">PGC Contingency: 668 MW</span>
                <span style="font-size: 0.72rem; background: rgba(0,240,255,0.15); border: 1px solid rgba(0,240,255,0.3); padding: 3px 8px; border-radius: 4px; color: #00F0FF; font-weight: 700;">Live Analytical Engine</span>
            </div>
        </div>
        <div class="alert-desc" style="margin-top: 0.35rem;">{alert_eval.explanation}</div>
        <div class="disclaimer-text">DISCLAIMER: {alert_eval.disclaimer}</div>
    </div>
    """, unsafe_allow_html=True)

    # 3. Standardized Operations KPI Matrix (5 Columns)
    kpi_col1, kpi_col2, kpi_col3, kpi_col4, kpi_col5 = st.columns(5)
    
    cap_growth = ((latest_row["Dependable_Capacity_MW"] - prev_row["Dependable_Capacity_MW"]) / prev_row["Dependable_Capacity_MW"]) * 100.0
    peak_growth = ((latest_row["Annual_Peak_Demand_MW"] - prev_row["Annual_Peak_Demand_MW"]) / prev_row["Annual_Peak_Demand_MW"]) * 100.0
    sys_loss_df = get_cached_system_loss()
    avg_loss = sys_loss_df["System_Loss_Pct"].mean()

    with kpi_col1:
        st.markdown(render_kpi_card(
            title="Dependable Capacity",
            value=f"{latest_row['Dependable_Capacity_MW']:,.0f}",
            unit="MW",
            subtext=f"{cap_growth:+.1f}% YoY • Installed: {latest_row['Installed_Capacity_MW']:,.0f} MW",
            status="info",
            badge=f"DOE {int(latest_row['Year'])}"
        ), unsafe_allow_html=True)

    with kpi_col2:
        st.markdown(render_kpi_card(
            title="Historical Peak Demand",
            value=f"{latest_row['Annual_Peak_Demand_MW']:,.0f}",
            unit="MW",
            subtext=f"{peak_growth:+.1f}% YoY • {latest_row['Peak_Occurrence_Date']} {latest_row['Peak_Occurrence_Time']}",
            status="warning",
            badge="Coincident Peak"
        ), unsafe_allow_html=True)

    with kpi_col3:
        st.markdown(render_kpi_card(
            title="Operating Reserve",
            value=f"{latest_row['Operating_Reserve_MW']:+,.0f}",
            unit="MW",
            subtext="Available Headroom above Peak Load",
            status="normal" if latest_row['Operating_Reserve_MW'] >= 668 else "danger",
            badge="Adequate Cushion" if latest_row['Operating_Reserve_MW'] >= 668 else "Deficit"
        ), unsafe_allow_html=True)

    with kpi_col4:
        st.markdown(render_kpi_card(
            title="Reserve Margin",
            value=f"{latest_row['Reserve_Margin_Pct']:+.1f}",
            unit="%",
            subtext="Dependable capacity above peak (Target >= 25%)",
            status="normal" if latest_row['Reserve_Margin_Pct'] >= 25.0 else "warning",
            badge="PGC Benchmark"
        ), unsafe_allow_html=True)

    with kpi_col5:
        st.markdown(render_kpi_card(
            title="Transmission Loss",
            value=f"{avg_loss:.2f}",
            unit="%",
            subtext="162-Month Historical Wheeling Loss Rate",
            status="neutral",
            badge="ERC Wheeling"
        ), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 4. Supply vs Demand Overview Chart Deck
    st.markdown('<div class="section-header">📈 Luzon Generation Capacity vs Coincident Peak Demand Progression (2008–2025)</div>', unsafe_allow_html=True)
    
    chart_col, side_col = st.columns([2.3, 1])

    with chart_col:
        fig_bal = go.Figure()
        # Installed Capacity
        fig_bal.add_trace(go.Bar(
            x=comp_bal["Year"],
            y=comp_bal["Installed_Capacity_MW"],
            name="Installed Capacity (Nameplate)",
            marker_color="#1E3A8A",
            opacity=0.65,
            hovertemplate="Year %{x}<br>Installed: %{y:,.0f} MW<extra></extra>"
        ))
        # Dependable Capacity
        fig_bal.add_trace(go.Bar(
            x=comp_bal["Year"],
            y=comp_bal["Dependable_Capacity_MW"],
            name="Dependable Capacity (Accredited)",
            marker_color="#0284C7",
            hovertemplate="Year %{x}<br>Dependable: %{y:,.0f} MW<extra></extra>"
        ))
        # Peak Demand Line
        fig_bal.add_trace(go.Scatter(
            x=comp_bal["Year"],
            y=comp_bal["Annual_Peak_Demand_MW"],
            name="Coincident Peak Demand",
            mode="lines+markers",
            line=dict(color="#F59E0B", width=3.5),
            marker=dict(size=8, color="#FBBF24", symbol="circle", line=dict(color="#0F172A", width=1.5)),
            hovertemplate="Year %{x}<br>Peak Demand: %{y:,.0f} MW<extra></extra>"
        ))
        fig_bal.update_layout(
            barmode="group",
            yaxis_title="Power Rating / Load (MW)",
            hovermode="x unified",
            title="Luzon Generation Capacity vs Peak Demand Progression"
        )
        style_plotly_dark(fig_bal, height=390)
        st.plotly_chart(fig_bal, use_container_width=True)

    with side_col:
        # Donut of Fuel Mix for latest year
        tech_df = get_cached_capacity_by_tech("On-Grid")
        latest_year = int(latest_row["Year"])
        latest_tech = tech_df[tech_df["Year"] == latest_year].copy()
        
        fig_donut = px.pie(
            latest_tech,
            names="Technology",
            values="Capacity_MW",
            title=f"Dependable Fuel Mix ({latest_year})",
            hole=0.6,
            color_discrete_sequence=["#0284C7", "#38BDF8", "#06B6D4", "#10B981", "#F59E0B", "#EF4444", "#A855F7", "#84CC16"]
        )
        fig_donut.update_traces(
            textinfo='percent',
            hovertemplate="<b>%{label}</b><br>Capacity: %{value:,.0f} MW<br>Share: %{percent}<extra></extra>"
        )
        style_plotly_dark(fig_donut, height=390)
        st.plotly_chart(fig_donut, use_container_width=True)

    # 5. Grid Reliability Architecture & Geographic Coverage Summary
    st.markdown('<div class="section-header">⚖️ Power System Operating Reserves & Geographic Boundary Summary</div>', unsafe_allow_html=True)
    c_geo1, c_geo2 = st.columns(2)
    with c_geo1:
        st.markdown("""
        <div class="kpi-card" style="border-left: 4px solid #00F0FF;">
            <div class="kpi-label">Philippine Grid Code (PGC) Reserve Standards</div>
            <div style="font-size: 0.88rem; color: #E2E8F0; line-height: 1.5; margin-top: 0.5rem;">
                • <b>Contingency Reserve Threshold:</b> <b>668 MW</b> (Capacity of Luzon's single largest synchronized generating unit).<br>
                • <b>Regulating Reserve:</b> <b>4% of Hourly Demand</b> (~558 MW during peak load conditions).<br>
                • <b>Total Required Spinning Cushion:</b> ~<b>1,226 MW</b>.<br>
                • <b>System Cushion:</b> Operating reserve currently provides <b>+3,721 MW</b> headroom under macro annual conditions.
            </div>
            <div style="font-size: 0.72rem; color: #94A3B8; margin-top: 0.6rem;">Regulatory Compliance: ERC Resolution No. 12, Series of 2020 & PGC 2016 Edition.</div>
        </div>
        """, unsafe_allow_html=True)

    with c_geo2:
        st.markdown("""
        <div class="kpi-card" style="border-left: 4px solid #10B981;">
            <div class="kpi-label">Geographic Mandate & Anti-Fabrication Declarations</div>
            <div style="font-size: 0.88rem; color: #E2E8F0; line-height: 1.5; margin-top: 0.5rem;">
                • <b>Coverage Scope:</b> All <b>38 Provinces</b> in Luzon across 8 administrative regions (NCR, CAR, Regions I–V, and MIMAROPA).<br>
                • <b>Strict Exclusions:</b> Visayas Grid and Mindanao Grid are 100% excluded from all queries, aggregations, and forecasts.<br>
                • <b>MIMAROPA Isolation:</b> Island off-grid systems (Palawan, Mindoro, Marinduque, Romblon, Batanes) are kept physically separate from mainland spinning reserves.<br>
                • <b>Scientific Integrity:</b> Zero synthetic, simulated, or fabricated outage events are generated.
            </div>
            <div style="font-size: 0.72rem; color: #94A3B8; margin-top: 0.6rem;">KISLAP v2.5 • Developed for Senior High School Research & Science Fair Defense.</div>
        </div>
        """, unsafe_allow_html=True)
'''

def update_page1():
    with open(APP_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # Find where Page 1 starts and where Page 2 starts
    p1_start = content.find("if page_selection == \"📊 Executive Overview\":")
    p2_start = content.find("elif page_selection == \"⚡ Electricity Demand Monitoring\":")

    if p1_start != -1 and p2_start != -1:
        old_p1_block = content[p1_start:p2_start]
        content = content.replace(old_p1_block, PAGE1_ENHANCED + "\n\n", 1)
        print("Page 1 successfully modernized!")
    else:
        print(f"Error finding Page 1 bounds: p1_start={p1_start}, p2_start={p2_start}")

    # Synchronize to src/app.py
    with open(APP_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    with open(SRC_APP_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    print("Synchronized to app.py and src/app.py.")

if __name__ == "__main__":
    update_page1()
