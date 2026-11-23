"""
scripts/extract_weekly_outlook.py - Extract and Validate Weekly Power Outlook Data
Source: Annex 1-2023-12-21-10-09-53.3_2024-2026 LVM Weekly Power Outlook.pdf
Geographic Scope: LUZON GRID ONLY (Excludes Visayas and Mindanao)
"""

import os
import pypdf
import numpy as np
import pandas as pd

PDF_PATH = "Annex 1-2023-12-21-10-09-53.3_2024-2026 LVM Weekly Power Outlook.pdf"
OUTPUT_CSV = "cleaned_datasets/luzon_weekly_supply_outlook.csv"

MONTH_MAP = {
    'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
    'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12
}

# Verified DOE On-Grid Dependable Capacity benchmarks (from 2-Installed-and-Dependable-Capacity...pdf Page 2)
# 2024: 18,770 MW | 2025: 20,340 MW | 2026: 20,340 MW (baseline uncommitted)
DEPENDABLE_BENCHMARKS = {
    2024: 18770.0,
    2025: 20340.0,
    2026: 20340.0
}

def extract_half_year(reader, p_num: int, year: int, half: int):
    page = reader.pages[p_num - 1]
    text = page.extract_text()
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    
    # 1. Dates
    start_tokens = lines[0].split()
    end_tokens = lines[1].split()
    
    starts = []
    for i in range(0, len(start_tokens), 2):
        m_str = start_tokens[i]
        d_str = start_tokens[i+1]
        m = MONTH_MAP[m_str]
        d = int(d_str)
        # Year adjustment for Dec dates appearing in week 1 of 2025/2026
        y = year - 1 if (half == 1 and m == 12) else year
        starts.append(f"{y:04d}-{m:02d}-{d:02d}")
        
    ends = []
    for i in range(0, len(end_tokens), 2):
        m_str = end_tokens[i]
        d_str = end_tokens[i+1]
        m = MONTH_MAP[m_str]
        d = int(d_str)
        y = year
        ends.append(f"{y:04d}-{m:02d}-{d:02d}")
        
    # 2. Available Generating Capacity
    avail_line = [l for l in lines if l.startswith("Available Generating Capacity (MW)")][0]
    avail_nums = [float(x.replace(',', '')) for x in avail_line.replace("Available Generating Capacity (MW)", "").split() if x.replace(',', '').isdigit()]
    
    # 3. System Peak Demand
    demand_line = [l for l in lines if l.startswith("System Peak Demand (MW)")][0]
    demand_nums = [float(x.replace(',', '')) for x in demand_line.replace("System Peak Demand (MW)", "").split() if x.replace(',', '').isdigit()]
    
    # 4. Operating Margin
    margin_line = [l for l in lines if l.startswith("Operating Margin (MW)")][0]
    margin_nums = [float(x.replace(',', '')) for x in margin_line.replace("Operating Margin (MW)", "").split() if x.replace(',', '').isdigit()]
    
    # 5. Technology Rows & Reserves
    def extract_row(prefix):
        matching = [l for l in lines if l.startswith(prefix)]
        if not matching:
            return [np.nan] * 26
        raw = matching[0][len(prefix):]
        res = []
        for t in raw.split():
            if t == '-':
                res.append(0.0)
            elif t.replace(',', '').replace('.', '').isdigit():
                res.append(float(t.replace(',', '')))
            else:
                break
        if len(res) < 26:
            res.extend([np.nan] * (26 - len(res)))
        return res[:26]
        
    reg = extract_row("Req'd Regulating Reserve")
    con = extract_row("Req'd Contingency Reserve")
    disp = extract_row("Req'd Dispatchable Reserve")
    coal = extract_row("Coal")
    gas = extract_row("Combined Cycle/NatGas")
    hydro = extract_row("Hydro")
    geo = extract_row("Geothermal")
    solar = extract_row("Solar")
    wind = extract_row("Wind Farm")
    diesel = extract_row("Gas Turbine/Diesel")
    biomass = extract_row("Biomass")
    thermal = extract_row("Thermal")
    
    start_wk = 1 if half == 1 else 27
    dep_benchmark = DEPENDABLE_BENCHMARKS.get(year, np.nan)
    
    records = []
    for w in range(26):
        wk = start_wk + w
        avail_mw = avail_nums[w] if w < len(avail_nums) else np.nan
        dem_mw = demand_nums[w] if w < len(demand_nums) else np.nan
        op_margin = margin_nums[w] if w < len(margin_nums) else np.nan
        
        # Planned outage: Not explicitly published as a table row in PDF.
        # Mark explicit as NaN, compute derived difference from dependable capacity.
        planned_outage_explicit = np.nan
        planned_outage_derived = dep_benchmark - avail_mw if pd.notna(dep_benchmark) and pd.notna(avail_mw) else np.nan
        
        records.append({
            'Grid': 'Luzon',
            'Year': year,
            'Week': wk,
            'Start Date': starts[w],
            'End Date': ends[w],
            'Dependable MW': dep_benchmark,
            'Available MW': avail_mw,
            'Planned Outage MW': planned_outage_explicit,
            'Planned Outage Derived MW': planned_outage_derived,
            'Demand MW': dem_mw,
            'Operating Margin MW': op_margin,
            'Regulating Reserve MW': reg[w],
            'Contingency Reserve MW': con[w],
            'Dispatchable Reserve MW': disp[w],
            'Coal MW': coal[w],
            'Natural Gas MW': gas[w],
            'Hydro MW': hydro[w],
            'Geothermal MW': geo[w],
            'Solar MW': solar[w],
            'Wind MW': wind[w],
            'Oil Diesel MW': diesel[w],
            'Biomass MW': biomass[w],
            'Thermal MW': thermal[w],
            'Source': 'NGCP 2024-2026 LVM Weekly Power Outlook (Luzon Grid)'
        })
    return records

