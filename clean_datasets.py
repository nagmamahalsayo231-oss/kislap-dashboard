import os
import re
import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd
import numpy as np

OUTPUT_DIR = 'cleaned_datasets'
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("=" * 70)
print("STARTING COMPREHENSIVE DATA CLEANING & GEOGRAPHICAL FILTERING")
print("TARGET JURISDICTION: LUZON, PHILIPPINES ONLY")
print("=" * 70)

# ==============================================================================
# 1. CLEANING: Hourly Demand per Grid.xlsx
# ==============================================================================
print("\n[1/5] Processing: Hourly Demand per Grid.xlsx ...")
raw_hourly_path = os.path.join('raw_backup', 'Hourly Demand per Grid.xlsx')
wb_hourly = openpyxl.load_workbook(raw_hourly_path, data_only=True)

original_sheets = wb_hourly.sheetnames
print(f"  Original sheets found ({len(original_sheets)}): {original_sheets}")

# Geographical exclusion: Identify and drop Visayas & Mindanao sheets
excluded_sheets = [s for s in original_sheets if 'LUZON' not in s.upper()]
retained_sheets = [s for s in original_sheets if 'LUZON' in s.upper()]

print(f"  EXCLUDING non-Luzon sheets ({len(excluded_sheets)}): {excluded_sheets}")
print(f"  RETAINING Luzon sheets ({len(retained_sheets)}): {retained_sheets}")

ws_luzon = wb_hourly['LUZON HOURLY LOAD 2013-2025']

# Extract data
raw_rows = list(ws_luzon.iter_rows(values_only=True))
# Row 0: ['LUZON ACTUAL LOAD', 'Hour No.', ...]
# Row 1: ['DATE', 1, 2, ..., 24, None, 'Spot Peak']
# Row 2+: Data rows

header_hours = [f"H{i:02d}" for i in range(1, 25)]
data_records = []
long_records = []

for r_idx, r in enumerate(raw_rows[2:], start=3):
    date_val = r[0]
    if date_val is None:
        continue
    if isinstance(date_val, datetime.datetime):
        date_str = date_val.strftime("%Y-%m-%d")
        dt_obj = date_val
    elif isinstance(date_val, datetime.date):
        date_str = date_val.strftime("%Y-%m-%d")
        dt_obj = datetime.datetime(date_val.year, date_val.month, date_val.day)
    else:
        date_str = str(date_val).strip()[:10]
        dt_obj = pd.to_datetime(date_str)

    hourly_vals = []
    for h in range(1, 25):
        val = r[h]
        if val is None or val == '':
            hourly_vals.append(np.nan)
        else:
            try:
                hourly_vals.append(float(val))
            except (ValueError, TypeError):
                hourly_vals.append(np.nan)

    # Spot peak is in col index 26 (27th column)
    spot_peak = r[26] if len(r) > 26 else None
    spot_peak_val = float(spot_peak) if (spot_peak is not None and str(spot_peak).strip() != '') else np.nan

    valid_vals = [v for v in hourly_vals if not np.isnan(v)]
    d_min = min(valid_vals) if valid_vals else np.nan
    d_max = max(valid_vals) if valid_vals else np.nan
    d_mean = round(sum(valid_vals) / len(valid_vals), 2) if valid_vals else np.nan
    d_total = round(sum(valid_vals), 2) if valid_vals else np.nan
    peak_hr = (hourly_vals.index(d_max) + 1) if valid_vals else np.nan

    record_wide = {
        'Date': date_str,
        'Grid': 'Luzon',
        'Island_Group': 'Luzon',
        'Country': 'Philippines'
    }
    for h_idx, h_col in enumerate(header_hours):
        record_wide[h_col] = hourly_vals[h_idx]
    record_wide['Daily_Min_MW'] = d_min
    record_wide['Daily_Max_MW'] = d_max
    record_wide['Daily_Mean_MW'] = d_mean
    record_wide['Daily_Total_MWh'] = d_total
    record_wide['Daily_Peak_Hour'] = peak_hr
    record_wide['Spot_Peak_MW'] = spot_peak_val
    data_records.append(record_wide)

    # Long format
    for h_idx, h_col in enumerate(header_hours, start=1):
        long_records.append({
            'Date': date_str,
            'Year': dt_obj.year,
            'Month': dt_obj.month,
            'Day': dt_obj.day,
            'Day_Of_Week': dt_obj.strftime('%A'),
            'Hour': h_idx,
            'Demand_MW': hourly_vals[h_idx - 1],
            'Grid': 'Luzon',
            'Island_Group': 'Luzon',
            'Country': 'Philippines'
        })

