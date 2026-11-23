"""
scripts/audit_step12_6.py
Audit script for KISLAP Step 12.6
Inspects:
1. 39 entities' coordinates, capital/administrative centers, and interconnection status.
2. Power plant catalog in cleaned_datasets/luzon_genco_capacity_portfolio.csv.
3. Capacity figures for Batangas, Bataan, Pangasinan, Quezon, Laguna, Sorsogon.
"""

import os
import sys
import pandas as pd

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_DIR, "src"))

from province_monitoring import LUZON_PROVINCES

print(f"Total Luzon Entities: {len(LUZON_PROVINCES)}")
print("-" * 80)
print(f"{'Entity':25} | {'Type':25} | {'Lat':7} | {'Lon':8} | {'Grid Interconnection':30}")
print("-" * 80)
for name, meta in LUZON_PROVINCES.items():
    print(f"{name:25} | {meta.get('entity_type', 'Province'):25} | {meta['lat']:7.4f} | {meta['lon']:8.4f} | {meta['grid_type']:30}")

csv_path = os.path.join(PROJECT_DIR, "cleaned_datasets", "luzon_genco_capacity_portfolio.csv")
df = pd.read_csv(csv_path)
print("\n" + "=" * 80)
print(f"Power Plant Portfolio: {len(df)} records")
print("=" * 80)
print(df[["Power_Plant", "Province", "Installed_Capacity_MW", "Dependable_Capacity_MW", "Grid_Connection"]].to_string())