def main():
    print(f"Reading PDF: {PDF_PATH}")
    if not os.path.exists(PDF_PATH):
        raise FileNotFoundError(f"PDF not found at {PDF_PATH}")
        
    reader = pypdf.PdfReader(PDF_PATH)
    
    # Target Luzon pages:
    # 2024: Pages 1 and 2
    # 2025: Pages 9 and 10
    # 2026: Pages 17 and 18
    # Pages 3-6 (Visayas 2024), 7-8 (Mindanao 2024), 11-14 (Visayas 2025),
    # 15-16 (Mindanao 2025), 19-22 (Visayas 2026), 23-24 (Mindanao 2026) are strictly excluded!
    
    page_schedule = [
        (1, 2024, 1),
        (2, 2024, 2),
        (9, 2025, 1),
        (10, 2025, 2),
        (17, 2026, 1),
        (18, 2026, 2)
    ]
    
    all_data = []
    for p_num, year, half in page_schedule:
        print(f"Extracting Page {p_num}: Luzon {year} (Half {half})...")
        half_data = extract_half_year(reader, p_num, year, half)
        all_data.extend(half_data)
        
    df = pd.DataFrame(all_data)
    
    # Validate
    assert len(df) == 156, f"Expected 156 weekly records, got {len(df)}"
    assert (df['Grid'] == 'Luzon').all(), "Non-Luzon records detected!"
    assert df['Available MW'].notna().all(), "Missing Available MW values!"
    assert df['Demand MW'].notna().all(), "Missing Demand MW values!"
    
    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"Successfully saved {len(df)} records to {OUTPUT_CSV}")
    
    # Display summary
    print("\nSummary Statistics of Extracted Outlook Data:")
    for yr in [2024, 2025, 2026]:
        sub = df[df['Year'] == yr]
        print(f"Year {yr} ({len(sub)} weeks):")
        print(f"  Available Capacity (MW): Min={sub['Available MW'].min():.1f}, Mean={sub['Available MW'].mean():.1f}, Max={sub['Available MW'].max():.1f}")
        print(f"  Peak Demand (MW):        Min={sub['Demand MW'].min():.1f}, Mean={sub['Demand MW'].mean():.1f}, Max={sub['Demand MW'].max():.1f}")
        print(f"  Operating Margin (MW):   Min={sub['Operating Margin MW'].min():.1f}, Mean={sub['Operating Margin MW'].mean():.1f}, Max={sub['Operating Margin MW'].max():.1f}")
        print(f"  Planned Outages Derived: Min={sub['Planned Outage Derived MW'].min():.1f}, Max={sub['Planned Outage Derived MW'].max():.1f}")

if __name__ == '__main__':
    main()