df_hourly_wide = pd.DataFrame(data_records)
df_hourly_long = pd.DataFrame(long_records)

print(f"  Cleaned Luzon hourly records: {len(df_hourly_wide)} daily rows (Date range: {df_hourly_wide['Date'].min()} to {df_hourly_wide['Date'].max()})")
print(f"  Tidy long records: {len(df_hourly_long):,} hourly observations")

# Export CSVs
hourly_wide_csv = os.path.join(OUTPUT_DIR, 'luzon_hourly_demand_wide_2013_2025.csv')
hourly_long_csv = os.path.join(OUTPUT_DIR, 'luzon_hourly_demand_long_2013_2025.csv')
df_hourly_wide.to_csv(hourly_wide_csv, index=False)
df_hourly_long.to_csv(hourly_long_csv, index=False)
print(f"  Saved CSV: {hourly_wide_csv}")
print(f"  Saved CSV: {hourly_long_csv}")

# Write clean in-place Excel (Luzon sheet only)
wb_hourly_clean = openpyxl.Workbook()
ws_out = wb_hourly_clean.active
ws_out.title = 'LUZON HOURLY LOAD 2013-2025'

# Title header styling
title_font = Font(name='Calibri', size=14, bold=True, color='1B365D')
header_font = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
header_fill = PatternFill(start_color='1B365D', end_color='1B365D', fill_type='solid')
border_thin = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)

ws_out.cell(1, 1, 'LUZON GRID - ACTUAL HOURLY DEMAND (MW) 2013-2025')
ws_out.cell(1, 1).font = title_font

headers = ['Date', 'Grid', 'Island Group', 'Country'] + [f"Hour {i}" for i in range(1, 25)] + [
    'Daily Min (MW)', 'Daily Max / Peak (MW)', 'Daily Mean (MW)', 'Daily Total (MWh)', 'Peak Hour', 'Spot Peak (MW)'
]

for col_idx, h in enumerate(headers, start=1):
    c = ws_out.cell(2, col_idx, h)
    c.font = header_font
    c.fill = header_fill
    c.alignment = Alignment(horizontal='center', vertical='center')

for r_idx, row in df_hourly_wide.iterrows():
    row_num = r_idx + 3
    vals = [
        row['Date'], row['Grid'], row['Island_Group'], row['Country']
    ] + [row[f"H{i:02d}"] for i in range(1, 25)] + [
        row['Daily_Min_MW'], row['Daily_Max_MW'], row['Daily_Mean_MW'], row['Daily_Total_MWh'],
        row['Daily_Peak_Hour'], row['Spot_Peak_MW']
    ]
    for c_idx, val in enumerate(vals, start=1):
        cell = ws_out.cell(row_num, c_idx, val)
        cell.border = border_thin
        if c_idx == 1:
            cell.alignment = Alignment(horizontal='center')
        elif c_idx > 4:
            cell.alignment = Alignment(horizontal='right')

# Adjust column widths
for col in ws_out.columns:
    col_letter = get_column_letter(col[0].column)
    max_len = max(len(str(cell.value or '')) for cell in col[:10])
    ws_out.column_dimensions[col_letter].width = max(max_len + 3, 11)

wb_hourly_clean.save('Hourly Demand per Grid.xlsx')
print("  Successfully updated in-place: Hourly Demand per Grid.xlsx (Retained ONLY Luzon)")

# ==============================================================================
# 2. CLEANING: Energy Delivery per Region.xlsx
# ==============================================================================
print("\n[2/5] Processing: Energy Delivery per Region.xlsx ...")
raw_ed_path = os.path.join('raw_backup', 'Energy Delivery per Region.xlsx')
wb_ed_data = openpyxl.load_workbook(raw_ed_path, data_only=True)

months = ['January', 'February', 'March', 'April', 'May', 'June',
          'July', 'August', 'September', 'October', 'November', 'December']

LUZON_HIERARCHY = {
    'LUZON': {'category': 'Grid Total', 'parent': None, 'level': 1},
    'NCR': {'category': 'Metropolitan Area', 'parent': 'LUZON', 'level': 2},
    'Total Provincial (Non-Meralco)': {'category': 'Provincial Total', 'parent': 'LUZON', 'level': 2},
    'North Luzon': {'category': 'Sub-Grid Total', 'parent': 'Total Provincial (Non-Meralco)', 'level': 3},
    'CAR (Cordillera Administrative Region)': {'category': 'Administrative Region', 'parent': 'North Luzon', 'level': 4},
    'REGION 1 (Ilocos Region)': {'category': 'Administrative Region', 'parent': 'North Luzon', 'level': 4},
    'REGION 2 (Cagayan Valley)': {'category': 'Administrative Region', 'parent': 'North Luzon', 'level': 4},
    'REGION 3 (Central Luzon)': {'category': 'Administrative Region', 'parent': 'North Luzon', 'level': 4},
    'South Luzon': {'category': 'Sub-Grid Total', 'parent': 'Total Provincial (Non-Meralco)', 'level': 3},
    'REGION IV-A (CALABARZON)': {'category': 'Administrative Region', 'parent': 'South Luzon', 'level': 4},
    'REGION V (BICOL REGION)': {'category': 'Administrative Region', 'parent': 'South Luzon', 'level': 4}
}

