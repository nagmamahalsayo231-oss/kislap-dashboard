"""
src/run_analytics.py
Automated Analytics & Hypothesis Testing Runner
Processes cleaned datasets in cleaned_datasets/ and outputs full statistical reports
"""

import os
import sys
import json
import pandas as pd
import numpy as np

# Add src to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from stats_engine import (
    compute_dataframe_descriptives,
    compute_descriptive_stats,
    test_normality,
    two_sample_inference,
    anova_inference,
    correlation_inference,
    linear_regression_inference
)

REPORTS_DIR = 'statistical_reports'
os.makedirs(REPORTS_DIR, exist_ok=True)

print("=" * 80)
print("RUNNING STATISTICAL ANALYTICS SUITE ON CLEANED LUZON DATASETS")
print("=" * 80)

# ==============================================================================
# 1. LOAD CLEANED DATASETS
# ==============================================================================
hourly_wide_path = 'cleaned_datasets/luzon_hourly_demand_wide_2013_2025.csv'
hourly_long_path = 'cleaned_datasets/luzon_hourly_demand_long_2013_2025.csv'
delivery_mo_path = 'cleaned_datasets/luzon_energy_delivery_monthly_2013_2025.csv'
delivery_yr_path = 'cleaned_datasets/luzon_energy_delivery_annual_summary_2013_2025.csv'
loss_mo_path = 'cleaned_datasets/luzon_transmission_system_loss_monthly_2013_2026.csv'
loss_wide_path = 'cleaned_datasets/luzon_transmission_system_loss_wide_2013_2026.csv'
peak_mo_path = 'cleaned_datasets/luzon_system_peak_monthly_2008_2026.csv'
peak_yr_path = 'cleaned_datasets/luzon_system_peak_annual_summary_2008_2026.csv'
capacity_path = 'cleaned_datasets/luzon_generation_capacity_by_technology_2003_2025.csv'

df_hw = pd.read_csv(hourly_wide_path)
df_hl = pd.read_csv(hourly_long_path)
df_dmo = pd.read_csv(delivery_mo_path)
df_dyr = pd.read_csv(delivery_yr_path)
df_lmo = pd.read_csv(loss_mo_path)
df_lwide = pd.read_csv(loss_wide_path)
df_pmo = pd.read_csv(peak_mo_path)
df_pyr = pd.read_csv(peak_yr_path)
df_cap = pd.read_csv(capacity_path)

print(f"Loaded all 9 cleaned datasets successfully.")

# ==============================================================================
# 2. DESCRIPTIVE STATISTICS
# ==============================================================================
print("\n--- [PART 1] GENERATING DESCRIPTIVE STATISTICS ---")

# 2.1 Hourly Demand Descriptives
hour_metrics = [f'H{i:02d}' for i in range(1, 25)] + ['Daily_Min_MW', 'Daily_Max_MW', 'Daily_Mean_MW', 'Daily_Total_MWh']
desc_hourly = compute_dataframe_descriptives(df_hw, numeric_cols=hour_metrics)
desc_hourly_file = os.path.join(REPORTS_DIR, 'descriptive_hourly_demand_2013_2025.csv')
desc_hourly.to_csv(desc_hourly_file, index=False)
print(f"Saved: {desc_hourly_file}")

# 2.2 System Loss Descriptives
desc_loss = compute_dataframe_descriptives(df_lmo, numeric_cols=['System_Loss_Pct'])
desc_loss_file = os.path.join(REPORTS_DIR, 'descriptive_system_loss_2013_2026.csv')
desc_loss.to_csv(desc_loss_file, index=False)
print(f"Saved: {desc_loss_file}")

# 2.3 System Peak Descriptives
desc_peak = compute_dataframe_descriptives(df_pyr, numeric_cols=['Annual_Peak_Demand_MW', 'Annual_Increase_MW', 'Growth_Rate_Pct'])
desc_peak_file = os.path.join(REPORTS_DIR, 'descriptive_system_peak_2008_2026.csv')
desc_peak.to_csv(desc_peak_file, index=False)
print(f"Saved: {desc_peak_file}")

# 2.4 Energy Delivery by Region Descriptives
desc_delivery = []
for entity, grp in df_dmo.groupby('Geographic_Entity'):
    d_stat = compute_descriptive_stats(grp['Energy_Delivery_MWh'], name=entity)
    desc_delivery.append(d_stat)
