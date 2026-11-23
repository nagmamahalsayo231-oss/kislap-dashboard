"""
src/pipeline.py
Data Ingestion & Pipeline Utilities for KISLAP Cleaned Luzon Datasets
"""

import os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cleaned_datasets')

def load_hourly_demand(format='long'):
    """Loads cleaned Luzon hourly demand data (2013-2025). format: 'long' or 'wide'."""
    filename = 'luzon_hourly_demand_long_2013_2025.csv' if format == 'long' else 'luzon_hourly_demand_wide_2013_2025.csv'
    path = os.path.join(DATA_DIR, filename)
    df = pd.read_csv(path)
    df['Date'] = pd.to_datetime(df['Date'])
    return df

def load_regional_energy_delivery(granularity='monthly'):
    """Loads cleaned Luzon regional energy delivery data (2013-2025). granularity: 'monthly' or 'annual'."""
    filename = 'luzon_energy_delivery_monthly_2013_2025.csv' if granularity == 'monthly' else 'luzon_energy_delivery_annual_summary_2013_2025.csv'
    path = os.path.join(DATA_DIR, filename)
    return pd.read_csv(path)

def load_system_peak(granularity='monthly'):
    """Loads cleaned Luzon system peak demand data (2008-2026). granularity: 'monthly' or 'annual'."""
    filename = 'luzon_system_peak_monthly_2008_2026.csv' if granularity == 'monthly' else 'luzon_system_peak_annual_summary_2008_2026.csv'
    path = os.path.join(DATA_DIR, filename)
    return pd.read_csv(path)

def load_system_loss(format='monthly'):
    """Loads cleaned Luzon transmission system loss data (2013-2026). format: 'monthly' or 'wide'."""
    filename = 'luzon_transmission_system_loss_monthly_2013_2026.csv' if format == 'monthly' else 'luzon_transmission_system_loss_wide_2013_2026.csv'
    path = os.path.join(DATA_DIR, filename)
    return pd.read_csv(path)

def load_generation_capacity():
    """Loads cleaned Luzon generation capacity by fuel technology (2003-2025)."""
    path = os.path.join(DATA_DIR, 'luzon_generation_capacity_by_technology_2003_2025.csv')
    return pd.read_csv(path)

if __name__ == '__main__':
    print("Testing data pipeline ingestion...")
    df_h = load_hourly_demand('wide')
    print(f"Hourly Demand: {df_h.shape}")
    df_d = load_regional_energy_delivery('monthly')
    print(f"Energy Delivery: {df_d.shape}")
    df_p = load_system_peak('annual')
    print(f"System Peak: {df_p.shape}")
    df_l = load_system_loss('monthly')
    print(f"System Loss: {df_l.shape}")
    df_c = load_generation_capacity()
    print(f"Generation Capacity: {df_c.shape}")
    print("Pipeline ingestion test passed successfully!")
