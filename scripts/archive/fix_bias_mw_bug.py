"""
scripts/fix_bias_mw_bug.py
Fixes missing Bias_MW column in forecasting leaderboard and makes column selection defensive.
"""

import os
import shutil

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_PATH = os.path.join(ROOT_DIR, "app.py")
SRC_APP_PATH = os.path.join(ROOT_DIR, "src", "app.py")

with open(APP_PATH, "r", encoding="utf-8") as f:
    text = f.read()

# Normalize CRLF
text_norm = text.replace("\r\n", "\n")

# 1. Update get_cached_demand_forecast
old_cache_func = """@st.cache_data(show_spinner=False)
def get_cached_demand_forecast(horizon_str: str, model_choice: str) -> Dict:
    return generate_demand_forecast(horizon_str=horizon_str, model_choice=model_choice)"""

new_cache_func = """@st.cache_data(show_spinner=False)
def get_cached_demand_forecast(horizon_str: str, model_choice: str) -> Dict:
    res = generate_demand_forecast(horizon_str=horizon_str, model_choice=model_choice)
    # Defense against stale cache objects lacking Bias_MW
    if "leaderboard_df" in res and isinstance(res["leaderboard_df"], pd.DataFrame):
        if "Bias_MW" not in res["leaderboard_df"].columns:
            res["leaderboard_df"]["Bias_MW"] = 0.0
    return res"""

if old_cache_func in text_norm:
    text_norm = text_norm.replace(old_cache_func, new_cache_func, 1)
    print("Updated get_cached_demand_forecast successfully.")
else:
    print("Warning: old_cache_func not found directly.")

# 2. Update KPI card bias handling
old_kpi = """    with k6:
        active_match = leaderboard[leaderboard["Model_Name"] == active_model_name]
        active_row = active_match.iloc[0] if not active_match.empty else leaderboard.iloc[0]
        bias_val = active_row.get("Bias_MW", 0.0)
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">Model Accuracy & Bias</div>
            <div class="kpi-value" style="color: #10B981;">{active_row['MAPE_Pct']:.2f}%</div>
            <div class="kpi-subtext">Bias: {bias_val:+,.0f} MW • {summary_kpi.get('total_energy_gwh', 0):,.0f} GWh</div>
        </div>
        \"\"\", unsafe_allow_html=True)"""

new_kpi = """    with k6:
        active_match = leaderboard[leaderboard["Model_Name"] == active_model_name]
        active_row = active_match.iloc[0] if not active_match.empty else leaderboard.iloc[0]
        bias_val = active_row.get("Bias_MW", 0.0)
        if pd.isna(bias_val) or not np.isfinite(bias_val):
            bias_val = 0.0
        st.markdown(f\"\"\"
        <div class="kpi-card">
            <div class="kpi-label">Model Accuracy & Bias</div>
            <div class="kpi-value" style="color: #10B981;">{active_row['MAPE_Pct']:.2f}%</div>
            <div class="kpi-subtext">Bias: {bias_val:+,.0f} MW • {summary_kpi.get('total_energy_gwh', 0):,.0f} GWh</div>
        </div>
        \"\"\", unsafe_allow_html=True)"""

if old_kpi in text_norm:
    text_norm = text_norm.replace(old_kpi, new_kpi, 1)
    print("Updated KPI card bias handling successfully.")

# 3. Update Leaderboard Table rendering in Tab 4
old_table = """            disp_lead = leaderboard[["Rank", "Model_Name", "MAE_MW", "RMSE_MW", "MAPE_Pct", "Bias_MW", "Improvement_Pct"]].copy()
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
            )"""

new_table = """            # Ensure Bias_MW exists in leaderboard, deriving from holdout residuals if missing
            lead_df = leaderboard.copy()
            if "Bias_MW" not in lead_df.columns:
                if "actual_vs_pred" in locals() and not actual_vs_pred.empty and "Residual_MW" in actual_vs_pred.columns:
                    # In KISLAP holdout, Residual = Actual - Predicted, so Bias = Predicted - Actual = -Residual
                    lead_df["Bias_MW"] = round(-float(actual_vs_pred["Residual_MW"].mean()), 1)
                else:
                    lead_df["Bias_MW"] = 0.0

            # Safe column selection with transparent handling
            expected_cols = ["Rank", "Model_Name", "MAE_MW", "RMSE_MW", "MAPE_Pct", "Bias_MW", "Improvement_Pct"]
            available_cols = [c for c in expected_cols if c in lead_df.columns]
            disp_lead = lead_df[available_cols].copy()

            # Dynamic rename mapping for available columns
            rename_map = {
                "MAE_MW": "MAE (MW)",
                "RMSE_MW": "RMSE (MW)",
                "MAPE_Pct": "MAPE (%)",
                "Bias_MW": "Bias (MW)",
                "Improvement_Pct": "Improvement (%)"
            }
            disp_lead = disp_lead.rename(columns={k: v for k, v in rename_map.items() if k in disp_lead.columns})

            # Dynamic style formatting for available columns
            fmt_dict = {}
            if "MAE (MW)" in disp_lead.columns:
                fmt_dict["MAE (MW)"] = "{:,.1f}"
            if "RMSE (MW)" in disp_lead.columns:
                fmt_dict["RMSE (MW)"] = "{:,.1f}"
            if "MAPE (%)" in disp_lead.columns:
                fmt_dict["MAPE (%)"] = "{:.2f}%"
            if "Bias (MW)" in disp_lead.columns:
                fmt_dict["Bias (MW)"] = "{:+,.1f}"
            if "Improvement (%)" in disp_lead.columns:
                fmt_dict["Improvement (%)"] = "{:+.1f}%"

            styled_lead = disp_lead.style.format(fmt_dict)
            if "Rank" in disp_lead.columns:
                styled_lead = styled_lead.map(
                    lambda val: "color: #10B981; font-weight: bold;" if val == 1 else "",
                    subset=["Rank"]
                )

            st.dataframe(
                styled_lead,
                use_container_width=True,
                hide_index=True
            )"""

if old_table in text_norm:
    text_norm = text_norm.replace(old_table, new_table, 1)
    print("Updated leaderboard table rendering successfully.")
else:
    print("ERROR: old_table block not found in text_norm!")
    exit(1)

# Syntax verification
compile(text_norm, "app.py", "exec")
print("Syntax check PASSED!")

with open(APP_PATH, "w", encoding="utf-8", newline="\r\n") as f:
    f.write(text_norm)
print("app.py written successfully.")

shutil.copy2(APP_PATH, SRC_APP_PATH)
print("src/app.py mirrored successfully.")