EXCLUDED_REGIONS = [
    'TOTAL PHILIPPINES',
    'VISAYAS',
    'REGION VI (WESTERN VISAYAS)',
    'REGION VII (CENTRAL VISAYAS)',
    'REGION VIII (EASTERN VISAYAS)',
    'NIR (Negros Island Region)',
    'MINDANAO',
    'REGION IX (ZAMBOANGA PENINSULA)',
    'REGION X (NORTHERN MINDANAO)',
    'REGION XI (DAVAO REGION)',
    'REGION XII (Soccskargen)',
    'REGION XII (Soccsksargen)',
    'REGION XIII (CARAGA)',
    'ARMM (Autonomous Region in Muslim Mindanao)',
    'BARMM (Bangsamoro Autonomous Region in Muslim Mindanao)'
]

ed_long_records = []
ed_annual_by_region = []

wb_ed_clean = openpyxl.Workbook()
# remove default sheet
wb_ed_clean.remove(wb_ed_clean.active)

sheet_years = wb_ed_data.sheetnames
print(f"  Processing {len(sheet_years)} annual sheets: {sheet_years}")

for sheet_name in sheet_years:
    ws_raw = wb_ed_data[sheet_name]
    year = int(sheet_name)
    
    ws_clean = wb_ed_clean.create_sheet(title=sheet_name)
    
    # Sheet header
    ws_clean.cell(1, 1, f"Energy Delivery Per Region, in MWh - LUZON GRID ONLY ({year})")
    ws_clean.cell(1, 1).font = title_font
    
    headers_ed = ['Geographic Entity', 'Hierarchy Category', 'Parent Entity'] + months + ['Annual Total (MWh)']
    for c_idx, h in enumerate(headers_ed, start=1):
        c = ws_clean.cell(3, c_idx, h)
        c.font = header_font
        c.fill = header_fill
        c.alignment = Alignment(horizontal='center', vertical='center')

    # Read rows from raw sheet
    clean_row_idx = 4
    for r in range(5, 35):
        raw_label = ws_raw.cell(r, 1).value
        if not raw_label:
            continue
        label_str = str(raw_label).strip()

        # Check if in Luzon hierarchy
        matched_luzon_key = None
        for k in LUZON_HIERARCHY.keys():
            if label_str.upper() == k.upper():
                matched_luzon_key = k
                break
        
        if not matched_luzon_key:
            # Explicitly excluded entity (Visayas, Mindanao, or Total Philippines)
            continue

        meta = LUZON_HIERARCHY[matched_luzon_key]

        monthly_values = []
        for m_idx in range(1, 13):
            val = ws_raw.cell(r, m_idx + 1).value
            if val is None or val == '':
                monthly_values.append(0.0)
            else:
                try:
                    monthly_values.append(float(val))
                except (ValueError, TypeError):
                    monthly_values.append(0.0)

        annual_total = sum(monthly_values)

        # Write to clean sheet
        ws_clean.cell(clean_row_idx, 1, matched_luzon_key)
        ws_clean.cell(clean_row_idx, 2, meta['category'])
        ws_clean.cell(clean_row_idx, 3, meta['parent'] or 'Top Level')
        
        for m_idx, m_val in enumerate(monthly_values, start=4):
            c_cell = ws_clean.cell(clean_row_idx, m_idx, m_val)
            c_cell.number_format = '#,##0.00'
            c_cell.border = border_thin

        tot_cell = ws_clean.cell(clean_row_idx, 16, annual_total)
        tot_cell.number_format = '#,##0.00'
        tot_cell.border = border_thin
        tot_cell.font = Font(bold=True)

        if meta['level'] in [1, 2]:
            for col_c in range(1, 17):
                ws_clean.cell(clean_row_idx, col_c).font = Font(bold=True)

        clean_row_idx += 1

        # Save to long dataframe records
        for m_idx, m_name in enumerate(months, start=1):
            ed_long_records.append({
                'Year': year,
                'Month_Number': m_idx,
                'Month_Name': m_name,
                'Grid': 'Luzon',
                'Island_Group': 'Luzon',
                'Country': 'Philippines',
                'Geographic_Entity': matched_luzon_key,
                'Hierarchy_Category': meta['category'],
                'Hierarchy_Level': meta['level'],
                'Parent_Entity': meta['parent'] or 'Top Level',
                'Energy_Delivery_MWh': monthly_values[m_idx - 1]
            })

        # Save to annual summary record
        ed_annual_by_region.append({
            'Year': year,
            'Geographic_Entity': matched_luzon_key,
            'Hierarchy_Category': meta['category'],
            'Hierarchy_Level': meta['level'],
            'Parent_Entity': meta['parent'] or 'Top Level',
            'Annual_Energy_Delivery_MWh': annual_total
        })

    # Adjust column widths
    for col in ws_clean.columns:
        col_letter = get_column_letter(col[0].column)
        ws_clean.column_dimensions[col_letter].width = 16

