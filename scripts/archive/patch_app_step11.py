"""
scripts/patch_app_step11.py
Applies advanced forecasting upgrades to app.py and mirrors to src/app.py
"""

import os
import shutil

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_PATH = os.path.join(ROOT_DIR, "app.py")
SRC_APP_PATH = os.path.join(ROOT_DIR, "src", "app.py")

with open(APP_PATH, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Update imports
old_imports = """from demand_forecasting import (
    HORIZON_MAP,
    evaluate_candidate_models,
    generate_demand_forecast,
    prepare_hourly_timeseries,
)
from supply_forecasting import (
    SupplyScenarioConfig,
    assess_forecasting_horizon_support,
    calculate_reserve_adequacy_metrics,
    calculate_scenario_available_supply,
    classify_future_reserve_alert,
    evaluate_future_reserve_adequacy,
    generate_multi_scenario_outlook,
    get_default_scenario_configs,
    load_dependable_capacity_benchmarks,
    load_weekly_supply_outlook,
    run_horizon_supply_demand_assessment,
    DOE_ON_GRID_DEPENDABLE_BENCHMARKS,
    DOE_OFF_GRID_DEPENDABLE_BENCHMARKS,
)"""

new_imports = """from demand_forecasting import (
    HORIZON_MAP,
    aggregate_forecast_by_daily,
    aggregate_forecast_by_monthly,
    evaluate_candidate_models,
    generate_demand_forecast,
    prepare_hourly_timeseries,
)
from supply_forecasting import (
    CAPACITY_DEFINITIONS,
    SupplyScenarioConfig,
    assess_forecasting_horizon_support,
    calculate_reserve_adequacy_metrics,
    calculate_scenario_available_supply,
    classify_future_reserve_alert,
    evaluate_future_reserve_adequacy,
    generate_multi_scenario_outlook,
    get_capacity_definitions,
    get_default_scenario_configs,
    load_dependable_capacity_benchmarks,
    load_weekly_supply_outlook,
    run_horizon_supply_demand_assessment,
    DOE_ON_GRID_DEPENDABLE_BENCHMARKS,
    DOE_OFF_GRID_DEPENDABLE_BENCHMARKS,
)
from integrated_forecasting import (
    align_supply_envelope_with_timestamps,
    evaluate_integrated_reserve_outlook,
    aggregate_integrated_daily_calendar,
    run_integrated_electricity_outlook,
)"""

# Handle CRLF vs LF
text_norm = text.replace("\r\n", "\n")
old_imports_norm = old_imports.replace("\r\n", "\n")
new_imports_norm = new_imports.replace("\r\n", "\n")

if old_imports_norm in text_norm:
    text_norm = text_norm.replace(old_imports_norm, new_imports_norm, 1)
    print("Imports replaced successfully.")
else:
    print("ERROR: old_imports not found!")

# 2. Add cached integrated outlook function
old_cache = """@st.cache_data(show_spinner=False)
def get_cached_weekly_outages() -> pd.DataFrame:
    return load_weekly_technology_outages()"""

new_cache = """@st.cache_data(show_spinner=False)
def get_cached_weekly_outages() -> pd.DataFrame:
    return load_weekly_technology_outages()

@st.cache_data(show_spinner=False)
def get_cached_integrated_outlook(horizon_str: str, model_choice: str) -> Dict:
    return run_integrated_electricity_outlook(horizon_str=horizon_str, model_choice=model_choice)"""

old_cache_norm = old_cache.replace("\r\n", "\n")
new_cache_norm = new_cache.replace("\r\n", "\n")

if old_cache_norm in text_norm:
    text_norm = text_norm.replace(old_cache_norm, new_cache_norm, 1)
    print("Cache function added successfully.")
else:
    print("ERROR: old_cache not found!")

# 3. Locate Page 7 and Page 8 block
p7_anchor = 'elif page_selection == "🔮 Electricity Demand Forecasting":'
p9_anchor = 'elif page_selection == "⚡ Power Interruption Analytics & Risk Prediction":'

p7_idx = text_norm.find(p7_anchor)
p9_idx = text_norm.find(p9_anchor)

if p7_idx == -1 or p9_idx == -1:
    print(f"ERROR: Anchors not found. p7_idx={p7_idx}, p9_idx={p9_idx}")
    exit(1)

new_p7_p8_code = """elif page_selection == "🔮 Electricity Demand Forecasting":
    render_header("Electricity Demand Predictive Analytics & Multi-Horizon Forecasting")

    # Data Freshness & Non-Fabrication Boundary Notice
    st.markdown(\"\"\"
    <div style="background: rgba(15, 23, 42, 0.7); border: 1px solid rgba(0, 240, 255, 0.3); border-left: 5px solid #00F0FF; border-radius: 8px; padding: 0.75rem 1.1rem; margin-bottom: 1.1rem;">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 0.5rem;">
            <span style="font-weight: 700; color: #00F0FF; font-size: 0.92rem;">📅 DATA FRESHNESS & STATISTICAL HORIZON GOVERNANCE</span>
            <span style="background: rgba(0, 240, 255, 0.15); color: #38BDF8; font-size: 0.75rem; padding: 2px 8px; border-radius: 4px; font-weight: 600;">Verified SCADA: 2013–2025</span>
        </div>
        <div style="font-size: 0.83rem; color: #94A3B8; margin-top: 0.35rem; line-height: 1.45;">
            Verified historical hourly SCADA load telemetry terminates on <b>December 31, 2025 at 24:00 PST</b> (113,952 verified hours).
            Forward load curves across 2026 are model-projected forecasts synthesized from historical multi-year diurnal patterns,
            PAGASA climatological temperature normals, and long-term annual demand growth. Predictions include dual 80% and 95% uncertainty intervals.
        </div>
    </div>
    \"\"\", unsafe_allow_html=True)

    # 1. Controls Row
    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([1.3, 1.4, 1.1])

    with ctrl_col1:
        horizon_options = list(HORIZON_MAP.keys())
        selected_horizon = st.selectbox(
            "Select Forecast Horizon:",
            horizon_options,
            index=3,  # Default: "Next 7 Days"
            help="Supported operational horizons: 24h/48h/72h (short-term dispatch), 7d/14d/30d (medium-term planning), 1M/3M/6M/12M (long-term adequacy)."
        )

    with ctrl_col2:
        model_options = [
            "Auto-Select Best Model",
            "Adaptive Hybrid Forecaster",
            "Multi-Seasonal Harmonic Regression",
            "Seasonal Naive (168h Baseline)",
            "Holt-Winters Exponential Smoothing",
            "Weather-Augmented Demand Forecaster"
        ]
        selected_model_option = st.selectbox(
            "Select Predictive Model:",
            model_options,
            index=0,
            help="Auto-Select chooses the model with lowest out-of-sample MAE for this horizon."
        )

    with ctrl_col3:
        context_days = st.slider(
            "Historical Context Window (Days):",
            min_value=3, max_value=30, value=7, step=1,
            help="Number of preceding historical days to display on the timeline leading up to the forecast."
        )

    # Load forecast data from cached engine
    fc_results = get_cached_demand_forecast(selected_horizon, selected_model_option)
    fc_df = fc_results["forecast_df"]
    summary_kpi = fc_results["summary_kpis"]
    daily_df = fc_results.get("daily_summary_df", pd.DataFrame())
    monthly_df = fc_results.get("monthly_summary_df", pd.DataFrame())
    leaderboard = fc_results["leaderboard_df"]
    actual_vs_pred = fc_results["actual_vs_predicted_df"]
    best_model_name = fc_results["best_model_name"]
    active_model_name = fc_results["selected_model_name"]

    # 2. Executive KPI Cards Row (6 columns)
    k1, k2, k3, k4, k5, k6 = st.columns(6)

    with k1:
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">Forecasted Peak Load</div>
            <div class="kpi-value" style="color: #F59E0B;">{summary_kpi['expected_peak_mw']:,.0f} <span style="font-size: 0.85rem;">MW</span></div>
            <div class="kpi-subtext">{summary_kpi['expected_peak_timestamp']}</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    with k2:
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">Forecasted Average Load</div>
            <div class="kpi-value" style="color: #00F0FF;">{summary_kpi['forecasted_avg_mw']:,.0f} <span style="font-size: 0.85rem;">MW</span></div>
            <div class="kpi-subtext">Across {summary_kpi['forecast_hours']:,} hours horizon</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    with k3:
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">Expected Base Load (Min)</div>
            <div class="kpi-value" style="color: #38BDF8;">{summary_kpi['forecasted_min_mw']:,.0f} <span style="font-size: 0.85rem;">MW</span></div>
            <div class="kpi-subtext">Off-peak nighttime minimum</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    with k4:
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">80% Peak Interval</div>
            <div class="kpi-value" style="font-size: 1.05rem; color: #38BDF8; margin-top: 0.35rem;">
                [{summary_kpi.get('expected_peak_lower_80', summary_kpi['expected_peak_lower_95']):,.0f} – {summary_kpi.get('expected_peak_upper_80', summary_kpi['expected_peak_upper_95']):,.0f}] <span style="font-size: 0.75rem;">MW</span>
            </div>
            <div class="kpi-subtext">Moderate error band (Z=1.28)</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    with k5:
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">95% Peak Interval</div>
            <div class="kpi-value" style="font-size: 1.05rem; color: #A855F7; margin-top: 0.35rem;">
                [{summary_kpi['expected_peak_lower_95']:,.0f} – {summary_kpi['expected_peak_upper_95']:,.0f}] <span style="font-size: 0.75rem;">MW</span>
            </div>
            <div class="kpi-subtext">Statistical boundary (Z=1.96)</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    with k6:
        active_match = leaderboard[leaderboard["Model_Name"] == active_model_name]
        active_row = active_match.iloc[0] if not active_match.empty else leaderboard.iloc[0]
        bias_val = active_row.get("Bias_MW", 0.0)
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">Model Accuracy & Bias</div>
            <div class="kpi-value" style="color: #10B981;">{active_row['MAPE_Pct']:.2f}%</div>
            <div class="kpi-subtext">Bias: {bias_val:+,.0f} MW • {summary_kpi.get('total_energy_gwh', 0):,.0f} GWh</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. Interactive Multi-Horizon Analysis Tabs
    fc_tab1, fc_tab2, fc_tab3, fc_tab4 = st.tabs([
        "📈 Hourly Load Profile & Dual Prediction Ribbons",
        "📅 Daily Aggregation Summary",
        "🗓️ Monthly Aggregation Summary",
        "🏆 Model Leaderboard & Validation"
    ])

    with fc_tab1:
        hourly_df = get_cached_hourly_demand()
        context_hours = context_days * 24
        recent_hist = hourly_df.iloc[-context_hours:].copy()
        recent_hist["Timestamp"] = pd.to_datetime(recent_hist["Date"]) + pd.to_timedelta(recent_hist["Hour"] - 1, unit="h")

        fig_fc = go.Figure()

        # Historical Actuals
        fig_fc.add_trace(go.Scatter(
            x=recent_hist["Timestamp"],
            y=recent_hist["Demand_MW"],
            name="Historical Observed Demand (Dec 2025)",
            mode="lines",
            line=dict(color="#64748B", width=2),
            hovertemplate="%{x}<br>Actual: %{y:,.0f} MW<extra></extra>"
        ))

        # Upper 95% Bound
        fig_fc.add_trace(go.Scatter(
            x=fc_df["Timestamp"],
            y=fc_df["Upper_Bound_95_MW"],
            name="Upper 95% Bound",
            mode="lines",
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip"
        ))

        # Lower 95% Bound (fill to Upper 95%)
        fig_fc.add_trace(go.Scatter(
            x=fc_df["Timestamp"],
            y=fc_df["Lower_Bound_95_MW"],
            name="95% Prediction Interval",
            mode="lines",
            line=dict(width=0),
            fill="tonexty",
            fillcolor="rgba(0, 240, 255, 0.10)",
            hovertemplate="%{x}<br>95% Range: [%{y:,.0f} MW - Upper]<extra></extra>"
        ))

        # Upper 80% Bound
        if "Upper_Bound_80_MW" in fc_df.columns:
            fig_fc.add_trace(go.Scatter(
                x=fc_df["Timestamp"],
                y=fc_df["Upper_Bound_80_MW"],
                name="Upper 80% Bound",
                mode="lines",
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip"
            ))

            fig_fc.add_trace(go.Scatter(
                x=fc_df["Timestamp"],
                y=fc_df["Lower_Bound_80_MW"],
                name="80% Prediction Interval",
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                fillcolor="rgba(0, 240, 255, 0.20)",
                hovertemplate="%{x}<br>80% Range: [%{y:,.0f} MW - Upper]<extra></extra>"
            ))

        # Forward Point Forecast
        fig_fc.add_trace(go.Scatter(
            x=fc_df["Timestamp"],
            y=fc_df["Forecast_Demand_MW"],
            name=f"Point Forecast ({active_model_name})",
            mode="lines+markers" if len(fc_df) <= 168 else "lines",
            line=dict(color="#00F0FF", width=2.8),
            marker=dict(size=3, color="#38BDF8"),
            hovertemplate="%{x}<br><b>Forecast: %{y:,.0f} MW</b><extra></extra>"
        ))

        origin_ts = fc_df["Timestamp"].iloc[0]
        fig_fc.add_vline(
            x=origin_ts,
            line_width=2,
            line_dash="dash",
            line_color="#F59E0B",
            annotation_text="Forecast Origin (Jan 1, 2026)",
            annotation_position="top left",
            annotation_font=dict(color="#F59E0B", size=10)
        )

        fig_fc.update_layout(
            yaxis_title="Electricity Demand (MW)",
            xaxis_title="Timeline (PST)",
            hovermode="x unified",
            title=f"Luzon Grid Hourly Load Forecast Progression: Historical Context ({context_days} Days) ➔ {selected_horizon}"
        )
        style_plotly_dark(fig_fc, height=440)
        st.plotly_chart(fig_fc, use_container_width=True)

    with fc_tab2:
        st.markdown(f'<div class="section-header">📅 Daily Load Summary & Peak Analysis ({selected_horizon})</div>', unsafe_allow_html=True)
        if not daily_df.empty:
            col_d_chart, col_d_tbl = st.columns([1.2, 1.3])
            with col_d_chart:
                fig_daily = go.Figure()
                fig_daily.add_trace(go.Bar(
                    x=daily_df["Date"],
                    y=daily_df["Peak_Demand_MW"],
                    name="Daily Peak Load (MW)",
                    marker_color="#F59E0B",
                    text=[f"{v:,.0f}" for v in daily_df["Peak_Demand_MW"]],
                    textposition="auto"
                ))
                fig_daily.add_trace(go.Scatter(
                    x=daily_df["Date"],
                    y=daily_df["Avg_Demand_MW"],
                    name="Daily Average Load (MW)",
                    mode="lines+markers",
                    line=dict(color="#00F0FF", width=2.5)
                ))
                fig_daily.update_layout(
                    yaxis_title="Demand (MW)",
                    xaxis_title="Date",
                    title="Daily Peak vs Average Demand Trajectory",
                    hovermode="x unified"
                )
                style_plotly_dark(fig_daily, height=380)
                st.plotly_chart(fig_daily, use_container_width=True)

            with col_d_tbl:
                disp_daily = daily_df[["Date", "Day_of_Week", "Peak_Demand_MW", "Min_Demand_MW", "Avg_Demand_MW", "Total_Energy_GWh", "Peak_Hour"]].copy()
                disp_daily.rename(columns={
                    "Day_of_Week": "Day",
                    "Peak_Demand_MW": "Peak (MW)",
                    "Min_Demand_MW": "Min (MW)",
                    "Avg_Demand_MW": "Avg (MW)",
                    "Total_Energy_GWh": "Energy (GWh)",
                    "Peak_Hour": "Peak Hour"
                }, inplace=True)
                st.dataframe(
                    disp_daily.style.format({
                        "Peak (MW)": "{:,.1f}",
                        "Min (MW)": "{:,.1f}",
                        "Avg (MW)": "{:,.1f}",
                        "Energy (GWh)": "{:,.2f}"
                    }),
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.info("Daily summary is not applicable for this horizon.")

    with fc_tab3:
        st.markdown(f'<div class="section-header">🗓️ Monthly Aggregated Demand Trajectory ({selected_horizon})</div>', unsafe_allow_html=True)
        if not monthly_df.empty:
            col_m_chart, col_m_tbl = st.columns([1.2, 1.3])
            with col_m_chart:
                fig_m = go.Figure()
                fig_m.add_trace(go.Bar(
                    x=monthly_df["Month_Name"],
                    y=monthly_df["Peak_Demand_MW"],
                    name="Monthly Peak (MW)",
                    marker_color="#F59E0B"
                ))
                fig_m.add_trace(go.Scatter(
                    x=monthly_df["Month_Name"],
                    y=monthly_df["Avg_Demand_MW"],
                    name="Monthly Avg (MW)",
                    mode="lines+markers",
                    line=dict(color="#00F0FF", width=2.5)
                ))
                fig_m.update_layout(
                    yaxis_title="Demand (MW)",
                    title="Monthly Peak and Average Demand",
                    hovermode="x unified"
                )
                style_plotly_dark(fig_m, height=380)
                st.plotly_chart(fig_m, use_container_width=True)

            with col_m_tbl:
                disp_m = monthly_df[["Month_Name", "Peak_Demand_MW", "Min_Demand_MW", "Avg_Demand_MW", "Total_Energy_GWh", "Peak_Date"]].copy()
                disp_m.rename(columns={
                    "Month_Name": "Month",
                    "Peak_Demand_MW": "Peak (MW)",
                    "Min_Demand_MW": "Min (MW)",
                    "Avg_Demand_MW": "Avg (MW)",
                    "Total_Energy_GWh": "Energy (GWh)",
                    "Peak_Date": "Peak Date"
                }, inplace=True)
                st.dataframe(
                    disp_m.style.format({
                        "Peak (MW)": "{:,.1f}",
                        "Min (MW)": "{:,.1f}",
                        "Avg (MW)": "{:,.1f}",
                        "Energy (GWh)": "{:,.2f}"
                    }),
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.info("Select a longer horizon (e.g. Next 30 Days, Next Calendar Month, Next 3/6/12 Months) to view monthly aggregations.")

    with fc_tab4:
        col_eval_table, col_eval_chart = st.columns([1.3, 1.2])

        with col_eval_table:
            st.markdown(f'<div class="section-header">🏆 Candidate Models Out-of-Sample Leaderboard ({selected_horizon})</div>', unsafe_allow_html=True)
            st.caption("Rigorous chronological evaluation on the holdout period. Shuffling and data leakage are strictly prevented.")

            disp_lead = leaderboard[["Rank", "Model_Name", "MAE_MW", "RMSE_MW", "MAPE_Pct", "Bias_MW", "Improvement_Pct"]].copy()
            disp_lead.rename(columns={
                "MAE_MW": "MAE (MW)",
                "RMSE_MW": "RMSE (MW)",
                "MAPE_Pct": "MAPE (%)",
                "Bias_MW": "Bias (MW)",
                "Improvement_Pct": "Improvement (%)"
            }, inplace=True)

            st.dataframe(
                disp_lead.style.format({
                    "MAE (MW)": "{:,.1f}",
                    "RMSE (MW)": "{:,.1f}",
                    "MAPE (%)": "{:.2f}%",
                    "Bias (MW)": "{:+,.1f}",
                    "Improvement (%)": "{:+.1f}%"
                }).map(
                    lambda val: "color: #10B981; font-weight: bold;" if val == 1 else "",
                    subset=["Rank"]
                ),
                use_container_width=True,
                hide_index=True
            )

            st.info(\"\"\"
            **Metric Interpretations for Grid Planners:**  
            - **MAE (Mean Absolute Error):** Average magnitude of forecasting error in Megawatts. Lower is better.  
            - **RMSE (Root Mean Squared Error):** Penalizes large peak misses heavily; essential for capacity planning.  
            - **MAPE (Mean Absolute Percentage Error):** Relative error percentage against observed demand. Under 10% is industry standard.
            - **Bias (Mean Forecast Error):** Indicates systematic tendency to overforecast (positive) or underforecast (negative).
            \"\"\")

        with col_eval_chart:
            st.markdown('<div class="section-header">🎯 Out-of-Sample Validation (Actual vs Predicted)</div>', unsafe_allow_html=True)
            fig_val = go.Figure()
            fig_val.add_trace(go.Scatter(
                x=actual_vs_pred["Timestamp"],
                y=actual_vs_pred["Actual_Demand_MW"],
                name="Ground Truth Actual",
                mode="lines",
                line=dict(color="#10B981", width=2)
            ))
            fig_val.add_trace(go.Scatter(
                x=actual_vs_pred["Timestamp"],
                y=actual_vs_pred["Predicted_Demand_MW"],
                name="Model Prediction",
                mode="lines",
                line=dict(color="#F59E0B", width=2, dash="dot")
            ))
            fig_val.update_layout(
                yaxis_title="Demand (MW)",
                hovermode="x unified",
                title=f"Holdout Validation Window ({selected_horizon} Prior)"
            )
            style_plotly_dark(fig_val, height=360)
            st.plotly_chart(fig_val, use_container_width=True)

    # 4. Grid Operational Insights & Adequacy Analysis
    st.markdown('<div class="section-header">💡 Grid Operational Insights & Adequacy Analysis</div>', unsafe_allow_html=True)
    
    dependable_ref_mw = 20340.0
    projected_reserve_mw = dependable_ref_mw - summary_kpi["expected_peak_mw"]
    projected_margin_pct = (projected_reserve_mw / summary_kpi["expected_peak_mw"]) * 100.0

    st.markdown(f\"\"\"
    - **Projected Peak Demand Timing:** The maximum demand of **{summary_kpi['expected_peak_mw']:,.0f} MW** is anticipated on **{summary_kpi['expected_peak_timestamp']}**, coinciding with peak commercial activity and space-cooling demand.
    - **Resource Adequacy Cushion:** Against the benchmark On-Grid dependable capacity of **{dependable_ref_mw:,.0f} MW**, the expected peak demand leaves a projected operating reserve of **+{projected_reserve_mw:,.0f} MW** (Reserve Margin: **{projected_margin_pct:+.1f}%**).
    - **Diurnal Load Dynamics:** Base load is expected to trough around **{summary_kpi['forecasted_min_mw']:,.0f} MW** during late-night off-peak hours (02:00–05:00 PST), providing ample operational headroom for nighttime thermal maintenance and pumped-storage charging.
    \"\"\")

    # 5. CSV Download Facility
    clean_horizon_label = selected_horizon.replace(" ", "_").lower()
    csv_forecast = fc_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label=f"📥 Download {selected_horizon} Forecast Results with Intervals (CSV)",
        data=csv_forecast,
        file_name=f"luzon_demand_forecast_{clean_horizon_label}.csv",
        mime="text/csv"
    )

    # 6. Regulatory & Operational Disclaimer
    st.warning(f\"\"\"
    ⚠️ **PREDICTIVE ANALYTICS GOVERNANCE & INTEGRITY NOTICE:**  
    {fc_results['disclaimer']}
    \"\"\")


# ===========================================================================
# PAGE 8 – ELECTRICITY SUPPLY FORECASTING & RESERVE ADEQUACY
# ===========================================================================

elif page_selection == "📈 Electricity Supply Forecasting & Reserves":
    render_header("Scenario-Based Supply Forecasting & Future Reserve Adequacy")

    outlook_all = get_cached_weekly_supply_outlook()
    benchmarks_data = get_cached_dependable_benchmarks()
    cap_defs = get_capacity_definitions()

    # 1. Capacity Taxonomy & Technical Metrics Expander
    with st.expander("📖 Capacity Taxonomy & Operational Roles (Installed vs Dependable vs Available vs Actual vs Projected)", expanded=False):
        st.markdown(\"\"\"
        To prevent conceptual ambiguity in grid adequacy assessments, KISLAP strictly distinguishes among five operational capacity definitions:
        \"\"\")
        c_cols = st.columns(5)
        for idx, (term, details) in enumerate(cap_defs.items()):
            with c_cols[idx]:
                st.markdown(f\"\"\"
                <div style="background: rgba(30, 41, 59, 0.7); border: 1px solid rgba(0, 240, 255, 0.2); border-radius: 6px; padding: 0.7rem; height: 100%;">
                    <div style="font-weight: 700; color: #00F0FF; font-size: 0.85rem;">{term}</div>
                    <div style="font-size: 0.75rem; color: #CBD5E1; margin-top: 0.35rem; line-height: 1.35;">{details['definition']}</div>
                    <div style="font-size: 0.72rem; color: #94A3B8; margin-top: 0.4rem; border-top: 1px solid rgba(255,255,255,0.08); padding-top: 0.3rem;">
                        <b>Role:</b> {details['role']}<br>
                        <b>Limitation:</b> {details['limitations']}
                    </div>
                </div>
                \"\"\", unsafe_allow_html=True)

    # 2. Controls Row
    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([1.1, 1.3, 1.2])

    with ctrl_col1:
        selected_year = st.selectbox(
            "Select Outlook Year:",
            [2024, 2025, 2026],
            index=1,
            help="Official NGCP Weekly Power Outlook data available for 2024, 2025, and 2026."
        )

    year_outlook = outlook_all[outlook_all["Year"] == selected_year].sort_values("Week").reset_index(drop=True)

    with ctrl_col2:
        peak_idx = int(year_outlook["Demand MW"].idxmax())
        week_options = [
            f"Week {row['Week']:02d} ({row['Start Date']} to {row['End Date']})"
            for _, row in year_outlook.iterrows()
        ]
        selected_week_str = st.selectbox(
            "Select Evaluation Week:",
            week_options,
            index=peak_idx,
            help="Select any calendar week to evaluate scenario available supply and reserve adequacy."
        )
        selected_week_num = int(selected_week_str.split()[1])

    with ctrl_col3:
        demand_source = st.radio(
            "Demand Reference:",
            ["NGCP Outlook Peak", "KISLAP Dynamic Forecaster"],
            horizontal=True,
            help="Choose between official NGCP forecasted peak or the KISLAP machine learning dynamic forecast."
        )

    # 3. Configurable Scenario Parameters Expander
    with st.expander("⚙️ Configure Hypothetical Scenario Parameters (Stress-Testing Assumptions)", expanded=False):
        sc_col1, sc_col2, sc_col3 = st.columns(3)
        with sc_col1:
            st.markdown("**🟢 Optimistic Scenario**")
            st.caption("Uses documented GOMP planned maintenance only. Zero forced outages assumed.")
            opt_unplanned = 0.0
            opt_derate = 0.0
        with sc_col2:
            st.markdown("**🟡 Moderate Scenario**")
            mod_unplanned = st.slider(
                "Moderate Hypothetical Forced Outage (MW):",
                min_value=0.0, max_value=2000.0, value=650.0, step=50.0,
                help="Default 650 MW simulates the unexpected loss of 1 large baseload unit (e.g. Sual 647 MW or Dinginin 668 MW)."
            )
            mod_derate = 0.0
        with sc_col3:
            st.markdown("**🔴 Stressed Scenario**")
            str_unplanned = st.slider(
                "Stressed Hypothetical Forced Outage (MW):",
                min_value=500.0, max_value=3000.0, value=1300.0, step=100.0,
                help="Default 1,300 MW simulates simultaneous tripping of 2 large baseload units."
            )
            str_derate = st.slider(
                "Ambient Heat / Fuel Derating (MW):",
                min_value=0.0, max_value=1500.0, value=500.0, step=50.0,
                help="Simulates tropical heat derating of thermal units and gas pipeline restrictions."
            )

    active_scenarios = {
        "Optimistic": SupplyScenarioConfig(
            scenario_name="Optimistic",
            unplanned_outage_allowance_mw=opt_unplanned,
            capacity_derating_mw=opt_derate,
            assumptions_description="Documented GOMP planned maintenance deductions only; zero forced outages."
        ),
        "Moderate": SupplyScenarioConfig(
            scenario_name="Moderate",
            unplanned_outage_allowance_mw=mod_unplanned,
            capacity_derating_mw=mod_derate,
            assumptions_description=f"Applies planned maintenance plus {mod_unplanned:,.0f} MW hypothetical forced outage allowance."
        ),
        "Stressed": SupplyScenarioConfig(
            scenario_name="Stressed",
            unplanned_outage_allowance_mw=str_unplanned,
            capacity_derating_mw=str_derate,
            assumptions_description=f"Applies planned maintenance plus {str_unplanned:,.0f} MW forced outage and {str_derate:,.0f} MW deratings."
        )
    }

    selected_row = year_outlook[year_outlook["Week"] == selected_week_num].iloc[0]
    base_avail_mw = float(selected_row["Available MW"])
    dep_benchmark_mw = float(selected_row["Dependable MW"])
    outlook_demand_mw = float(selected_row["Demand MW"])

    if demand_source == "KISLAP Dynamic Forecaster":
        try:
            dynamic_fc = get_cached_demand_forecast("Next 7 Days", "Auto-Select Best Model")
            effective_demand_mw = float(dynamic_fc["summary_kpis"]["expected_peak_mw"])
            demand_note = f"Dynamic ML 7-Day Peak ({effective_demand_mw:,.0f} MW)"
        except Exception:
            effective_demand_mw = outlook_demand_mw
            demand_note = f"NGCP Outlook Peak ({outlook_demand_mw:,.0f} MW, fallback)"
    else:
        effective_demand_mw = outlook_demand_mw
        demand_note = f"NGCP Outlook Peak ({outlook_demand_mw:,.0f} MW)"

    scenario_eval = evaluate_future_reserve_adequacy(
        demand_forecast_mw=effective_demand_mw,
        available_supply_base_mw=base_avail_mw,
        custom_scenarios=active_scenarios
    )

    # 4. Scenario Selector & KPI Dashboard
    st.markdown('<div class="section-header">📊 Scenario Reserve Adequacy KPIs (Week-Specific)</div>', unsafe_allow_html=True)

    active_sc_tab = st.radio(
        "Display Scenario Metrics:",
        ["Optimistic", "Moderate", "Stressed"],
        index=1,
        horizontal=True
    )

    sc_data = scenario_eval[active_sc_tab]
    supply_calc = sc_data["supply_details"]
    res_metrics = sc_data["reserve_metrics"]
    alert_info = sc_data["alert_assessment"]

    kpi_c1, kpi_c2, kpi_c3, kpi_c4, kpi_c5, kpi_c6 = st.columns(6)

    with kpi_c1:
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">Dependable Capacity</div>
            <div class="kpi-value">{dep_benchmark_mw:,.0f} <span class="kpi-unit">MW</span></div>
            <div class="kpi-delta">DOE Benchmark (On-Grid)</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    with kpi_c2:
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">Base Available Supply</div>
            <div class="kpi-value">{base_avail_mw:,.0f} <span class="kpi-unit">MW</span></div>
            <div class="kpi-delta">NGCP Outlook (Week {selected_week_num})</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    with kpi_c3:
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">{active_sc_tab} Supply</div>
            <div class="kpi-value" style="color: #00F0FF;">{supply_calc['projected_supply_mw']:,.0f} <span class="kpi-unit">MW</span></div>
            <div class="kpi-delta">Hypothetical Deductions: {supply_calc['total_hypothetical_deduction_mw']:,.0f} MW</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    with kpi_c4:
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">Forecasted Demand</div>
            <div class="kpi-value">{effective_demand_mw:,.0f} <span class="kpi-unit">MW</span></div>
            <div class="kpi-delta">{demand_note}</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    with kpi_c5:
        res_color = "#38A169" if res_metrics['operating_reserve_mw'] >= 1200 else "#D69E2E" if res_metrics['operating_reserve_mw'] >= 668 else "#DD6B20" if res_metrics['operating_reserve_mw'] >= 0 else "#E53E3E"
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">Operating Reserve</div>
            <div class="kpi-value" style="color: {res_color};">{res_metrics['operating_reserve_mw']:+,.0f} <span class="kpi-unit">MW</span></div>
            <div class="kpi-delta">Reserve Margin: {res_metrics['reserve_margin_pct']:+.1f}%</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    with kpi_c6:
        gap_val = res_metrics['supply_gap_mw']
        gap_label = "Supply Deficit" if gap_val > 0 else "Reserve Surplus"
        gap_color = "#E53E3E" if gap_val > 0 else "#38A169"
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">{gap_label}</div>
            <div class="kpi-value" style="color: {gap_color};">{abs(gap_val):,.0f} <span class="kpi-unit">MW</span></div>
            <div class="kpi-delta">{'Deficit Risk' if gap_val > 0 else 'Adequate Cushion'}</div>
        </div>
        \"\"\", unsafe_allow_html=True)

    # 5. Alert Banner & Operational Distinction
    banner_bg = (
        "#1C3829" if alert_info["risk_classification"] == "NORMAL"
        else "#3D2E0B" if alert_info["risk_classification"] == "YELLOW RISK"
        else "#431E12" if alert_info["risk_classification"] == "RED RISK"
        else "#4A1212"
    )
    banner_border = alert_info["status_color"]

    st.markdown(f\"\"\"
    <div style="background-color: {banner_bg}; border: 1px solid {banner_border}; border-left: 6px solid {banner_border}; border-radius: 8px; padding: 1.1rem 1.4rem; margin: 1.2rem 0;">
        <div style="font-size: 1.2rem; font-weight: 800; color: {banner_border};">
            🚨 {alert_info['risk_classification']} — Analytical Risk Projection ({active_sc_tab} Scenario)
        </div>
        <div style="font-size: 0.95rem; color: #E2E8F0; margin-top: 0.35rem; line-height: 1.5;">
            {alert_info['description']}
        </div>
        <div style="display: flex; gap: 2rem; margin-top: 0.6rem; font-size: 0.85rem; color: #94A3B8; flex-wrap: wrap;">
            <span><b>Contingency Reserve Threshold (N-1):</b> {alert_info.get('contingency_threshold_mw', 668):,.0f} MW</span>
            <span><b>Regulating Reserve Requirement (4%):</b> {alert_info.get('regulating_reserve_mw', 0):,.0f} MW</span>
            <span><b>Total Required Spinning Reserve:</b> {alert_info.get('total_required_spinning_mw', 1200):,.0f} MW</span>
        </div>
        <div style="font-size: 0.78rem; color: #E2E8F0; background: rgba(0,0,0,0.25); padding: 0.5rem 0.8rem; border-radius: 4px; margin-top: 0.6rem; line-height: 1.4;">
            ⚠️ <b>OPERATIONAL DISTINCTION:</b> Grid supply shortage risks (Yellow Alert, Red Alert, and Supply Deficit) indicate bulk transmission grid generation adequacy and do NOT equate to confirmed customer-level power interruptions. Localized customer outages depend on distribution utility feeder protection, substation switching, and NGCP Manual Load Dropping (MLD) protocols.
        </div>
    </div>
    \"\"\", unsafe_allow_html=True)

    # 6. Visualizations (including Integrated Forward Reserve Outlook)
    st.markdown('<div class="section-header">📈 Supply-Demand Scenarios & Technology Outlook</div>', unsafe_allow_html=True)

    tab_chart1, tab_chart2, tab_chart3, tab_chart4 = st.tabs([
        "🔮 Integrated Forward Reserve Outlook",
        "📅 52-Week Supply Outlook Timeline",
        "⚖️ Multi-Scenario Comparison",
        "⚡ Generation Capacity by Technology"
    ])

    with tab_chart1:
        st.markdown("### 🔮 High-Resolution Integrated Demand & Supply Outlook")
        int_c1, int_c2 = st.columns([1.5, 1.5])
        with int_c1:
            int_horizon = st.selectbox(
                "Select Integrated Forecast Horizon:",
                list(HORIZON_MAP.keys()),
                index=3,
                key="int_outlook_horizon_select"
            )
        with int_c2:
            int_model = st.selectbox(
                "Demand Forecast Model:",
                ["Auto-Select Best Model", "Adaptive Hybrid Forecaster", "Multi-Seasonal Harmonic Regression", "Weather-Augmented Demand Forecaster"],
                index=0,
                key="int_outlook_model_select"
            )

        int_res = get_cached_integrated_outlook(int_horizon, int_model)
        int_df = int_res["integrated_df"]
        int_kpi = int_res["summary_kpis"]
        int_cal = int_res["daily_calendar_df"]

        # Integrated KPI Row
        ik1, ik2, ik3, ik4, ik5 = st.columns(5)
        with ik1:
            st.markdown(f\"\"\"
            <div class="kpi-card">
                <div class="kpi-label">Peak Demand</div>
                <div class="kpi-value" style="color: #F59E0B;">{int_kpi['peak_demand_mw']:,.0f} <span style="font-size: 0.8rem;">MW</span></div>
                <div class="kpi-subtext">{int_kpi['peak_demand_timestamp']}</div>
            </div>
            \"\"\", unsafe_allow_html=True)
        with ik2:
            st.markdown(f\"\"\"
            <div class="kpi-card">
                <div class="kpi-label">Optimistic Min Reserve</div>
                <div class="kpi-value" style="color: #10B981;">{int_kpi['min_reserve_Optimistic_mw']:+,.0f} <span style="font-size: 0.8rem;">MW</span></div>
                <div class="kpi-subtext">Deficit Hours: {int_kpi['deficit_hours_Optimistic']}</div>
            </div>
            \"\"\", unsafe_allow_html=True)
        with ik3:
            st.markdown(f\"\"\"
            <div class="kpi-card">
                <div class="kpi-label">Moderate Min Reserve</div>
                <div class="kpi-value" style="color: #F59E0B;">{int_kpi['min_reserve_Moderate_mw']:+,.0f} <span style="font-size: 0.8rem;">MW</span></div>
                <div class="kpi-subtext">Deficit Hours: {int_kpi['deficit_hours_Moderate']}</div>
            </div>
            \"\"\", unsafe_allow_html=True)
        with ik4:
            st.markdown(f\"\"\"
            <div class="kpi-card">
                <div class="kpi-label">Stressed Min Reserve</div>
                <div class="kpi-value" style="color: #EF4444;">{int_kpi['min_reserve_Stressed_mw']:+,.0f} <span style="font-size: 0.8rem;">MW</span></div>
                <div class="kpi-subtext">Deficit Hours: {int_kpi['deficit_hours_Stressed']}</div>
            </div>
            \"\"\", unsafe_allow_html=True)
        with ik5:
            st.markdown(f\"\"\"
            <div class="kpi-card">
                <div class="kpi-label">Horizon Duration</div>
                <div class="kpi-value" style="color: #00F0FF;">{int_kpi['forecast_hours']:,} <span style="font-size: 0.8rem;">hrs</span></div>
                <div class="kpi-subtext">{int_horizon}</div>
            </div>
            \"\"\", unsafe_allow_html=True)

        # Plotly Integrated Forward Chart
        fig_int = go.Figure()
        fig_int.add_trace(go.Scatter(
            x=int_df["Timestamp"],
            y=int_df["Supply_Optimistic_MW"],
            name="Optimistic Available Supply",
            line=dict(color="#10B981", width=2.5)
        ))
        fig_int.add_trace(go.Scatter(
            x=int_df["Timestamp"],
            y=int_df["Supply_Moderate_MW"],
            name="Moderate Supply (-650 MW)",
            line=dict(color="#F59E0B", width=2, dash="dot")
        ))
        fig_int.add_trace(go.Scatter(
            x=int_df["Timestamp"],
            y=int_df["Supply_Stressed_MW"],
            name="Stressed Supply (-1,800 MW)",
            line=dict(color="#EF4444", width=2, dash="dashdot")
        ))
        fig_int.add_trace(go.Scatter(
            x=int_df["Timestamp"],
            y=int_df["Forecast_Demand_MW"],
            name="Forecasted Electricity Demand",
            line=dict(color="#00F0FF", width=2.8)
        ))

        fig_int.update_layout(
            yaxis_title="Megawatts (MW)",
            xaxis_title="Timeline (PST)",
            title=f"Luzon Grid Forward Available Supply Scenarios vs Demand Trajectory ({int_horizon})",
            hovermode="x unified"
        )
        style_plotly_dark(fig_int, height=440)
        st.plotly_chart(fig_int, use_container_width=True)

        # Daily Risk Calendar Table
        st.markdown(f"#### 📅 Operational Risk Calendar ({int_horizon})")
        disp_cal = int_cal.copy()
        st.dataframe(
            disp_cal.style.format({
                "Peak_Demand_MW": "{:,.1f}",
                "Min_Reserve_Optimistic_MW": "{:+,.1f}",
                "Min_Reserve_Moderate_MW": "{:+,.1f}",
                "Min_Reserve_Stressed_MW": "{:+,.1f}",
                "Min_Margin_Moderate_Pct": "{:+.1f}%",
                "Min_Margin_Stressed_Pct": "{:+.1f}%",
                "Max_Deficit_Stressed_MW": "{:,.1f}"
            }),
            use_container_width=True,
            hide_index=True
        )

        csv_int = int_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label=f"📥 Download Integrated Forward Outlook Dataset ({int_horizon}) (CSV)",
            data=csv_int,
            file_name=f"luzon_integrated_outlook_{int_horizon.replace(' ', '_').lower()}.csv",
            mime="text/csv",
            key="btn_download_integrated_outlook"
        )

    with tab_chart2:
        multi_df = generate_multi_scenario_outlook(outlook_all, target_year=selected_year, custom_scenarios=active_scenarios)
        fig_52 = go.Figure()

        fig_52.add_trace(go.Scatter(
            x=multi_df["Week"],
            y=multi_df["Dependable MW"],
            name="Dependable Capacity (Benchmark)",
            line=dict(color="#64748B", width=1.5, dash="dash"),
            hoverinfo="x+y"
        ))
        fig_52.add_trace(go.Scatter(
            x=multi_df["Week"],
            y=multi_df["Available MW"],
            name="Available Capacity (GOMP Outlook)",
            line=dict(color="#00F0FF", width=2.5),
            hoverinfo="x+y"
        ))
        fig_52.add_trace(go.Scatter(
            x=multi_df["Week"],
            y=multi_df["Supply_Moderate_MW"],
            name="Moderate Supply (-650 MW)",
            line=dict(color="#ECC94B", width=2, dash="dot"),
            hoverinfo="x+y"
        ))
        fig_52.add_trace(go.Scatter(
            x=multi_df["Week"],
            y=multi_df["Supply_Stressed_MW"],
            name="Stressed Supply (-1,800 MW)",
            line=dict(color="#F56565", width=2, dash="dashdot"),
            hoverinfo="x+y"
        ))
        fig_52.add_trace(go.Scatter(
            x=multi_df["Week"],
            y=multi_df["Demand MW"],
            name="System Peak Demand",
            line=dict(color="#FFFFFF", width=2),
            hoverinfo="x+y"
        ))
        fig_52.add_vline(
            x=selected_week_num,
            line=dict(color="#38BDF8", width=1.5, dash="dash"),
            annotation_text=f"Selected Week {selected_week_num}",
            annotation_position="top left"
        )
        fig_52.update_layout(
            xaxis_title="Week Number (1 to 52)",
            yaxis_title="Megawatts (MW)",
            hovermode="x unified",
            title=f"Luzon Grid 52-Week Supply-Demand and Reserve Outlook ({selected_year})"
        )
        style_plotly_dark(fig_52, height=440)
        st.plotly_chart(fig_52, use_container_width=True)

    with tab_chart3:
        categories = ["Forecasted Demand", "Optimistic Supply", "Moderate Supply", "Stressed Supply"]
        values = [
            effective_demand_mw,
            scenario_eval["Optimistic"]["supply_details"]["projected_supply_mw"],
            scenario_eval["Moderate"]["supply_details"]["projected_supply_mw"],
            scenario_eval["Stressed"]["supply_details"]["projected_supply_mw"]
        ]
        bar_colors = ["#E2E8F0", "#38A169", "#D69E2E", "#E53E3E"]

        fig_comp = go.Figure(go.Bar(
            x=categories,
            y=values,
            marker_color=bar_colors,
            text=[f"{v:,.0f} MW" for v in values],
            textposition="auto"
        ))
        fig_comp.update_layout(
            yaxis_title="Capacity / Demand (MW)",
            title=f"Week {selected_week_num} Scenario Comparison ({selected_year})",
            xaxis=dict(tickangle=-10)
        )
        style_plotly_dark(fig_comp, height=380)
        st.plotly_chart(fig_comp, use_container_width=True)

    with tab_chart4:
        fig_fuel = go.Figure()
        tech_colors = {
            "Coal MW": "#64748B",
            "Natural Gas MW": "#38BDF8",
            "Hydro MW": "#0284C7",
            "Geothermal MW": "#F59E0B",
            "Solar MW": "#FBBF24",
            "Wind MW": "#10B981",
            "Oil Diesel MW": "#EF4444",
            "Biomass MW": "#84CC16"
        }
        for col_t, c_code in tech_colors.items():
            if col_t in year_outlook.columns:
                label = col_t.replace(" MW", "")
                fig_fuel.add_trace(go.Scatter(
                    x=year_outlook["Week"],
                    y=year_outlook[col_t],
                    name=label,
                    stackgroup="one",
                    line=dict(width=0.5, color=c_code),
                    hoverinfo="x+y+name"
                ))
        fig_fuel.update_layout(
            xaxis_title="Week Number",
            yaxis_title="Available Capacity (MW)",
            title=f"Available Generation Capacity by Fuel Technology ({selected_year})",
            hovermode="x unified"
        )
        style_plotly_dark(fig_fuel, height=440)
        st.plotly_chart(fig_fuel, use_container_width=True)

    # 7. Tabular Outlook & CSV Export
    st.markdown('<div class="section-header">📋 Multi-Scenario Reserve Summary Table</div>', unsafe_allow_html=True)

    summary_table_rows = []
    for sc_name in ["Optimistic", "Moderate", "Stressed"]:
        sc_row = scenario_eval[sc_name]
        sup_val = sc_row["supply_details"]["projected_supply_mw"]
        dem_val = sc_row["reserve_metrics"]["forecasted_demand_mw"]
        op_res_val = sc_row["reserve_metrics"]["operating_reserve_mw"]
        rm_val = sc_row["reserve_metrics"]["reserve_margin_pct"]
        gap_val = sc_row["reserve_metrics"]["supply_gap_mw"]
        alert_val = sc_row["alert_assessment"]["risk_classification"]
        summary_table_rows.append({
            "Scenario": sc_name,
            "Projected Supply (MW)": f"{sup_val:,.1f}",
            "Forecasted Demand (MW)": f"{dem_val:,.1f}",
            "Operating Reserve (MW)": f"{op_res_val:+,.1f}",
            "Reserve Margin (%)": f"{rm_val:+.1f}%",
            "Supply Gap (MW)": f"{gap_val:,.1f}",
            "Analytical Risk Level": alert_val,
            "Assumptions": sc_row["scenario_config"]["assumptions_description"]
        })
    st.dataframe(pd.DataFrame(summary_table_rows), use_container_width=True, hide_index=True)

    csv_outlook = year_outlook.to_csv(index=False).encode('utf-8')
    st.download_button(
        label=f"📥 Download Full {selected_year} Weekly Supply Outlook Dataset (CSV)",
        data=csv_outlook,
        file_name=f"luzon_weekly_supply_outlook_{selected_year}.csv",
        mime="text/csv"
    )

    # 8. Discrepancy Reconciliation & MIMAROPA Separation Notice
    st.info(f\"\"\"
    📌 **CAPACITY BENCHMARK & GEOGRAPHIC RECONCILIATION NOTES:**
    - **Interconnected Grid Benchmark:** Interconnected Luzon Grid spinning reserves are benchmarked against **{dep_benchmark_mw:,.0f} MW** (DOE On-Grid Dependable Capacity, Page 2).
    - **Discrepancy Reconciliation:** An earlier preliminary draft cited 18,970 MW, which was a pre-2025 uncommitted estimate prior to the commercial entry of 2025 combined-cycle and RE additions.
    - **MIMAROPA Off-Grid Isolation:** MIMAROPA off-grid systems (Palawan, Mindoro, Marinduque, Romblon) and Batanes host **544.0 MW** of dependable capacity (2025). These systems are electrically isolated and strictly excluded from interconnected spinning reserves.
    \"\"\")\n\n"""

# Perform replacement of Page 7 and Page 8
text_norm = text_norm[:p7_idx] + new_p7_p8_code + text_norm[p9_idx:]
print("Page 7 and 8 replaced successfully.")

# Validate syntax
try:
    compile(text_norm, "app.py", "exec")
    print("Syntax check PASSED!")
except SyntaxError as e:
    print(f"SYNTAX ERROR: {e}")
    exit(1)

# Write back to app.py with CRLF
with open(APP_PATH, "w", encoding="utf-8", newline="\r\n") as f:
    f.write(text_norm)
print("app.py saved successfully.")

# Mirror to src/app.py
shutil.copy2(APP_PATH, SRC_APP_PATH)
print("src/app.py mirrored successfully.")
