"""
src/stats_engine.py
Statistical Analytics Engine for Power Sector & Time-Series Data
Supports Comprehensive Descriptive and Inferential Statistics
"""

import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.formula.api import ols


def compute_descriptive_stats(series, name=None):
    """
    Computes full descriptive statistics for a numeric series.
    Measures of central tendency, dispersion, shape, and quantiles.
    """
    clean_s = pd.to_numeric(series, errors='coerce').dropna()
    col_name = name or (clean_s.name if hasattr(clean_s, 'name') else 'Variable')
    
    n = len(clean_s)
    if n == 0:
        return {'Variable': col_name, 'Count': 0, 'Null_Count': len(series)}

    mean_val = float(clean_s.mean())
    std_val = float(clean_s.std(ddof=1)) if n > 1 else 0.0
    var_val = float(clean_s.var(ddof=1)) if n > 1 else 0.0
    sem_val = float(clean_s.sem()) if n > 1 else 0.0
    median_val = float(clean_s.median())
    
    # Quantiles
    q01 = float(clean_s.quantile(0.01))
    q05 = float(clean_s.quantile(0.05))
    q10 = float(clean_s.quantile(0.10))
    q25 = float(clean_s.quantile(0.25))
    q75 = float(clean_s.quantile(0.75))
    q90 = float(clean_s.quantile(0.90))
    q95 = float(clean_s.quantile(0.95))
    q99 = float(clean_s.quantile(0.99))
    
    min_val = float(clean_s.min())
    max_val = float(clean_s.max())
    range_val = max_val - min_val
    iqr_val = q75 - q25
    
    # Shape
    skew_val = float(stats.skew(clean_s, bias=False)) if n > 2 else np.nan
    kurt_val = float(stats.kurtosis(clean_s, bias=False, fisher=True)) if n > 3 else np.nan
    
    # Coefficients
    cv_val = (std_val / mean_val * 100.0) if mean_val != 0 else np.nan
    mad_val = float(np.mean(np.abs(clean_s - mean_val)))
    
    # Outliers (Tukey's IQR method)
    lower_bound = q25 - 1.5 * iqr_val
    upper_bound = q75 + 1.5 * iqr_val
    outliers_count = int(((clean_s < lower_bound) | (clean_s > upper_bound)).sum())
    
    return {
        'Variable': col_name,
        'Count': n,
        'Null_Count': int(series.isnull().sum()),
        'Mean': round(mean_val, 4),
        'Std_Dev': round(std_val, 4),
        'Std_Error': round(sem_val, 4),
        'Variance': round(var_val, 4),
        'Median': round(median_val, 4),
        'Min': round(min_val, 4),
        'P05': round(q05, 4),
        'P25_Q1': round(q25, 4),
        'P75_Q3': round(q75, 4),
        'P95': round(q95, 4),
        'Max': round(max_val, 4),
        'Range': round(range_val, 4),
        'IQR': round(iqr_val, 4),
        'Skewness': round(skew_val, 4) if not np.isnan(skew_val) else np.nan,
        'Kurtosis_Excess': round(kurt_val, 4) if not np.isnan(kurt_val) else np.nan,
        'Coeff_Variation_Pct': round(cv_val, 2) if not np.isnan(cv_val) else np.nan,
        'Mean_Abs_Dev': round(mad_val, 4),
        'Outliers_Count_IQR': outliers_count
    }


def compute_dataframe_descriptives(df, numeric_cols=None):
    """
    Computes comprehensive descriptive stats across all specified numeric columns in a DataFrame.
    """
    if numeric_cols is None:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    results = []
    for col in numeric_cols:
        results.append(compute_descriptive_stats(df[col], name=col))
    
    return pd.DataFrame(results)