# Save cleaned Excel
wb_ed_clean.save('Energy Delivery per Region.xlsx')
# Also update the duplicate file via shutil.copy2
import shutil
shutil.copy2('Energy Delivery per Region.xlsx', 'Energy Delivery per Region (1).xlsx')
print("  Successfully updated in-place: Energy Delivery per Region.xlsx & (1).xlsx (Retained ONLY Luzon)")

df_ed_long = pd.DataFrame(ed_long_records)
df_ed_annual = pd.DataFrame(ed_annual_by_region)

ed_long_csv = os.path.join(OUTPUT_DIR, 'luzon_energy_delivery_monthly_2013_2025.csv')
ed_annual_csv = os.path.join(OUTPUT_DIR, 'luzon_energy_delivery_annual_summary_2013_2025.csv')
df_ed_long.to_csv(ed_long_csv, index=False)
df_ed_annual.to_csv(ed_annual_csv, index=False)
print(f"  Saved CSV: {ed_long_csv} ({len(df_ed_long):,} records)")
print(f"  Saved CSV: {ed_annual_csv} ({len(df_ed_annual):,} records)")

# ==============================================================================
# 3. CLEANING: System Loss.xlsx
# ==============================================================================
print("\n[3/5] Processing: System Loss.xlsx ...")
raw_sl_path = os.path.join('raw_backup', 'System Loss.xlsx')
wb_sl_raw = openpyxl.load_workbook(raw_sl_path, data_only=True)
ws_sl_raw = wb_sl_raw['SL Summary 2013-2026']

# Excluded blocks:
# Visayas: rows 21-34
# Mindanao: rows 35-48
# Philippines: rows 49-62
print("  EXCLUDING sections: Visayas (Rows 21-34), Mindanao (Rows 35-48), National Aggregate (Rows 49-62)")
print("  RETAINING section: Luzon Transmission System Loss (Rows 6-20)")

# Read Luzon years from row 6
years_sl = []
for c in range(2, 16):
    val = ws_sl_raw.cell(6, c).value
    if val:
        years_sl.append(int(val))

print(f"  Years covered in Luzon Transmission System Loss: {years_sl}")

sl_long_records = []
sl_wide_records = []

month_rows = list(range(8, 20))
month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

for idx, r in enumerate(month_rows):
    m_name = month_names[idx]
    row_wide = {'Month': m_name, 'Month_Number': idx + 1, 'Grid': 'Luzon'}
    for col_idx, yr in enumerate(years_sl, start=2):
        val = ws_sl_raw.cell(r, col_idx).value
        val_float = float(val) if val is not None else np.nan
        row_wide[str(yr)] = val_float
        if not np.isnan(val_float):
            sl_long_records.append({
                'Year': yr,
                'Month_Number': idx + 1,
                'Month_Name': m_name,
                'Grid': 'Luzon',
                'Island_Group': 'Luzon',
                'Country': 'Philippines',
                'System_Loss_Pct': val_float
            })
    # Average col is 16
    avg_val = ws_sl_raw.cell(r, 16).value
    row_wide['Average_Pct'] = float(avg_val) if avg_val is not None else np.nan
    sl_wide_records.append(row_wide)

# Total / Annual Average row 20
total_row = {'Month': 'Annual Average', 'Month_Number': 0, 'Grid': 'Luzon'}
for col_idx, yr in enumerate(years_sl, start=2):
    val = ws_sl_raw.cell(20, col_idx).value
    total_row[str(yr)] = float(val) if val is not None else np.nan
total_row['Average_Pct'] = float(ws_sl_raw.cell(20, 16).value)
sl_wide_records.append(total_row)

df_sl_wide = pd.DataFrame(sl_wide_records)
df_sl_long = pd.DataFrame(sl_long_records)