df_desc_delivery = pd.DataFrame(desc_delivery)
desc_delivery_file = os.path.join(REPORTS_DIR, 'descriptive_energy_delivery_by_region.csv')
df_desc_delivery.to_csv(desc_delivery_file, index=False)
print(f"Saved: {desc_delivery_file}")

# 2.5 Generation Capacity Descriptives
desc_cap = []
for tech, grp in df_cap.groupby('Technology'):
    d_stat = compute_descriptive_stats(grp['Capacity_MW'], name=tech)
    desc_cap.append(d_stat)
df_desc_cap = pd.DataFrame(desc_cap)
desc_cap_file = os.path.join(REPORTS_DIR, 'descriptive_generation_capacity_by_tech.csv')
df_desc_cap.to_csv(desc_cap_file, index=False)
print(f"Saved: {desc_cap_file}")

# ==============================================================================
# 3. INFERENTIAL STATISTICS & HYPOTHESIS TESTING
# ==============================================================================
print("\n--- [PART 2] EXECUTING INFERENTIAL HYPOTHESIS TESTS ---")
inferential_results = []

# --- HYPOTHESIS 1: DIURNAL SWING (Peak Hour 14:00 vs Trough Hour 04:00) ---
# H0: Mean demand at 14:00H equals mean demand at 04:00H
# H1: Mean demand at 14:00H is significantly greater than 04:00H
h1_test = two_sample_inference(
    df_hw['H14'], df_hw['H04'],
    name1='Hour 14 (14:00H Afternoon Peak)',
    name2='Hour 04 (04:00H Baseload Trough)',
    paired=True
)
h1_test['Hypothesis_ID'] = 'HYP-01'
h1_test['Hypothesis_Description'] = 'Diurnal Peak (14:00H) vs Baseload Trough (04:00H)'
inferential_results.append(h1_test)
print(f"  [HYP-01] Peak vs Trough: t = {h1_test['Student_T_Stat']}, p = {h1_test['Student_T_PVal']:.4e}, Cohen's d = {h1_test['Cohen_D']}")

