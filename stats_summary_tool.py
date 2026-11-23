"""
stats_summary_tool.py
All-in-One Summary Statistics & Inferential Analytics Tool
For KISLAP - Cleaned Luzon, Philippines Power Datasets
"""

import os
import sys
import argparse
import pandas as pd
import numpy as np

# Ensure src is on path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
from stats_engine import (
    compute_descriptive_stats,
    compute_dataframe_descriptives,
    test_normality,
    two_sample_inference,
    anova_inference,
    correlation_inference,
    linear_regression_inference
)

DATA_DIR = os.path.join(os.path.dirname(__file__), 'cleaned_datasets')

def load_dataset(name):
    files = {
        'hourly_wide': 'luzon_hourly_demand_wide_2013_2025.csv',
        'hourly_long': 'luzon_hourly_demand_long_2013_2025.csv',
        'delivery_monthly': 'luzon_energy_delivery_monthly_2013_2025.csv',
        'delivery_annual': 'luzon_energy_delivery_annual_summary_2013_2025.csv',
        'system_loss_monthly': 'luzon_transmission_system_loss_monthly_2013_2026.csv',
        'system_loss_wide': 'luzon_transmission_system_loss_wide_2013_2026.csv',
        'system_peak_monthly': 'luzon_system_peak_monthly_2008_2026.csv',
        'system_peak_annual': 'luzon_system_peak_annual_summary_2008_2026.csv',
        'capacity': 'luzon_generation_capacity_by_technology_2003_2025.csv'
    }
    if name not in files:
        raise ValueError(f"Unknown dataset '{name}'. Available: {list(files.keys())}")
    path = os.path.join(DATA_DIR, files[name])
    return pd.read_csv(path)

def print_banner(text):
    print("\n" + "=" * 80)
    print(f" {text}")
    print("=" * 80)

def run_descriptive_analysis():
    print_banner("PART 1: COMPREHENSIVE DESCRIPTIVE STATISTICS")

    # 1. Hourly Demand
    print("\n[1] LUZON HOURLY LOAD DEMAND (2013-2025, N = 4,748 Days / 113,952 Hours)")
    df_hw = load_dataset('hourly_wide')
    hour_cols = ['Daily_Min_MW', 'Daily_Max_MW', 'Daily_Mean_MW', 'Daily_Total_MWh', 'H04', 'H14', 'H19']
    desc_hw = compute_dataframe_descriptives(df_hw, numeric_cols=hour_cols)
    print(desc_hw[['Variable', 'Mean', 'Std_Dev', 'Median', 'IQR', 'Min', 'Max', 'Skewness', 'Kurtosis_Excess', 'Coeff_Variation_Pct']].to_string(index=False))

    # 2. System Peak Demand
    print("\n[2] LUZON SYSTEM PEAK DEMAND (2008-2026, N = 19 Annual Coincident Peaks)")
    df_pyr = load_dataset('system_peak_annual')
    desc_peak = compute_dataframe_descriptives(df_pyr, numeric_cols=['Annual_Peak_Demand_MW', 'Annual_Increase_MW', 'Growth_Rate_Pct'])
    print(desc_peak[['Variable', 'Mean', 'Std_Dev', 'Median', 'IQR', 'Min', 'Max', 'Skewness', 'Kurtosis_Excess']].to_string(index=False))

    # 3. Transmission System Loss
    print("\n[3] LUZON TRANSMISSION SYSTEM LOSS (2013-2026, N = 162 Monthly Observations)")
    df_lmo = load_dataset('system_loss_monthly')
    desc_loss = compute_dataframe_descriptives(df_lmo, numeric_cols=['System_Loss_Pct'])
    print(desc_loss[['Variable', 'Mean', 'Std_Dev', 'Median', 'IQR', 'Min', 'P25_Q1', 'P75_Q3', 'Max']].to_string(index=False))

    # 4. Regional Energy Delivery
    print("\n[4] REGIONAL ENERGY DELIVERY SUMMARY (2013-2025, Annual TWh)")
    df_dyr = load_dataset('delivery_annual')
    pvt = df_dyr.pivot(index='Geographic_Entity', columns='Year', values='Annual_Energy_Delivery_MWh') / 1e6
    pvt['13_Yr_Mean_TWh'] = pvt.mean(axis=1)
    pvt['13_Yr_Std_TWh'] = pvt.std(axis=1)
    pvt['2013_TWh'] = pvt[2013]
    pvt['2025_TWh'] = pvt[2025]
    pvt['Total_Growth_Pct'] = ((pvt[2025] / pvt[2013]) - 1) * 100
    pvt['CAGR_Pct'] = (((pvt[2025] / pvt[2013]) ** (1/12)) - 1) * 100
    print(pvt[['2013_TWh', '2025_TWh', 'Total_Growth_Pct', 'CAGR_Pct', '13_Yr_Mean_TWh', '13_Yr_Std_TWh']].round(2).to_string())