def test_normality(series, alpha=0.05):
    """
    Tests whether a sample comes from a normal distribution.
    Uses D'Agostino's K^2 test (suitable for larger N) or Shapiro-Wilk (N <= 5000).
    """
    clean_s = pd.to_numeric(series, errors='coerce').dropna()
    n = len(clean_s)
    if n < 8:
        return {'Test': 'Sample size too small (< 8)', 'Stat': np.nan, 'P_Value': np.nan, 'Is_Normal': False}
    
    if n <= 5000:
        stat, p_val = stats.shapiro(clean_s)
        test_name = 'Shapiro-Wilk'
    else:
        stat, p_val = stats.normaltest(clean_s)
        test_name = "D'Agostino K-Squared"
        
    is_normal = bool(p_val > alpha)
    return {
        'Test_Name': test_name,
        'Sample_Size': n,
        'Statistic': round(float(stat), 4),
        'P_Value': float(p_val),
        'Alpha': alpha,
        'Is_Normal': is_normal,
        'Interpretation': f"Fail to reject H0: Normal distribution (p = {p_val:.4e} > {alpha})" if is_normal else f"Reject H0: Non-normal distribution (p = {p_val:.4e} <= {alpha})"
    }


def two_sample_inference(sample1, sample2, name1='Group 1', name2='Group 2', paired=False, alpha=0.05):
    """
    Performs comprehensive parametric and non-parametric two-sample hypothesis testing.
    Includes Student's t, Welch's t, Mann-Whitney U / Wilcoxon, effect size (Cohen's d).
    """
    s1 = pd.to_numeric(sample1, errors='coerce').dropna()
    s2 = pd.to_numeric(sample2, errors='coerce').dropna()
    
    n1, n2 = len(s1), len(s2)
    m1, m2 = float(s1.mean()), float(s2.mean())
    std1, std2 = float(s1.std(ddof=1)), float(s2.std(ddof=1))
    diff = m1 - m2
    
    if paired:
        # Paired t-test
        min_n = min(n1, n2)
        s1_paired = s1.iloc[:min_n]
        s2_paired = s2.iloc[:min_n]
        t_stat, t_pval = stats.ttest_rel(s1_paired, s2_paired)
        wilc_stat, wilc_pval = stats.wilcoxon(s1_paired, s2_paired)
        welch_stat, welch_pval = t_stat, t_pval
        levene_stat, levene_pval = np.nan, np.nan
        
        # Cohen's d for paired
        diff_series = s1_paired - s2_paired
        cohen_d = float(diff_series.mean() / diff_series.std(ddof=1)) if diff_series.std(ddof=1) != 0 else 0.0
        test_type = 'Paired (Dependent) Test'
    else:
        # Independent samples
        # Equal variances t-test
        t_stat, t_pval = stats.ttest_ind(s1, s2, equal_var=True)
        # Welch's unequal variances t-test
        welch_stat, welch_pval = stats.ttest_ind(s1, s2, equal_var=False)
        # Levene's test for variance equality
        levene_stat, levene_pval = stats.levene(s1, s2)
        # Mann-Whitney U non-parametric test
        u_stat, wilc_pval = stats.mannwhitneyu(s1, s2, alternative='two-sided')
        wilc_stat = u_stat
        
        # Pooled Cohen's d
        pooled_std = np.sqrt(((n1 - 1) * std1**2 + (n2 - 1) * std2**2) / (n1 + n2 - 2)) if (n1 + n2 > 2) else 1.0
        cohen_d = float(diff / pooled_std) if pooled_std != 0 else 0.0
        test_type = 'Independent Two-Sample Test'
        
    significant = bool(welch_pval < alpha)
    
    # 95% Confidence Interval for difference
    se_diff = np.sqrt((std1**2 / n1) + (std2**2 / n2)) if not paired else float(diff_series.std(ddof=1) / np.sqrt(min_n))
    df_welch = ((std1**2 / n1 + std2**2 / n2)**2) / ((std1**2 / n1)**2 / (n1 - 1) + (std2**2 / n2)**2 / (n2 - 1)) if not paired and (std1 > 0 and std2 > 0) else max(n1 - 1, 1)
    t_crit = stats.t.ppf(1 - alpha / 2, df_welch)
    ci_lower = diff - t_crit * se_diff
    ci_upper = diff + t_crit * se_diff
    
    return {
        'Test_Type': test_type,
        'Group_1_Name': name1,
        'Group_1_N': n1,
        'Group_1_Mean': round(m1, 4),
        'Group_1_Std': round(std1, 4),
        'Group_2_Name': name2,
        'Group_2_N': n2,
        'Group_2_Mean': round(m2, 4),
        'Group_2_Std': round(std2, 4),
        'Mean_Difference': round(diff, 4),
        'CI_95_Lower': round(ci_lower, 4),
        'CI_95_Upper': round(ci_upper, 4),
        'Student_T_Stat': round(float(t_stat), 4),
        'Student_T_PVal': float(t_pval),
        'Welch_T_Stat': round(float(welch_stat), 4),
        'Welch_T_PVal': float(welch_pval),
        'Levene_Variance_PVal': round(float(levene_pval), 6) if not np.isnan(levene_pval) else np.nan,
        'NonParametric_Stat': round(float(wilc_stat), 4),
        'NonParametric_PVal': float(wilc_pval),
        'Cohen_D': round(cohen_d, 4),
        'Is_Significant': significant,
        'Conclusion': f"Reject H0: Statistically significant difference between {name1} and {name2} (p = {welch_pval:.4e} < {alpha})" if significant else f"Fail to reject H0: No statistically significant difference (p = {welch_pval:.4e} >= {alpha})"
    }