# --- HYPOTHESIS 2: DAY-OF-WEEK EFFECT (Weekdays vs Weekends) ---
# H0: Average daily load on Weekdays (Mon-Fri) equals Weekends (Sat-Sun)
# H1: Weekday load is significantly higher than Weekend load
weekday_mask = df_hl['Day_Of_Week'].isin(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'])
weekend_mask = df_hl['Day_Of_Week'].isin(['Saturday', 'Sunday'])

s_weekday = df_hl[weekday_mask]['Demand_MW']
s_weekend = df_hl[weekend_mask]['Demand_MW']

h2_test = two_sample_inference(
    s_weekday, s_weekend,
    name1='Weekdays (Mon-Fri)',
    name2='Weekends (Sat-Sun)',
    paired=False
)
h2_test['Hypothesis_ID'] = 'HYP-02'
h2_test['Hypothesis_Description'] = 'Weekday vs Weekend Load Disparity'
inferential_results.append(h2_test)
print(f"  [HYP-02] Weekday vs Weekend: Welch t = {h2_test['Welch_T_Stat']}, p = {h2_test['Welch_T_PVal']:.4e}, Cohen's d = {h2_test['Cohen_D']}")

# --- HYPOTHESIS 3: SEASONAL VARIATION (Dry Summer vs Wet Monsoon vs Cool Dry) ---
# Seasons in the Philippines:
# Dry Summer: March - May
# Wet Monsoon: June - November
# Cool Dry: December - February
def assign_season(month):
    if month in [3, 4, 5]:
        return 'Dry Summer (Mar-May)'
    elif month in [6, 7, 8, 9, 10, 11]:
        return 'Wet Monsoon (Jun-Nov)'
    else:
        return 'Cool Dry (Dec-Feb)'

df_hl['Season'] = df_hl['Month'].apply(assign_season)
h3_anova = anova_inference(df_hl, group_col='Season', value_col='Demand_MW')
print(f"  [HYP-03] Seasonal Variation (ANOVA): F = {h3_anova['F_Statistic']}, p = {h3_anova['ANOVA_P_Value']:.4e}, Eta-Sq = {h3_anova['Eta_Squared']}")

# --- HYPOTHESIS 4: TRANSMISSION LOSS SUMMER ELEVATION ---
# H0: Transmission loss in May equals average of other months
# H1: Transmission loss in May is significantly higher due to peak ambient temperature and line loading
df_lmo['Is_May'] = df_lmo['Month_Name'].apply(lambda x: 'May (Summer Peak)' if x == 'May' else 'Other Months')
h4_test = two_sample_inference(
    df_lmo[df_lmo['Is_May'] == 'May (Summer Peak)']['System_Loss_Pct'],
    df_lmo[df_lmo['Is_May'] == 'Other Months']['System_Loss_Pct'],
    name1='May (Summer Peak)',
    name2='Other Months (Jan-Apr, Jun-Dec)',
    paired=False
)
h4_test['Hypothesis_ID'] = 'HYP-04'
h4_test['Hypothesis_Description'] = 'May Summer Transmission Loss Elevation'
inferential_results.append(h4_test)
print(f"  [HYP-04] May Loss vs Other: Welch t = {h4_test['Welch_T_Stat']}, p = {h4_test['Welch_T_PVal']:.4e}, Cohen's d = {h4_test['Cohen_D']}")

# --- HYPOTHESIS 5: LONG-TERM LINEAR REGRESSION OF PEAK DEMAND ---
# Model: Peak_Demand_MW = Beta0 + Beta1 * Year + epsilon
h5_reg = linear_regression_inference(df_pyr, x_col='Year', y_col='Annual_Peak_Demand_MW')
print(f"  [HYP-05] Linear Trend: Slope = {h5_reg['Slope_Beta1']} MW/yr, R² = {h5_reg['R_Squared']}, p = {h5_reg['Slope_P_Value']:.4e}")

# Extrapolate forecasts for 2027-2030 based on model
forecasts = []
for yr in [2027, 2028, 2029, 2030]:
    pred_val = h5_reg['Intercept_Beta0'] + h5_reg['Slope_Beta1'] * yr
    forecasts.append({'Year': yr, 'Forecasted_Peak_MW': round(pred_val, 1)})
df_forecast = pd.DataFrame(forecasts)
print(f"  Forecast Projections: 2027: {forecasts[0]['Forecasted_Peak_MW']} MW | 2030: {forecasts[3]['Forecasted_Peak_MW']} MW")

# --- HYPOTHESIS 6: REGIONAL GROWTH DISPARITY (PROVINCIAL VS NCR) ---
# Check YoY growth percentages
pvt_delivery = df_dyr.pivot(index='Geographic_Entity', columns='Year', values='Annual_Energy_Delivery_MWh')
ncr_yoy = pvt_delivery.loc['NCR'].pct_change().dropna() * 100
prov_yoy = pvt_delivery.loc['Total Provincial (Non-Meralco)'].pct_change().dropna() * 100

h6_test = two_sample_inference(
    prov_yoy, ncr_yoy,
    name1='Provincial YoY Growth Rate (%)',
    name2='NCR YoY Growth Rate (%)',
    paired=True
)
h6_test['Hypothesis_ID'] = 'HYP-06'
h6_test['Hypothesis_Description'] = 'Provincial vs NCR Growth Rate Acceleration'
inferential_results.append(h6_test)
print(f"  [HYP-06] Provincial vs NCR Growth: Paired t = {h6_test['Student_T_Stat']}, p = {h6_test['Student_T_PVal']:.4e}")

# Save inferential results
df_inferential = pd.DataFrame(inferential_results)
inf_file = os.path.join(REPORTS_DIR, 'inferential_hypothesis_tests.csv')
df_inferential.to_csv(inf_file, index=False)
print(f"Saved: {inf_file}")

# Save ANOVA summary
df_anova = pd.DataFrame([h3_anova])
anova_file = os.path.join(REPORTS_DIR, 'anova_seasonal_demand.csv')
df_anova.to_csv(anova_file, index=False)

# Save Regression summary
df_reg = pd.DataFrame([h5_reg])
reg_file = os.path.join(REPORTS_DIR, 'regression_peak_demand_model.csv')
df_reg.to_csv(reg_file, index=False)

# Save Forecasts
forecast_file = os.path.join(REPORTS_DIR, 'forecast_peak_demand_2027_2030.csv')
df_forecast.to_csv(forecast_file, index=False)

print("\n" + "=" * 80)
print("ALL STATISTICAL AUDITS COMPLETED AND SAVED TO statistical_reports/")
print("=" * 80)
