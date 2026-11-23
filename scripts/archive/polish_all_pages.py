"""
scripts/polish_all_pages.py - Polishes KPI styling and layout consistency across Pages 2, 3, 4, and 10.
"""

import os

APP_PATH = "app.py"
SRC_APP_PATH = "src/app.py"

def polish():
    with open(APP_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # Normalize line endings to \n
    content = content.replace("\r\n", "\n")

    # 1. Polish Page 2 Metrics
    p2_target = """    # Metrics
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Mean Demand", f"{filtered_hourly['Demand_MW'].mean():,.0f} MW")
    with m2:
        st.metric("Base Load (Min)", f"{filtered_hourly['Demand_MW'].min():,.0f} MW")
    with m3:
        st.metric("Peak Load (Max)", f"{filtered_hourly['Demand_MW'].max():,.0f} MW")
    with m4:
        load_factor = (filtered_hourly['Demand_MW'].mean() / filtered_hourly['Demand_MW'].max()) * 100.0
        st.metric("Load Factor", f"{load_factor:.1f}%")"""

    p2_replacement = """    # Standardized KPI Matrix
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(render_kpi_card(
            title="Mean Hourly Demand",
            value=f"{filtered_hourly['Demand_MW'].mean():,.0f}",
            unit="MW",
            subtext="Average Grid Off-Take for Selected Scope",
            status="info",
            badge="Macro Load"
        ), unsafe_allow_html=True)
    with m2:
        st.markdown(render_kpi_card(
            title="Base Load (Min Trough)",
            value=f"{filtered_hourly['Demand_MW'].min():,.0f}",
            unit="MW",
            subtext="Minimum Baseload Demand Trough",
            status="neutral",
            badge="Baseload"
        ), unsafe_allow_html=True)
    with m3:
        st.markdown(render_kpi_card(
            title="Peak Load (Max Surge)",
            value=f"{filtered_hourly['Demand_MW'].max():,.0f}",
            unit="MW",
            subtext="Coincident System Peak Demand Record",
            status="warning",
            badge="System Peak"
        ), unsafe_allow_html=True)
    with m4:
        load_factor = (filtered_hourly['Demand_MW'].mean() / filtered_hourly['Demand_MW'].max()) * 100.0
        st.markdown(render_kpi_card(
            title="System Load Factor",
            value=f"{load_factor:.1f}",
            unit="%",
            subtext="Ratio of Average Load to Peak Demand",
            status="normal" if load_factor >= 70.0 else "warning",
            badge="Efficiency"
        ), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)"""

    if p2_target in content:
        content = content.replace(p2_target, p2_replacement, 1)
        print("Page 2 KPI cards successfully upgraded.")
    else:
        print("Warning: Page 2 target block not found.")

    # 2. Polish Page 3 with snapshot KPI row
    p3_target = """    # Controls
    c_col1, c_col2 = st.columns(2)
    with c_col1:
        grid_conn = st.selectbox("Grid Interconnection:", ["On-Grid", "Off-Grid", "On+Off Grid Total"])
    with c_col2:
        year_options = list(range(2003, 2026))[::-1]
        selected_cap_year = st.selectbox("Select Capacity Snapshot Year:", year_options)

    # 1. Total Installed vs Dependable Time Series"""

    p3_replacement = """    # Controls
    c_col1, c_col2 = st.columns(2)
    with c_col1:
        grid_conn = st.selectbox("Grid Interconnection:", ["On-Grid", "Off-Grid", "On+Off Grid Total"])
    with c_col2:
        year_options = list(range(2003, 2026))[::-1]
        selected_cap_year = st.selectbox("Select Capacity Snapshot Year:", year_options)

    # Top Capacity Metrics for Selected Snapshot Year
    cap_ts = get_cached_capacity_time_series(grid_conn)
    snap_row = cap_ts[cap_ts["Year"] == selected_cap_year]
    if not snap_row.empty:
        inst_mw = float(snap_row["Installed_Capacity_MW"].values[0])
        dep_mw = float(snap_row["Dependable_Capacity_MW"].values[0])
        derate_mw = max(0.0, inst_mw - dep_mw)
        derate_pct = (derate_mw / inst_mw * 100.0) if inst_mw > 0 else 0.0
        acc_factor = (dep_mw / inst_mw * 100.0) if inst_mw > 0 else 0.0

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(render_kpi_card(
                title=f"Dependable Capacity ({selected_cap_year})",
                value=f"{dep_mw:,.0f}",
                unit="MW",
                subtext=f"Accredited Reliable Generation ({grid_conn})",
                status="info",
                badge=f"DOE {selected_cap_year}"
            ), unsafe_allow_html=True)
        with c2:
            st.markdown(render_kpi_card(
                title="Installed Nameplate",
                value=f"{inst_mw:,.0f}",
                unit="MW",
                subtext="Maximum Rated Generator Nameplate",
                status="neutral",
                badge="Nameplate"
            ), unsafe_allow_html=True)
        with c3:
            st.markdown(render_kpi_card(
                title="Aggregate Derating",
                value=f"{derate_mw:,.0f}",
                unit="MW",
                subtext="Thermal, Age & Hydro Output Derating",
                status="warning" if derate_pct > 15.0 else "normal",
                badge=f"-{derate_pct:.1f}% Derated"
            ), unsafe_allow_html=True)
        with c4:
            st.markdown(render_kpi_card(
                title="Accreditation Factor",
                value=f"{acc_factor:.1f}",
                unit="%",
                subtext="Ratio of Dependable to Installed MW",
                status="normal" if acc_factor >= 85.0 else "warning",
                badge="Accredited"
            ), unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

    # 1. Total Installed vs Dependable Time Series"""

    if p3_target in content:
        content = content.replace(p3_target, p3_replacement, 1)
        print("Page 3 KPI cards successfully added.")
    else:
        print("Warning: Page 3 target block not found.")

    # 3. Polish Page 4 Metrics
    p4_target = """    # Top Metrics
    r_col1, r_col2, r_col3 = st.columns(3)
    luzon_total = year_reg[year_reg["Geographic_Entity"] == "LUZON"]["Annual_Energy_Delivery_MWh"].values[0]
    ncr_total = year_reg[year_reg["Geographic_Entity"] == "NCR"]["Annual_Energy_Delivery_MWh"].values[0]
    provincial = year_reg[year_reg["Geographic_Entity"].str.contains("Total Provincial")]["Annual_Energy_Delivery_MWh"].values[0]

    with r_col1:
        st.metric("Total Luzon Delivery", f"{luzon_total/1e6:.2f} TWh")
    with r_col2:
        st.metric("NCR (Metro Manila)", f"{ncr_total/1e6:.2f} TWh", f"{(ncr_total/luzon_total)*100:.1f}% Share")
    with r_col3:
        st.metric("Total Provincial (Non-Meralco)", f"{provincial/1e6:.2f} TWh", f"{(provincial/luzon_total)*100:.1f}% Share")"""

    p4_replacement = """    # Top Metrics
    r_col1, r_col2, r_col3 = st.columns(3)
    luzon_total = float(year_reg[year_reg["Geographic_Entity"] == "LUZON"]["Annual_Energy_Delivery_MWh"].values[0])
    ncr_total = float(year_reg[year_reg["Geographic_Entity"] == "NCR"]["Annual_Energy_Delivery_MWh"].values[0])
    provincial = float(year_reg[year_reg["Geographic_Entity"].str.contains("Total Provincial")]["Annual_Energy_Delivery_MWh"].values[0])
    ncr_share = (ncr_total / luzon_total) * 100.0 if luzon_total > 0 else 0.0
    prov_share = (provincial / luzon_total) * 100.0 if luzon_total > 0 else 0.0

    with r_col1:
        st.markdown(render_kpi_card(
            title=f"Total Luzon Grid Delivery ({sel_reg_year})",
            value=f"{luzon_total/1e6:.2f}",
            unit="TWh",
            subtext="Total Annual Energy Wheeled across Luzon",
            status="info",
            badge="Macro Delivery"
        ), unsafe_allow_html=True)
    with r_col2:
        st.markdown(render_kpi_card(
            title="NCR Metro Manila Off-Take",
            value=f"{ncr_total/1e6:.2f}",
            unit="TWh",
            subtext=f"{ncr_share:.1f}% Share of Total Luzon Delivery",
            status="warning",
            badge="Urban Load Center"
        ), unsafe_allow_html=True)
    with r_col3:
        st.markdown(render_kpi_card(
            title="Provincial Electric Cooperatives",
            value=f"{provincial/1e6:.2f}",
            unit="TWh",
            subtext=f"{prov_share:.1f}% Share of Total Luzon Delivery",
            status="normal",
            badge="Provincial Grid"
        ), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)"""

    if p4_target in content:
        content = content.replace(p4_target, p4_replacement, 1)
        print("Page 4 KPI cards successfully upgraded.")
    else:
        print("Warning: Page 4 target block not found.")

    # 4. Polish Page 10 Metrics
    p10_target = """    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
    with kpi1:
        st.markdown(\"\"\"
        <div class="kpi-card">
            <div class="kpi-title">Science Garden Max Temp</div>
            <div class="kpi-value" style="color: #F87171;">34.6 °C</div>
            <div class="kpi-sub">PAGASA April Normal (NCR Load Center)</div>
        </div>
        \"\"\", unsafe_allow_html=True)
    with kpi2:
        st.markdown(\"\"\"
        <div class="kpi-card">
            <div class="kpi-title">Peak Heat Index</div>
            <div class="kpi-value" style="color: #EF4444;">47.8 °C</div>
            <div class="kpi-sub" style="color: #F87171; font-weight: 700;">DANGER CATEGORY (68% RH)</div>
        </div>
        \"\"\", unsafe_allow_html=True)
    with kpi3:
        st.markdown(\"\"\"
        <div class="kpi-card">
            <div class="kpi-title">Summer Peak Demand Surge</div>
            <div class="kpi-value" style="color: #38BDF8;">+2,846 MW</div>
            <div class="kpi-sub">+25.6% Surge vs January Baseline</div>
        </div>
        \"\"\", unsafe_allow_html=True)
    with kpi4:
        st.markdown(\"\"\"
        <div class="kpi-card">
            <div class="kpi-title">Cooling Sensitivity Slope</div>
            <div class="kpi-value" style="color: #00F0FF;">+432 MW / °C</div>
            <div class="kpi-sub">Empirical Grid Cooling Elasticity</div>
        </div>
        \"\"\", unsafe_allow_html=True)
    with kpi5:
        hhi_score = genco_shares.attrs.get("HHI", 2205.8)
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-title">GenCo Concentration (HHI)</div>
            <div class="kpi-value" style="color: #FBBF24;">{hhi_score:,.0f}</div>
            <div class="kpi-sub">Moderate Market Concentration</div>
        </div>
        \"\"\", unsafe_allow_html=True)"""

    p10_replacement = """    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
    with kpi1:
        st.markdown(render_kpi_card(
            title="Science Garden Max Temp",
            value="34.6",
            unit="°C",
            subtext="PAGASA April Normal (NCR Load Center)",
            status="danger",
            badge="Climatology"
        ), unsafe_allow_html=True)
    with kpi2:
        st.markdown(render_kpi_card(
            title="Peak Heat Index",
            value="47.8",
            unit="°C",
            subtext="DANGER CATEGORY (68% RH)",
            status="danger",
            badge="Heat Danger"
        ), unsafe_allow_html=True)
    with kpi3:
        st.markdown(render_kpi_card(
            title="Summer Peak Surge",
            value="+2,846",
            unit="MW",
            subtext="+25.6% Surge vs January Baseline",
            status="warning",
            badge="Cooling Surge"
        ), unsafe_allow_html=True)
    with kpi4:
        st.markdown(render_kpi_card(
            title="Cooling Elasticity",
            value="+432",
            unit="MW/°C",
            subtext="Empirical Grid Cooling Elasticity",
            status="info",
            badge="Slope"
        ), unsafe_allow_html=True)
    with kpi5:
        hhi_score = genco_shares.attrs.get("HHI", 2205.8)
        st.markdown(render_kpi_card(
            title="GenCo Concentration",
            value=f"{hhi_score:,.0f}",
            unit="pts",
            subtext="Moderate Market Concentration (DOJ)",
            status="normal" if hhi_score < 2500 else "warning",
            badge="HHI Index"
        ), unsafe_allow_html=True)"""

    if p10_target in content:
        content = content.replace(p10_target, p10_replacement, 1)
        print("Page 10 KPI cards successfully upgraded.")
    else:
        print("Warning: Page 10 target block not found.")

    with open(APP_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    with open(SRC_APP_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    print("Polishing synchronized to app.py and src/app.py.")

if __name__ == "__main__":
    polish()