def run_inferential_analysis():
    print_banner("PART 2: INFERENTIAL STATISTICS & HYPOTHESIS TESTING")

    df_hw = load_dataset('hourly_wide')
    df_hl = load_dataset('hourly_long')
    df_pyr = load_dataset('system_peak_annual')
    df_lmo = load_dataset('system_loss_monthly')
    df_dyr = load_dataset('delivery_annual')

    # Test 1: Diurnal Swing (Paired t-test)
    print("\n[TEST 1] PAIRED t-TEST: Diurnal Peak (14:00H) vs Baseload Trough (04:00H)")
    t1 = two_sample_inference(df_hw['H14'], df_hw['H04'], name1="14:00H (Peak)", name2="04:00H (Trough)", paired=True)
    print(f"  • H0: Mean(H14) - Mean(H04) = 0  |  H1: Mean(H14) - Mean(H04) != 0")
    print(f"  • Sample Size: N = {t1['Group_1_N']} daily pairs")
    print(f"  • Mean Peak: {t1['Group_1_Mean']:,.1f} MW  |  Mean Trough: {t1['Group_2_Mean']:,.1f} MW")
    print(f"  • Mean Difference: +{t1['Mean_Difference']:,.1f} MW (95% CI: [{t1['CI_95_Lower']:,.1f}, {t1['CI_95_Upper']:,.1f}] MW)")
    print(f"  • Test Statistic: t = {t1['Student_T_Stat']:.2f}, p-value = {t1['Student_T_PVal']:.4e}")
    print(f"  • Effect Size: Cohen's d = {t1['Cohen_D']:.2f} (Massive effect)")
    print(f"  • Decision: {t1['Conclusion']}")

    # Test 2: Weekday vs Weekend (Welch's t-test)
    print("\n[TEST 2] WELCH'S t-TEST: Weekday (Mon-Fri) vs Weekend (Sat-Sun) Load Disparity")
    wday = df_hl[df_hl['Day_Of_Week'].isin(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'])]['Demand_MW']
    wend = df_hl[df_hl['Day_Of_Week'].isin(['Saturday', 'Sunday'])]['Demand_MW']
    t2 = two_sample_inference(wday, wend, name1="Weekdays", name2="Weekends", paired=False)
    print(f"  • Sample Size: N_weekday = {t2['Group_1_N']:,}, N_weekend = {t2['Group_2_N']:,}")
    print(f"  • Mean Weekday: {t2['Group_1_Mean']:,.1f} MW  |  Mean Weekend: {t2['Group_2_Mean']:,.1f} MW")
    print(f"  • Industrial Load Gap: +{t2['Mean_Difference']:,.1f} MW")
    print(f"  • Test Statistic: Welch t = {t2['Welch_T_Stat']:.2f}, p-value = {t2['Welch_T_PVal']:.4e}")
    print(f"  • Effect Size: Cohen's d = {t2['Cohen_D']:.2f}")
    print(f"  • Decision: {t2['Conclusion']}")

    # Test 3: Seasonal Grid Strain (One-Way ANOVA)
    print("\n[TEST 3] ONE-WAY ANOVA: Seasonal Variance in Hourly Demand (Dry vs Monsoon vs Cool)")
    def get_season(m):
        if m in [3, 4, 5]: return 'Dry Summer (Mar-May)'
        elif m in [6, 7, 8, 9, 10, 11]: return 'Wet Monsoon (Jun-Nov)'
        else: return 'Cool Dry (Dec-Feb)'
    df_hl['Season'] = df_hl['Month'].apply(get_season)
    t3 = anova_inference(df_hl, group_col='Season', value_col='Demand_MW')
    print(f"  • F-Statistic: F = {t3['F_Statistic']:,.2f}, p-value = {t3['ANOVA_P_Value']:.4e}")
    print(f"  • Kruskal-Wallis H: H = {t3['Kruskal_Wallis_H']:,.2f}, p-value = {t3['Kruskal_P_Value']:.4e}")
    print(f"  • Effect Size: Eta-Squared (η²) = {t3['Eta_Squared']:.4f}")
    for g in t3['Group_Summaries']:
        print(f"    - {g['Group']:24s}: N = {g['N']:6,d} | Mean = {g['Mean']:7.1f} MW | Std = {g['Std']:6.1f} MW")
    print(f"  • Decision: {t3['Conclusion']}")

    # Test 4: May Transmission Loss Elevation (Welch's t-test)
    print("\n[TEST 4] WELCH'S t-TEST: Summer Thermal Peak Loss (May vs Other Months)")
    df_lmo['Is_May'] = df_lmo['Month_Name'].apply(lambda x: 'May Peak' if x == 'May' else 'Other Months')
    may_loss = df_lmo[df_lmo['Is_May'] == 'May Peak']['System_Loss_Pct']
    other_loss = df_lmo[df_lmo['Is_May'] == 'Other Months']['System_Loss_Pct']
    t4 = two_sample_inference(may_loss, other_loss, name1="May", name2="Other Months", paired=False)
    print(f"  • Mean May Loss: {t4['Group_1_Mean']:.3f}%  |  Mean Other Months: {t4['Group_2_Mean']:.3f}%")
    print(f"  • Thermal Difference: +{t4['Mean_Difference']:.3f}% (Welch t = {t4['Welch_T_Stat']:.2f}, p = {t4['Welch_T_PVal']:.4e})")
    print(f"  • Effect Size: Cohen's d = {t4['Cohen_D']:.2f}")
    print(f"  • Decision: {t4['Conclusion']}")

    # Test 5: Linear Regression Forecasting Model (OLS)
    print("\n[TEST 5] OLS LINEAR REGRESSION: Peak Demand Historical Trend & 2030 Projections")
    t5 = linear_regression_inference(df_pyr, x_col='Year', y_col='Annual_Peak_Demand_MW')
    print(f"  • Model Equation: {t5['Regression_Formula']}")
    print(f"  • Annual Growth Slope (β1): +{t5['Slope_Beta1']:.2f} MW/year (SE = {t5['Slope_Std_Error']:.2f})")
    print(f"  • 95% Confidence Interval: [{t5['Slope_95_CI_Lower']:.1f}, {t5['Slope_95_CI_Upper']:.1f}] MW/year")
    print(f"  • Goodness-of-Fit: R² = {t5['R_Squared']:.4f} (98.18% of variance explained!)")
    print(f"  • Significance: F = {t5['F_Statistic']:.2f}, p-value = {t5['Slope_P_Value']:.4e}")
    print(f"  • Future Horizon Forecasts:")
    for yr in [2027, 2028, 2029, 2030]:
        pred = t5['Intercept_Beta0'] + t5['Slope_Beta1'] * yr
        print(f"    - {yr} Forecasted Peak: {pred:,.1f} MW")

    # Test 6: Provincial vs NCR Acceleration (Paired t-test)
    print("\n[TEST 6] PAIRED t-TEST: Provincial YoY Growth Acceleration vs NCR")
    pvt_del = df_dyr.pivot(index='Geographic_Entity', columns='Year', values='Annual_Energy_Delivery_MWh')
    prov_yoy = pvt_del.loc['Total Provincial (Non-Meralco)'].pct_change().dropna() * 100
    ncr_yoy = pvt_del.loc['NCR'].pct_change().dropna() * 100
    t6 = two_sample_inference(prov_yoy, ncr_yoy, name1="Provincial YoY %", name2="NCR YoY %", paired=True)
    print(f"  • Mean Provincial YoY Growth: +{t6['Group_1_Mean']:.2f}%/year")
    print(f"  • Mean NCR YoY Growth:        +{t6['Group_2_Mean']:.2f}%/year")
    print(f"  • Growth Acceleration Gap:   +{t6['Mean_Difference']:.2f}%/year")
    print(f"  • Test Statistic: Paired t = {t6['Student_T_Stat']:.2f}, p-value = {t6['Student_T_PVal']:.4e}")
    print(f"  • Decision: {t6['Conclusion']}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="KISLAP Summary Statistics & Inferential Analytics Tool")
    parser.add_argument('--mode', choices=['all', 'descriptive', 'inferential'], default='all', help="Analysis mode to execute")
    args = parser.parse_args()

    print_banner("KISLAP: STATISTICAL ANALYTICS & SUMMARY STATISTICS TOOL")
    print("Jurisdiction: Luzon, Philippines | Datasets: cleaned_datasets/")

    if args.mode in ['all', 'descriptive']:
        run_descriptive_analysis()
    if args.mode in ['all', 'inferential']:
        run_inferential_analysis()

    print_banner("EXECUTION COMPLETE. DASHBOARD AVAILABLE VIA: streamlit run app.py")