sl_wide_csv = os.path.join(OUTPUT_DIR, 'luzon_transmission_system_loss_wide_2013_2026.csv')
sl_long_csv = os.path.join(OUTPUT_DIR, 'luzon_transmission_system_loss_monthly_2013_2026.csv')
df_sl_wide.to_csv(sl_wide_csv, index=False)
df_sl_long.to_csv(sl_long_csv, index=False)
print(f"  Saved CSV: {sl_wide_csv}")
print(f"  Saved CSV: {sl_long_csv} ({len(df_sl_long)} monthly observations)")

# Write clean Excel
wb_sl_clean = openpyxl.Workbook()
ws_sl_out = wb_sl_clean.active
ws_sl_out.title = 'Luzon Transmission System Loss'

ws_sl_out.cell(1, 1, 'National Grid Corporation of the Philippines (NGCP)')
ws_sl_out.cell(1, 1).font = Font(name='Calibri', size=11, bold=True, color='595959')
ws_sl_out.cell(2, 1, '2013-2026 Transmission System Loss - LUZON GRID ONLY')
ws_sl_out.cell(2, 1).font = title_font
ws_sl_out.cell(4, 1, 'Transmission System Loss (%)')
ws_sl_out.cell(4, 1).font = Font(name='Calibri', size=11, bold=True)

headers_sl = ['Month'] + [str(y) for y in years_sl] + ['14-Year Average (%)']
for c_idx, h in enumerate(headers_sl, start=1):
    c = ws_sl_out.cell(5, c_idx, h)
    c.font = header_font
    c.fill = header_fill
    c.alignment = Alignment(horizontal='center', vertical='center')

for r_idx, r_dict in enumerate(sl_wide_records, start=6):
    is_tot = (r_dict['Month'] == 'Annual Average')
    ws_sl_out.cell(r_idx, 1, r_dict['Month']).font = Font(bold=is_tot)
    ws_sl_out.cell(r_idx, 1).alignment = Alignment(horizontal='center' if not is_tot else 'left')
    for c_idx, yr in enumerate(years_sl, start=2):
        cell = ws_sl_out.cell(r_idx, c_idx, r_dict[str(yr)])
        cell.number_format = '0.000%' if abs(r_dict[str(yr)] or 0) < 1 else '0.00%'
        cell.border = border_thin
        if is_tot:
            cell.font = Font(bold=True)
    avg_cell = ws_sl_out.cell(r_idx, len(years_sl) + 2, r_dict['Average_Pct'])
    avg_cell.number_format = '0.000%' if abs(r_dict['Average_Pct'] or 0) < 1 else '0.00%'
    avg_cell.border = border_thin
    avg_cell.font = Font(bold=True)

for col in ws_sl_out.columns:
    col_letter = get_column_letter(col[0].column)
    ws_sl_out.column_dimensions[col_letter].width = 12
ws_sl_out.column_dimensions['A'].width = 18
ws_sl_out.column_dimensions[get_column_letter(len(years_sl) + 2)].width = 20

wb_sl_clean.save('System Loss.xlsx')
print("  Successfully updated in-place: System Loss.xlsx (Retained ONLY Luzon)")

# ==============================================================================
# 4. CLEANING: System Peak.xlsx
# ==============================================================================
print("\n[4/5] Processing: System Peak.xlsx ...")
raw_sp_path = os.path.join('raw_backup', 'System Peak.xlsx')
wb_sp_raw = openpyxl.load_workbook(raw_sp_path, data_only=True)
ws_sp_raw = wb_sp_raw['System Peak']

print("  EXCLUDING sections: Visayas Peak Demand (Rows 25-42), Mindanao Peak Demand (Rows 46-63)")
print("  RETAINING section: Luzon System Peak Demand (Rows 4-21)")

# Extract years from row 5
years_sp = []
for c in range(2, 59, 3):
    y_val = ws_sp_raw.cell(5, c).value
    if y_val:
        years_sp.append((int(y_val), c))

print(f"  Years covered in Luzon System Peak Demand: {[y[0] for y in years_sp]}")

sp_monthly_records = []
sp_annual_summary = []

month_rows_sp = list(range(6, 18))
month_names_sp = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