def anova_inference(df, group_col, value_col, alpha=0.05):
    """
    Performs One-Way ANOVA and Kruskal-Wallis test across multiple groups.
    Computes effect size (Eta-squared).
    """
    clean_df = df[[group_col, value_col]].dropna()
    clean_df[value_col] = pd.to_numeric(clean_df[value_col], errors='coerce')
    clean_df = clean_df.dropna()
    
    groups = clean_df.groupby(group_col)
    group_arrays = [group[value_col].values for _, group in groups]
    group_names = list(groups.groups.keys())
    
    if len(group_arrays) < 2:
        return {'Error': 'Need at least 2 groups for ANOVA'}
    
    # One-way ANOVA
    f_stat, p_val = stats.f_oneway(*group_arrays)
    # Kruskal-Wallis non-parametric test
    kw_stat, kw_pval = stats.kruskal(*group_arrays)
    
    # Eta-squared effect size
    grand_mean = clean_df[value_col].mean()
    ss_between = sum(len(g) * (g.mean() - grand_mean)**2 for g in group_arrays)
    ss_total = sum((clean_df[value_col] - grand_mean)**2)
    eta_sq = float(ss_between / ss_total) if ss_total > 0 else 0.0
    
    group_summaries = []
    for name, group in groups:
        group_summaries.append({
            'Group': str(name),
            'N': len(group),
            'Mean': round(float(group[value_col].mean()), 4),
            'Std': round(float(group[value_col].std()), 4),
            'Median': round(float(group[value_col].median()), 4)
        })
        
    significant = bool(p_val < alpha)
    
    return {
        'Test': 'One-Way ANOVA & Kruskal-Wallis',
        'Grouping_Variable': group_col,
        'Target_Variable': value_col,
        'Num_Groups': len(group_names),
        'F_Statistic': round(float(f_stat), 4),
        'ANOVA_P_Value': float(p_val),
        'Kruskal_Wallis_H': round(float(kw_stat), 4),
        'Kruskal_P_Value': float(kw_pval),
        'Eta_Squared': round(eta_sq, 4),
        'Is_Significant': significant,
        'Group_Summaries': group_summaries,
        'Conclusion': f"Reject H0: Statistically significant variation across groups (F = {f_stat:.2f}, p = {p_val:.4e} < {alpha})" if significant else f"Fail to reject H0: No significant difference across groups (p = {p_val:.4e} >= {alpha})"
    }