for yr, col_start in years_sp:
    for m_idx, r_num in enumerate(month_rows_sp):
        m_name = month_names_sp[m_idx]
        demand_mw = ws_sp_raw.cell(r_num, col_start).value
        occ_date = ws_sp_raw.cell(r_num, col_start + 1).value
        occ_time = ws_sp_raw.cell(r_num, col_start + 2).value

        if occ_date and isinstance(occ_date, datetime.datetime):
            date_str = occ_date.strftime("%Y-%m-%d")
        else:
            date_str = str(occ_date).strip()[:10] if occ_date else None

        time_str = str(occ_time).strip() if occ_time else None
        dt_full = None
        if date_str and time_str:
            # format like 1323H -> 13:23:00
            m_time = re.match(r'(\d{2})(\d{2})H?', time_str)
            if m_time:
                std_time = f"{m_time.group(1)}:{m_time.group(2)}:00"
                dt_full = f"{date_str} {std_time}"
            else:
                std_time = time_str
                dt_full = f"{date_str} {time_str}"
        else:
            std_time = None

        if demand_mw is not None:
            sp_monthly_records.append({
                'Year': yr,
                'Month_Number': m_idx + 1,
                'Month_Name': m_name,
                'Grid': 'Luzon',
                'Island_Group': 'Luzon',
                'Country': 'Philippines',
                'Peak_Demand_MW': float(demand_mw),
                'Occurrence_Date': date_str,
                'Occurrence_Time': std_time,
                'Occurrence_Timestamp': dt_full
            })

    # Annual metrics from rows 19, 20, 21
    ann_max_mw = ws_sp_raw.cell(19, col_start).value
    ann_max_date = ws_sp_raw.cell(19, col_start + 1).value
    ann_max_time = ws_sp_raw.cell(19, col_start + 2).value
    ann_inc = ws_sp_raw.cell(20, col_start).value
    growth_rate = ws_sp_raw.cell(21, col_start).value

    date_max_str = ann_max_date.strftime("%Y-%m-%d") if isinstance(ann_max_date, datetime.datetime) else str(ann_max_date or '')[:10]
    m_time = re.match(r'(\d{2})(\d{2})H?', str(ann_max_time or '').strip())
    time_max_str = f"{m_time.group(1)}:{m_time.group(2)}:00" if m_time else str(ann_max_time or '')

    sp_annual_summary.append({
        'Year': yr,
        'Grid': 'Luzon',
        'Island_Group': 'Luzon',
        'Country': 'Philippines',
        'Annual_Peak_Demand_MW': float(ann_max_mw) if ann_max_mw is not None else np.nan,
        'Occurrence_Date': date_max_str,
        'Occurrence_Time': time_max_str,
        'Annual_Increase_MW': float(ann_inc) if ann_inc is not None else np.nan,
        'Growth_Rate_Pct': float(growth_rate) * 100 if growth_rate is not None else np.nan
    })

df_sp_monthly = pd.DataFrame(sp_monthly_records)
df_sp_annual = pd.DataFrame(sp_annual_summary)

sp_monthly_csv = os.path.join(OUTPUT_DIR, 'luzon_system_peak_monthly_2008_2026.csv')
sp_annual_csv = os.path.join(OUTPUT_DIR, 'luzon_system_peak_annual_summary_2008_2026.csv')
df_sp_monthly.to_csv(sp_monthly_csv, index=False)
df_sp_annual.to_csv(sp_annual_csv, index=False)
print(f"  Saved CSV: {sp_monthly_csv} ({len(df_sp_monthly)} monthly peak observations)")
print(f"  Saved CSV: {sp_annual_csv} ({len(df_sp_annual)} annual peak records)")

# Write clean Excel
wb_sp_clean = openpyxl.Workbook()
ws_sp_out = wb_sp_clean.active
ws_sp_out.title = 'Luzon System Peak Demand'

ws_sp_out.cell(1, 1, 'National Grid Corporation of the Philippines (NGCP)')
ws_sp_out.cell(1, 1).font = Font(name='Calibri', size=11, bold=True, color='595959')
ws_sp_out.cell(2, 1, 'System Peak Demand (MW) - LUZON GRID ONLY (2008-2026)')
ws_sp_out.cell(2, 1).font = title_font
ws_sp_out.cell(3, 1, '(Includes Embedded Generation Recorded by System Operator)')
ws_sp_out.cell(3, 1).font = Font(name='Calibri', size=10, italic=True)

# Headers
ws_sp_out.cell(4, 1, 'Month').fill = header_fill
ws_sp_out.cell(4, 1).font = header_font
ws_sp_out.cell(4, 1).alignment = Alignment(horizontal='center', vertical='center')

cur_col = 2
for yr, col_start in years_sp:
    ws_sp_out.merge_cells(start_row=4, start_column=cur_col, end_row=4, end_column=cur_col + 2)
    c_hdr = ws_sp_out.cell(4, cur_col, str(yr))
    c_hdr.fill = header_fill
    c_hdr.font = header_font
    c_hdr.alignment = Alignment(horizontal='center', vertical='center')

    sub_hdrs = ['Demand (MW)', 'Occurrence Date', 'Occurrence Time']
    for s_idx, sh in enumerate(sub_hdrs):
        sub_c = ws_sp_out.cell(5, cur_col + s_idx, sh)
        sub_c.fill = PatternFill(start_color='2C5282', end_color='2C5282', fill_type='solid')
        sub_c.font = Font(name='Calibri', size=10, bold=True, color='FFFFFF')
        sub_c.alignment = Alignment(horizontal='center')
    cur_col += 3

# Data rows Jan to Dec
for m_idx, m_name in enumerate(month_names_sp):
    r_target = 6 + m_idx
    ws_sp_out.cell(r_target, 1, m_name).font = Font(bold=True)
    ws_sp_out.cell(r_target, 1).alignment = Alignment(horizontal='center')
    c_pos = 2
    for yr, col_start in years_sp:
        # find matching record
        rec = [x for x in sp_monthly_records if x['Year'] == yr and x['Month_Name'] == m_name]
        if rec:
            r = rec[0]
            ws_sp_out.cell(r_target, c_pos, r['Peak_Demand_MW']).number_format = '#,##0.00'
            ws_sp_out.cell(r_target, c_pos + 1, r['Occurrence_Date']).alignment = Alignment(horizontal='center')
            ws_sp_out.cell(r_target, c_pos + 2, r['Occurrence_Time']).alignment = Alignment(horizontal='center')
        for k in range(3):
            ws_sp_out.cell(r_target, c_pos + k).border = border_thin
        c_pos += 3

# Summary rows: Annual Peak, Inc/Dec, Growth Rate
sum_rows = [
    (18, 'Annual Peak Maximum (MW)', 'Annual_Peak_Demand_MW', '#,##0.00'),
    (19, 'Annual Inc / (Dec) (MW)', 'Annual_Increase_MW', '#,##0.00'),
    (20, 'Growth Rate (%)', 'Growth_Rate_Pct', '0.00%')
]

for r_target, label, field, num_fmt in sum_rows:
    ws_sp_out.cell(r_target, 1, label).font = Font(bold=True)
    c_pos = 2
    for yr, col_start in years_sp:
        rec = [x for x in sp_annual_summary if x['Year'] == yr]
        if rec:
            val = rec[0][field]
            if field == 'Growth_Rate_Pct' and not np.isnan(val):
                val = val / 100.0  # Excel percentage
            cell = ws_sp_out.cell(r_target, c_pos, val)
            cell.number_format = num_fmt
            cell.font = Font(bold=True)
            if field == 'Annual_Peak_Demand_MW':
                ws_sp_out.cell(r_target, c_pos + 1, rec[0]['Occurrence_Date']).alignment = Alignment(horizontal='center')
                ws_sp_out.cell(r_target, c_pos + 2, rec[0]['Occurrence_Time']).alignment = Alignment(horizontal='center')
        for k in range(3):
            ws_sp_out.cell(r_target, c_pos + k).border = border_thin
        c_pos += 3

ws_sp_out.cell(22, 1, 'Note: Includes embedded generation monitored by NGCP. All Visayas and Mindanao records excluded.')
ws_sp_out.cell(22, 1).font = Font(italic=True, size=9, color='7F7F7F')

ws_sp_out.column_dimensions['A'].width = 25
for c in range(2, cur_col):
    ws_sp_out.column_dimensions[get_column_letter(c)].width = 16

wb_sp_clean.save('System Peak.xlsx')
print("  Successfully updated in-place: System Peak.xlsx (Retained ONLY Luzon)")

# ==============================================================================
# 5. EXTRACTION & CLEANING: Luzon Capacity by Technology (from PDF)
# ==============================================================================
print("\n[5/5] Extracting & Cleaning: 2-Installed-and-Dependable-Capacity-per-Grid-and-per-technology-2003-2025.pdf ...")
import pypdf

pdf_path = '2-Installed-and-Dependable-Capacity-per-Grid-and-per-technology-2003-2025.pdf'
pdf_reader = pypdf.PdfReader(pdf_path)

capacity_records = []