def correlation_inference(series1, series2, name1='X', name2='Y', alpha=0.05):
    """
    Computes Pearson, Spearman, and Kendall correlation with statistical significance.
    """
    df_pair = pd.DataFrame({'x': pd.to_numeric(series1, errors='coerce'),
                            'y': pd.to_numeric(series2, errors='coerce')}).dropna()
    n = len(df_pair)
    if n < 3:
        return {'Error': 'Sample size too small for correlation'}
    
    r_pearson, p_pearson = stats.pearsonr(df_pair['x'], df_pair['y'])
    r_spearman, p_spearman = stats.spearmanr(df_pair['x'], df_pair['y'])
    tau_kendall, p_kendall = stats.kendalltau(df_pair['x'], df_pair['y'])
    r_squared = r_pearson ** 2
    
    # 95% CI for Pearson using Fisher z-transform
    z = np.arctanh(r_pearson)
    se_z = 1 / np.sqrt(n - 3)
    z_crit = stats.norm.ppf(1 - alpha / 2)
    ci_lower = np.tanh(z - z_crit * se_z)
    ci_upper = np.tanh(z + z_crit * se_z)
    
    sig = bool(p_pearson < alpha)
    return {
        'Variable_X': name1,
        'Variable_Y': name2,
        'Sample_Size': n,
        'Pearson_R': round(float(r_pearson), 4),
        'Pearson_P_Value': float(p_pearson),
        'Pearson_CI_95_Lower': round(float(ci_lower), 4),
        'Pearson_CI_95_Upper': round(float(ci_upper), 4),
        'R_Squared': round(float(r_squared), 4),
        'Spearman_Rho': round(float(r_spearman), 4),
        'Spearman_P_Value': float(p_spearman),
        'Kendall_Tau': round(float(tau_kendall), 4),
        'Kendall_P_Value': float(p_kendall),
        'Is_Significant': sig,
        'Conclusion': f"Statistically significant correlation (r = {r_pearson:.4f}, p = {p_pearson:.4e})" if sig else f"No statistically significant correlation (p = {p_pearson:.4e} >= {alpha})"
    }


def linear_regression_inference(df, x_col, y_col, alpha=0.05):
    """
    Performs OLS linear regression with complete inferential diagnostics.
    """
    clean_df = df[[x_col, y_col]].dropna()
    clean_df[x_col] = pd.to_numeric(clean_df[x_col], errors='coerce')
    clean_df[y_col] = pd.to_numeric(clean_df[y_col], errors='coerce')
    clean_df = clean_df.dropna()
    
    X = sm.add_constant(clean_df[x_col])
    y = clean_df[y_col]
    
    model = sm.OLS(y, X).fit()
    
    slope = model.params[x_col]
    intercept = model.params['const']
    slope_pval = model.pvalues[x_col]
    conf_int = model.conf_int(alpha=alpha).loc[x_col]
    
    r2 = model.rsquared
    r2_adj = model.rsquared_adj
    f_stat = model.fvalue
    f_pval = model.f_pvalue
    
    return {
        'Independent_Var (X)': x_col,
        'Dependent_Var (Y)': y_col,
        'Sample_Size': int(model.nobs),
        'Intercept_Beta0': round(float(intercept), 4),
        'Slope_Beta1': round(float(slope), 4),
        'Slope_Std_Error': round(float(model.bse[x_col]), 4),
        'Slope_T_Statistic': round(float(model.tvalues[x_col]), 4),
        'Slope_P_Value': float(slope_pval),
        'Slope_95_CI_Lower': round(float(conf_int[0]), 4),
        'Slope_95_CI_Upper': round(float(conf_int[1]), 4),
        'R_Squared': round(float(r2), 4),
        'R_Squared_Adjusted': round(float(r2_adj), 4),
        'F_Statistic': round(float(f_stat), 4),
        'Model_P_Value': float(f_pval),
        'Residual_Std_Error': round(float(np.sqrt(model.mse_resid)), 4),
        'Regression_Formula': f"{y_col} = {intercept:.2f} + {slope:.2f} * {x_col}",
        'Is_Significant': bool(slope_pval < alpha),
        'Interpretation': f"For every 1 unit increase in {x_col}, {y_col} changes by {slope:.2f} units (p = {slope_pval:.4e}, R² = {r2:.4f})"
    }