def parse_capacity_block(text_block, capacity_type, grid_conn, start_year):
    lines = text_block.split('\n')
    header_years = []
    parsed_techs = []
    for line in lines:
        line_clean = line.strip()
        if line_clean.startswith(f'Luzon {start_year}'):
            parts = line_clean.split()
            header_years = []
            for p in parts[1:]:
                if p == '%':
                    break
                if p.isdigit():
                    header_years.append(int(p))
        elif any(line_clean.startswith(t) for t in ['Coal', 'Oil Based', 'Natural Gas', 'Renewable Energy (RE)', 'Geothermal', 'Hydro', 'Biomass', 'Solar', 'Wind', 'Total', 'BESS', 'Off Grid']):
            parts = line_clean.split()
            if line_clean.startswith('Oil Based'):
                tech_name = 'Oil Based'
                val_parts = parts[2:]
            elif line_clean.startswith('Natural Gas'):
                tech_name = 'Natural Gas'
                val_parts = parts[2:]
            elif line_clean.startswith('Renewable Energy (RE)'):
                tech_name = 'Renewable Energy (RE)'
                val_parts = parts[3:]
            elif line_clean.startswith('Total'):
                tech_name = 'Total Capacity'
                val_parts = parts[1:]
            elif line_clean.startswith('Off Grid'):
                tech_name = 'Off Grid Total'
                val_parts = parts[2:]
            else:
                tech_name = parts[0]
                val_parts = parts[1:]

            clean_vals = []
            for v in val_parts:
                if '%' in v:
                    continue
                v_clean = v.replace(',', '').strip()
                try:
                    clean_vals.append(float(v_clean))
                except ValueError:
                    pass

            if len(clean_vals) >= len(header_years) and header_years:
                clean_vals = clean_vals[:len(header_years)]
                for yr, val in zip(header_years, clean_vals):
                    parsed_techs.append({
                        'Year': yr,
                        'Grid': 'Luzon',
                        'Island_Group': 'Luzon',
                        'Country': 'Philippines',
                        'Capacity_Type': capacity_type,
                        'Grid_Connection': grid_conn,
                        'Technology': tech_name,
                        'Capacity_MW': val
                    })
    return parsed_techs

# Page 1: On-Grid Installed (2003-2025)
p1_raw = pdf_reader.pages[0].extract_text()
p1_luzon = p1_raw[p1_raw.find('Luzon 2003'):p1_raw.find('Visayas 2003')]
cap_on_installed = parse_capacity_block(p1_luzon, 'Installed Capacity', 'On-Grid', 2003)

# Page 2: On-Grid Dependable (2003-2025)
p2_raw = pdf_reader.pages[1].extract_text()
p2_luzon = p2_raw[p2_raw.find('Luzon 2003'):p2_raw.find('Visayas 2003')]
cap_on_dependable = parse_capacity_block(p2_luzon, 'Dependable Capacity', 'On-Grid', 2003)

# Page 3: Off-Grid Installed (2021-2025)
p3_raw = pdf_reader.pages[2].extract_text()
p3_luzon = p3_raw[p3_raw.find('Luzon 2021'):p3_raw.find('Visayas 2021')]
cap_off_installed = parse_capacity_block(p3_luzon, 'Installed Capacity', 'Off-Grid', 2021)

# Page 4: Off-Grid Dependable (2021-2025)
p4_raw = pdf_reader.pages[3].extract_text()
p4_luzon = p4_raw[p4_raw.find('Luzon 2021'):p4_raw.find('Visayas 2021')]
cap_off_dependable = parse_capacity_block(p4_luzon, 'Dependable Capacity', 'Off-Grid', 2021)

# Page 5: Total (On+Off Grid) Installed (2021-2025)
p5_raw = pdf_reader.pages[4].extract_text()
p5_luzon = p5_raw[p5_raw.find('Luzon 2021'):p5_raw.find('Visayas 2021')]
cap_tot_installed = parse_capacity_block(p5_luzon, 'Installed Capacity', 'On+Off Grid Total', 2021)

# Page 6: Total (On+Off Grid) Dependable (2021-2025)
p6_raw = pdf_reader.pages[5].extract_text()
p6_luzon = p6_raw[p6_raw.find('Luzon 2021'):p6_raw.find('Visayas 2021')]
cap_tot_dependable = parse_capacity_block(p6_luzon, 'Dependable Capacity', 'On+Off Grid Total', 2021)

all_capacity = (cap_on_installed + cap_on_dependable + 
                cap_off_installed + cap_off_dependable + 
                cap_tot_installed + cap_tot_dependable)
df_capacity = pd.DataFrame(all_capacity)

if not df_capacity.empty:
    capacity_csv = os.path.join(OUTPUT_DIR, 'luzon_generation_capacity_by_technology_2003_2025.csv')
    df_capacity.to_csv(capacity_csv, index=False)
    print(f"  Successfully extracted Luzon generation capacity table: {capacity_csv} ({len(df_capacity)} observations)")
    print(f"  EXCLUDED all Visayas, Mindanao, and National Aggregate capacity blocks from PDF.")

print("\n" + "=" * 70)
print("ALL DATASETS CLEANED AND GEOGRAPHICALLY FILTERED SUCCESSFULLY!")
print("=" * 70)
