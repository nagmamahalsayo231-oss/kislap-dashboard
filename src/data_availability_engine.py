"""
src/data_availability_engine.py
KISLAP: Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts

Step 19.2: Centralized Data Availability, Pipeline Health, & Status Engine
Geographic Scope: LUZON GRID ONLY (NCR, CAR, Region I to V, and MIMAROPA Off-Grid)
Strict Exclusion: Visayas Grid and Mindanao Grid

This module provides:
1. Standardized 7-tier data availability classification:
   - AVAILABLE: Verified, usable records exist.
   - PARTIALLY AVAILABLE: Some required info exists, but coverage is incomplete.
   - STALE DATA: Records exist but are older than the defined freshness requirement.
   - DATA NOT AVAILABLE: No usable records or accessible automated feed exists.
   - INSUFFICIENT DATA: Records exist but do not meet requirements for intended analysis (e.g., N < 30).
   - INVALID DATA: Records fail validation (schema errors, missing keys, out-of-bounds values).
   - UNVERIFIED DATA: Source or authenticity has not been verified against official standards.
2. Configurable Freshness Requirements by Dataset Type.
3. Centralized Registry of all 16 dashboard page datasets.
4. Informative, actionable explanations replacing generic "Data Not Available" messages.
5. Reusable, robust CSV import validation with automatic backups and provenance tracking.
6. Streamlit UI components for data status badges, callouts, and audit summaries.
"""

import os
import sys
import io
import shutil
import datetime
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd

# Setup module paths
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SRC_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, "cleaned_datasets")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

# ---------------------------------------------------------------------------
# Standard Classification Constants
# ---------------------------------------------------------------------------

STATUS_AVAILABLE = "AVAILABLE"
STATUS_PARTIALLY_AVAILABLE = "PARTIALLY AVAILABLE"
STATUS_STALE_DATA = "STALE DATA"
STATUS_DATA_NOT_AVAILABLE = "DATA NOT AVAILABLE"
STATUS_INSUFFICIENT_DATA = "INSUFFICIENT DATA"
STATUS_INVALID_DATA = "INVALID DATA"
STATUS_UNVERIFIED_DATA = "UNVERIFIED DATA"

VALID_STATUSES = [
    STATUS_AVAILABLE,
    STATUS_PARTIALLY_AVAILABLE,
    STATUS_STALE_DATA,
    STATUS_DATA_NOT_AVAILABLE,
    STATUS_INSUFFICIENT_DATA,
    STATUS_INVALID_DATA,
    STATUS_UNVERIFIED_DATA
]

STATUS_COLORS = {
    STATUS_AVAILABLE: {"text": "#10B981", "bg": "rgba(16, 185, 129, 0.15)", "border": "#10B981"},
    STATUS_PARTIALLY_AVAILABLE: {"text": "#F59E0B", "bg": "rgba(245, 158, 11, 0.15)", "border": "#F59E0B"},
    STATUS_STALE_DATA: {"text": "#F59E0B", "bg": "rgba(245, 158, 11, 0.15)", "border": "#F59E0B"},
    STATUS_DATA_NOT_AVAILABLE: {"text": "#64748B", "bg": "rgba(100, 116, 139, 0.15)", "border": "#64748B"},
    STATUS_INSUFFICIENT_DATA: {"text": "#EF4444", "bg": "rgba(239, 68, 68, 0.15)", "border": "#EF4444"},
    STATUS_INVALID_DATA: {"text": "#EF4444", "bg": "rgba(239, 68, 68, 0.15)", "border": "#EF4444"},
    STATUS_UNVERIFIED_DATA: {"text": "#A855F7", "bg": "rgba(168, 85, 247, 0.15)", "border": "#A855F7"}
}

# ---------------------------------------------------------------------------
# Configurable Freshness Requirements by Dataset Granularity
# ---------------------------------------------------------------------------

DEFAULT_FRESHNESS_DAYS = {
    "realtime_telemetry": 7,       # Live SCADA, real-time weather, active brownouts
    "daily_generation": 14,        # Daily MWh dispatch logs
    "weekly_outlook": 30,          # NGCP weekly capacity & reserve outlooks
    "monthly_delivery": 90,        # ERC & DU monthly sales and wheeling deliveries
    "monthly_loss": 90,            # Transmission wheeling system loss reports
    "monthly_peak": 90,            # Monthly coincident system peaks
    "annual_capacity": 730,        # DOE annual power statistics bulletins (2-year publication lag)
    "annual_peak": 730,            # Annual official coincident peak registry
    "genco_portfolio": 730,        # ERC Certificate of Compliance (COC) registries
    "plant_registry": 730,         # DOE registered power plants master list
    "climatological_normals": 3650 # 30-year climate standard normals (1991–2020)
}

# ---------------------------------------------------------------------------
# Centralized Dataset Catalog & Specification
# ---------------------------------------------------------------------------

DATASET_CATALOG: Dict[str, Dict[str, Any]] = {
    "hourly_demand_long": {
        "filename": "luzon_hourly_demand_long_2013_2025.csv",
        "name": "Luzon Hourly SCADA Demand (Long Format)",
        "granularity": "hourly_scada",
        "freshness_type": "monthly_delivery",
        "min_records": 1000,
        "date_column": "Date",
        "required_columns": ["Date", "Hour", "Demand_MW", "Year", "Month", "Grid"],
        "geographic_scope": "Luzon Grid Only",
        "source": "NGCP System Operations SCADA Telemetry Archive",
        "source_url": "https://www.ngcp.ph",
        "nature": "Historical Actual Telemetry",
        "dashboard_modules": ["⚡ Electricity Demand Monitoring", "🔮 Electricity Demand Forecasting", "🔮 Integrated Shortage & Interruption Prediction"],
        "description": "Continuous hourly SCADA electricity demand records across Luzon from 2013-01-01 to 2025-12-31.",
        "explanation_missing": "Verified continuous hourly SCADA electricity demand telemetry is unavailable for this date range.",
        "recommended_action": "Import verified hourly SCADA demand CSV from NGCP System Operations."
    },
    "hourly_demand_wide": {
        "filename": "luzon_hourly_demand_wide_2013_2025.csv",
        "name": "Luzon Hourly SCADA Demand (Wide 24-Hour Format)",
        "granularity": "hourly_scada",
        "freshness_type": "monthly_delivery",
        "min_records": 100,
        "date_column": "Date",
        "required_columns": ["Date", "Grid", "H01", "H24", "Daily_Max_MW", "Daily_Min_MW", "Daily_Mean_MW", "Daily_Total_MWh"],
        "geographic_scope": "Luzon Grid Only",
        "source": "NGCP System Operations SCADA Telemetry Archive",
        "source_url": "https://www.ngcp.ph",
        "nature": "Historical Actual Telemetry",
        "dashboard_modules": ["⚡ Electricity Demand Monitoring"],
        "description": "Daily aggregated records with 24 individual hourly load columns.",
        "explanation_missing": "Daily 24-hour demand matrix records are currently unavailable.",
        "recommended_action": "Ingest processed daily wide-format telemetry from the NGCP archive."
    },
    "generation_capacity": {
        "filename": "luzon_generation_capacity_by_technology_2003_2025.csv",
        "name": "Luzon Generation Capacity by Fuel Technology",
        "granularity": "annual_capacity",
        "freshness_type": "annual_capacity",
        "min_records": 50,
        "date_column": "Year",
        "required_columns": ["Year", "Capacity_Type", "Grid_Connection", "Technology", "Capacity_MW"],
        "geographic_scope": "Luzon Grid Only (On-Grid & Off-Grid Isolated)",
        "source": "DOE Power Statistics & EPIMB Annual Capacity Bulletins",
        "source_url": "https://www.doe.gov.ph/electric-power/power-statistics",
        "nature": "Official Benchmark Capacity",
        "dashboard_modules": ["📊 Executive Overview", "🌱 Power Generation and Supply", "🚨 Grid Alert Center", "🛠️ Power Shortage Simulator", "📈 Electricity Supply Forecasting & Reserves"],
        "description": "Official installed nameplate and dependable capacities broken down by technology (Coal, Gas, Hydro, Geothermal, Solar, Wind, Biomass, Oil).",
        "explanation_missing": "Official annual generation capacity statistics by fuel technology are missing from the repository.",
        "recommended_action": "Download and import the latest official DOE EPIMB Power Statistics capacity table."
    },
    "regional_energy_delivery_monthly": {
        "filename": "luzon_energy_delivery_monthly_2013_2025.csv",
        "name": "Luzon Regional Energy Delivery (Monthly)",
        "granularity": "monthly_delivery",
        "freshness_type": "monthly_delivery",
        "min_records": 500,
        "date_column": "Year",
        "required_columns": ["Year", "Month_Number", "Geographic_Entity", "Energy_Delivery_MWh", "Hierarchy_Category"],
        "geographic_scope": "Luzon Administrative Regions & Franchise Areas",
        "source": "DOE EPIMB & Distribution Utility Wheeling Summaries",
        "source_url": "https://www.doe.gov.ph",
        "nature": "Historical Actual Energy Delivery",
        "dashboard_modules": ["🗺️ Regional Electricity Analytics", "🏛️ Provincial Electricity Monitoring"],
        "description": "Metered monthly MWh energy delivery across NCR, CAR, Region I–V, and major franchise zones.",
        "explanation_missing": "Regional electricity delivery records are unavailable for the selected operational scope.",
        "recommended_action": "Upload verified regional billing records compiled by DOE EPIMB."
    },
    "regional_energy_delivery_annual": {
        "filename": "luzon_energy_delivery_annual_summary_2013_2025.csv",
        "name": "Luzon Regional Energy Delivery (Annual Summary)",
        "granularity": "monthly_delivery",
        "freshness_type": "annual_capacity",
        "min_records": 30,
        "date_column": "Year",
        "required_columns": ["Year", "Geographic_Entity", "Annual_Energy_Delivery_MWh", "Hierarchy_Category"],
        "geographic_scope": "Luzon Administrative Regions",
        "source": "DOE EPIMB Annual Energy Synthesis",
        "source_url": "https://www.doe.gov.ph",
        "nature": "Historical Actual Energy Delivery",
        "dashboard_modules": ["🗺️ Regional Electricity Analytics"],
        "description": "Annual GWh energy sales and off-take across Luzon administrative regions.",
        "explanation_missing": "Annual regional energy delivery totals are not available in the database.",
        "recommended_action": "Re-aggregate monthly delivery records or ingest DOE annual regional summaries."
    },
    "system_peak_monthly": {
        "filename": "luzon_system_peak_monthly_2008_2026.csv",
        "name": "Luzon Coincident Monthly System Peak Demand",
        "granularity": "monthly_peak",
        "freshness_type": "monthly_peak",
        "min_records": 50,
        "date_column": "Year",
        "required_columns": ["Year", "Month_Number", "Peak_Demand_MW", "Grid"],
        "geographic_scope": "Luzon Grid Only",
        "source": "NGCP System Operations Historical Peak Records",
        "source_url": "https://www.ngcp.ph",
        "nature": "Historical Actual Monthly Peaks",
        "dashboard_modules": ["⚡ Electricity Demand Monitoring"],
        "description": "Coincident monthly peak demand (MW) and timestamp logs from 2008 onwards.",
        "explanation_missing": "Coincident monthly system peak demand records are missing.",
        "recommended_action": "Import NGCP monthly peak demand bulletin."
    },
    "system_peak_annual": {
        "filename": "luzon_system_peak_annual_summary_2008_2026.csv",
        "name": "Luzon Annual System Peak Demand Summary",
        "granularity": "annual_peak",
        "freshness_type": "annual_peak",
        "min_records": 10,
        "date_column": "Year",
        "required_columns": ["Year", "Annual_Peak_Demand_MW", "Occurrence_Date", "Grid"],
        "geographic_scope": "Luzon Grid Only",
        "source": "NGCP System Operations Annual Peak Bulletins",
        "source_url": "https://www.ngcp.ph",
        "nature": "Historical Actual Annual Peaks & Projections",
        "dashboard_modules": ["📊 Executive Overview", "🚨 Grid Alert Center", "🛠️ Power Shortage Simulator"],
        "description": "All-time and annual peak demand records including official dates and growth rates.",
        "explanation_missing": "Annual system peak demand registry is unavailable.",
        "recommended_action": "Load verified NGCP peak demand registry."
    },
    "system_loss_monthly": {
        "filename": "luzon_transmission_system_loss_monthly_2013_2026.csv",
        "name": "Luzon Transmission System Loss (Monthly)",
        "granularity": "monthly_loss",
        "freshness_type": "monthly_loss",
        "min_records": 50,
        "date_column": "Year",
        "required_columns": ["Year", "Month_Number", "System_Loss_Pct", "Grid"],
        "geographic_scope": "Luzon Transmission Grid",
        "source": "ERC Transmission Wheeling Reports / NGCP Loss Telemetry",
        "source_url": "https://www.erc.gov.ph",
        "nature": "Historical Actual Transmission Loss",
        "dashboard_modules": ["📊 Executive Overview"],
        "description": "Monthly high-voltage transmission losses (%) evaluated against ERC statutory caps (2.75%).",
        "explanation_missing": "Transmission wheeling system loss records are missing.",
        "recommended_action": "Import ERC transmission wheeling compliance reports."
    },
    "weekly_supply_outlook": {
        "filename": "luzon_weekly_supply_outlook.csv",
        "name": "Luzon Weekly Supply-Demand Outlook (156 Weeks)",
        "granularity": "weekly_outlook",
        "freshness_type": "weekly_outlook",
        "min_records": 52,
        "date_column": "Start Date",
        "required_columns": ["Year", "Week", "Start Date", "Dependable MW", "Available MW", "Planned Outage Derived MW", "Demand MW"],
        "geographic_scope": "Luzon Grid Only",
        "source": "DOE & NGCP Grid Operating and Maintenance Program (GOMP)",
        "source_url": "https://www.doe.gov.ph",
        "nature": "Official Regulatory Outlook",
        "dashboard_modules": ["📈 Electricity Supply Forecasting & Reserves", "🌡️ External Factors & Supply Constraints", "🔮 Integrated Shortage & Interruption Prediction"],
        "description": "52-week rolling forward dependable capacity, planned generator maintenance, and projected available supply envelopes.",
        "explanation_missing": "The official 156-week supply-demand forward outlook is missing from the repository.",
        "recommended_action": "Download and parse the latest DOE/NGCP GOMP weekly supply schedule."
    },
    "genco_portfolio": {
        "filename": "luzon_genco_capacity_portfolio.csv",
        "name": "Luzon GenCo Capacity & Corporate Market Share Portfolio",
        "granularity": "genco_portfolio",
        "freshness_type": "genco_portfolio",
        "min_records": 20,
        "date_column": "Source_Publication_Date",
        "required_columns": ["Generation_Company", "Power_Plant", "Province", "Technology", "Installed_Capacity_MW", "Dependable_Capacity_MW"],
        "geographic_scope": "Luzon Generation Fleet",
        "source": "ERC Certificate of Compliance (COC) Registry & DOE Power Plant Statistics",
        "source_url": "https://www.erc.gov.ph",
        "nature": "Official Regulatory Registry",
        "dashboard_modules": ["🌡️ External Factors & Supply Constraints", "🔮 Integrated Shortage & Interruption Prediction"],
        "description": "Aggregated dependable and installed capacity shares for major generation conglomerates (San Miguel, First Gen, Aboitiz, Team Energy, ACEN).",
        "explanation_missing": "GenCo corporate market share records are not available.",
        "recommended_action": "Ingest audited ERC market share and generation portfolio table."
    },
    "power_plant_registry": {
        "filename": "luzon_power_plant_registry.csv",
        "name": "Luzon Power Plant Master Registry (38 Plants)",
        "granularity": "plant_registry",
        "freshness_type": "plant_registry",
        "min_records": 30,
        "date_column": "source_date",
        "required_columns": ["plant_id", "plant_name", "generation_company", "fuel_type", "dependable_capacity_mw", "province", "latitude", "longitude"],
        "geographic_scope": "Strictly Luzon (38 Plants across 8 Regions)",
        "source": "DOE EPIMB Registered Power Plants & ERC Registry",
        "source_url": "https://www.doe.gov.ph",
        "nature": "Audited Infrastructure Baseline",
        "dashboard_modules": ["🏛️ Provincial Electricity Monitoring", "🗺️ Interactive Geospatial Intelligence Map", "🏭 Daily GenCo & Power Plant Monitoring"],
        "description": "38 verified major power generation facilities across Luzon with GPS coordinates and technical specifications.",
        "explanation_missing": "Master power plant registry is missing or incomplete.",
        "recommended_action": "Re-populate the 38-plant master baseline from audited DOE EPIMB records."
    },
    "weather_monthly_normals": {
        "filename": "luzon_weather_monthly_normals_pagasa.csv",
        "name": "PAGASA 1991–2020 Climatological Standard Normals",
        "granularity": "climatological_normals",
        "freshness_type": "climatological_normals",
        "min_records": 72,
        "date_column": "Month",
        "required_columns": ["Station", "Month", "Mean_Temp_C", "Max_Temp_C", "Relative_Humidity_Pct", "Rainfall_mm"],
        "geographic_scope": "6 Synoptic Stations across Luzon",
        "source": "PAGASA Climatology & Agrometeorology Division",
        "source_url": "https://www.pagasa.dost.gov.ph",
        "nature": "Official Climatological Normal Baseline",
        "dashboard_modules": ["🌡️ External Factors & Supply Constraints", "🏛️ Provincial Electricity Monitoring", "🗺️ Interactive Geospatial Intelligence Map", "🌦️ Weather & Heat Intelligence", "🔮 Integrated Shortage & Interruption Prediction"],
        "description": "30-year climatological normal baselines (1991–2020) for Science Garden (QC), Clark, Subic, Sangley Point, Infanta, and Legazpi.",
        "explanation_missing": "PAGASA 30-year climatological normals are missing from the repository.",
        "recommended_action": "Download and ingest official PAGASA 1991–2020 Climatological Standard Normals dataset."
    },
    "power_interruptions": {
        "filename": "luzon_power_interruptions.csv",
        "name": "Luzon Historical Feeder Power Interruptions Registry",
        "granularity": "realtime_telemetry",
        "freshness_type": "realtime_telemetry",
        "min_records": 30, # Requires >= 30 records for valid ML modeling
        "date_column": "Start_DateTime",
        "required_columns": ["Event_ID", "Start_DateTime", "End_DateTime", "Duration_Minutes", "Province", "Distribution_Utility", "Affected_Customers", "Interruption_Cause"],
        "geographic_scope": "Luzon Distribution Utilities & Cooperatives",
        "source": "ERC Distribution Utility Reliability Logs / DU Feeder Reports",
        "source_url": "https://www.erc.gov.ph",
        "nature": "Historical Utility Event Logs",
        "dashboard_modules": ["⚡ Power Interruption Analytics & Risk Prediction"],
        "description": "Relational feeder-level interruption logs recording customer impacts, outage durations, and fault causes.",
        "explanation_missing": "Insufficient verified historical interruption records are available to train and validate a reliable prediction model. The system can still display verified reported incidents and available historical summaries.",
        "recommended_action": "Upload verified utility feeder outage records (Meralco, electric coops, or ERC reliability logs) using the CSV Import Gateway."
    },
    "current_brownout_reports": {
        "filename": "luzon_current_brownout_reports.csv",
        "name": "Luzon Active Current Brownout Incident Feed",
        "granularity": "realtime_telemetry",
        "freshness_type": "realtime_telemetry",
        "min_records": 1,
        "date_column": "report_timestamp",
        "required_columns": ["report_id", "distribution_utility", "province", "municipality", "affected_customers", "interruption_status", "start_datetime"],
        "geographic_scope": "Luzon Distribution Utilities Only",
        "source": "Verified Utility Incident Management Systems (Meralco, Electric Coops)",
        "source_url": "https://www.meralco.com.ph",
        "nature": "Real-Time Verified Incident Reports",
        "dashboard_modules": ["⚡ Current Brownout Monitoring", "🗺️ Interactive Geospatial Intelligence Map", "🔮 Integrated Shortage & Interruption Prediction"],
        "description": "Active power interruption advisories, circuit trip alerts, and planned maintenance notices.",
        "explanation_missing": "NO VERIFIED CURRENT OUTAGE REPORTS AVAILABLE. Live telemetry integration with regional utility dispatchers is currently pending. Demonstration benchmark records are safely quarantined.",
        "recommended_action": "Submit verified distribution utility outage notices via the Outage Incident Intake Portal."
    },
    "daily_power_generation": {
        "filename": "luzon_daily_power_generation.csv",
        "name": "Luzon Power Plant Metered Daily Generation Records",
        "granularity": "daily_generation",
        "freshness_type": "daily_generation",
        "min_records": 38,
        "date_column": "date",
        "required_columns": ["record_id", "plant_id", "plant_name", "date", "actual_generation_mwh", "available_capacity_mw", "dependable_capacity_mw"],
        "geographic_scope": "Luzon Grid Generation Assets Only",
        "source": "IEMOP Wholesale Electricity Spot Market (WESM) Metered Quantities",
        "source_url": "https://www.iemop.ph",
        "nature": "Actual Metered Daily Generation",
        "dashboard_modules": ["🏭 Daily GenCo & Power Plant Monitoring"],
        "description": "Actual metered daily MWh generation, hourly equivalent output, and capacity utilization rates for Luzon power plants.",
        "explanation_missing": "Verified daily generation records are currently unavailable for this monitoring period. Installed and dependable capacity information remains available. Import verified daily generation records to activate this analysis.",
        "recommended_action": "Upload metered generation MWh dispatch files from IEMOP WESM market participant portals."
    },
    "weather_observations": {
        "filename": "luzon_weather_observations.csv",
        "name": "PAGASA Synoptic Weather Station Actual Observations",
        "granularity": "realtime_telemetry",
        "freshness_type": "realtime_telemetry",
        "min_records": 6,
        "date_column": "observation_datetime",
        "required_columns": ["observation_id", "station_id", "station_name", "observation_datetime", "temperature_c", "relative_humidity_percent", "heat_index_c"],
        "geographic_scope": "6 Synoptic Stations Across Luzon",
        "source": "PAGASA Synoptic Observation Network",
        "source_url": "https://www.pagasa.dost.gov.ph",
        "nature": "Real-Time Ground Weather Observations",
        "dashboard_modules": ["🌦️ Weather & Heat Intelligence"],
        "description": "Ground weather observations (temperature, humidity, wind, rainfall, computed heat index).",
        "explanation_missing": "Verified real-time automated weather station observations are currently unavailable. The system actively utilizes verified 30-year PAGASA climatological normals for thermal demand baselines.",
        "recommended_action": "Import verified synoptic weather station observation CSV or connect authorized PAGASA telemetry pipe."
    },
    "weather_forecasts": {
        "filename": "luzon_weather_forecasts.csv",
        "name": "PAGASA Public Weather Forecast Bulletins",
        "granularity": "realtime_telemetry",
        "freshness_type": "realtime_telemetry",
        "min_records": 6,
        "date_column": "forecast_datetime",
        "required_columns": ["forecast_id", "station_id", "station_name", "forecast_datetime", "forecast_temperature_c", "forecast_heat_index_c", "forecast_rainfall_mm"],
        "geographic_scope": "Luzon Meteorological Zones",
        "source": "PAGASA Weather Division Public Forecasts",
        "source_url": "https://www.pagasa.dost.gov.ph",
        "nature": "Short-Term Meteorological Projections",
        "dashboard_modules": ["🌦️ Weather & Heat Intelligence"],
        "description": "Official 1-to-5 day forward weather and heat index projections issued by PAGASA.",
        "explanation_missing": "Forecasting is unavailable because the required forward meteorological observations do not meet the model's validation requirements.",
        "recommended_action": "Ingest official PAGASA 5-day regional weather forecast bulletins."
    }
}


# ---------------------------------------------------------------------------
# Core Evaluation Engine
# ---------------------------------------------------------------------------

def evaluate_dataset(
    dataset_key: str,
    custom_freshness_days: Optional[int] = None,
    data_dir: str = DATA_DIR
) -> Dict[str, Any]:
    """
    Evaluates the availability, freshness, schema, and statistical sufficiency
    of a specific dataset from the master catalog.
    
    Returns structured audit result dictionary.
    """
    if dataset_key not in DATASET_CATALOG:
        return {
            "dataset_key": dataset_key,
            "status": STATUS_INVALID_DATA,
            "record_count": 0,
            "latest_date": "N/A",
            "geographic_coverage": "Unknown",
            "source": "Unknown",
            "last_checked": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "explanation": f"Dataset key '{dataset_key}' is not registered in the KISLAP master data catalog.",
            "recommended_action": "Register the dataset specification in src/data_availability_engine.py.",
            "is_usable": False
        }

    spec = DATASET_CATALOG[dataset_key]
    filename = spec["filename"]
    filepath = os.path.join(data_dir, filename)

    now = datetime.datetime.now()
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")

    # 1. File existence check
    if not os.path.exists(filepath):
        return {
            "dataset_key": dataset_key,
            "dataset_name": spec["name"],
            "filename": filename,
            "status": STATUS_DATA_NOT_AVAILABLE,
            "record_count": 0,
            "latest_date": "N/A",
            "geographic_coverage": spec["geographic_scope"],
            "source": spec["source"],
            "last_checked": now_str,
            "explanation": f"Physical data file '{filename}' is missing from '{data_dir}'.",
            "recommended_action": spec["recommended_action"],
            "is_usable": False
        }

    # 2. File read and schema inspection
    try:
        df = pd.read_csv(filepath)
    except Exception as e:
        return {
            "dataset_key": dataset_key,
            "dataset_name": spec["name"],
            "filename": filename,
            "status": STATUS_INVALID_DATA,
            "record_count": 0,
            "latest_date": "N/A",
            "geographic_coverage": spec["geographic_scope"],
            "source": spec["source"],
            "last_checked": now_str,
            "explanation": f"Failed to parse CSV file: {str(e)}.",
            "recommended_action": "Check file encoding and delimiter format.",
            "is_usable": False
        }

    record_count = len(df)

    # 3. Check for empty template files
    if record_count == 0:
        return {
            "dataset_key": dataset_key,
            "dataset_name": spec["name"],
            "filename": filename,
            "status": STATUS_DATA_NOT_AVAILABLE,
            "record_count": 0,
            "latest_date": "N/A",
            "geographic_coverage": spec["geographic_scope"],
            "source": spec["source"],
            "last_checked": now_str,
            "explanation": spec["explanation_missing"],
            "recommended_action": spec["recommended_action"],
            "is_usable": False
        }

    # 4. Schema and required columns check
    missing_cols = [c for c in spec["required_columns"] if c not in df.columns]
    if missing_cols:
        return {
            "dataset_key": dataset_key,
            "dataset_name": spec["name"],
            "filename": filename,
            "status": STATUS_INVALID_DATA,
            "record_count": record_count,
            "latest_date": "N/A",
            "geographic_coverage": spec["geographic_scope"],
            "source": spec["source"],
            "last_checked": now_str,
            "explanation": f"Dataset is missing required columns: {missing_cols}.",
            "recommended_action": f"Align CSV header with required schema: {spec['required_columns']}.",
            "is_usable": False
        }

    # 5. Extract latest available date
    latest_date_str = "Available"
    date_col = spec.get("date_column")
    latest_dt = None

    if date_col and date_col in df.columns:
        valid_dates = df[date_col].dropna()
        if not valid_dates.empty:
            try:
                # Check for integer year columns first (e.g. 2003 - 2026)
                num_vals = pd.to_numeric(valid_dates, errors='coerce')
                if date_col.lower() == "year" or (num_vals.notna().all() and (num_vals >= 1900).all() and (num_vals <= 2100).all()):
                    max_yr = int(num_vals.max())
                    latest_dt = datetime.datetime(max_yr, 12, 31)
                    latest_date_str = str(max_yr)
                elif date_col.lower() == "month" and (num_vals.notna().all() and (num_vals >= 1).all() and (num_vals <= 12).all()):
                    # Climatological 30-year monthly normals
                    latest_date_str = "30-Year Normal Baseline (1991–2020)"
                    latest_dt = datetime.datetime(2020, 12, 31)
                else:
                    # Parse as standard datetime
                    dt_series = pd.to_datetime(valid_dates, errors='coerce')
                    valid_dt_series = dt_series.dropna()
                    if not valid_dt_series.empty:
                        latest_dt = valid_dt_series.max()
                        latest_date_str = latest_dt.strftime("%Y-%m-%d")
                    else:
                        latest_date_str = str(valid_dates.iloc[-1])
            except Exception:
                latest_date_str = str(valid_dates.iloc[-1])

    # 6. Statistical Sufficiency Check (e.g. N >= min_records)
    min_req = spec.get("min_records", 1)
    if record_count < min_req:
        return {
            "dataset_key": dataset_key,
            "dataset_name": spec["name"],
            "filename": filename,
            "status": STATUS_INSUFFICIENT_DATA,
            "record_count": record_count,
            "min_required_records": min_req,
            "latest_date": latest_date_str,
            "geographic_coverage": spec["geographic_scope"],
            "source": spec["source"],
            "last_checked": now_str,
            "explanation": (
                f"Dataset contains {record_count} verified record(s), which is insufficient for the intended analysis "
                f"(requires minimum N ≥ {min_req})."
            ),
            "recommended_action": f"Accumulate at least {min_req} verified records before activating predictive models.",
            "is_usable": False
        }

    # 7. Freshness / Staleness Evaluation
    freshness_window = custom_freshness_days or DEFAULT_FRESHNESS_DAYS.get(spec["freshness_type"], 90)
    if latest_dt is not None:
        age_days = (now - latest_dt).days
        if age_days > freshness_window:
            return {
                "dataset_key": dataset_key,
                "dataset_name": spec["name"],
                "filename": filename,
                "status": STATUS_STALE_DATA,
                "record_count": record_count,
                "latest_date": latest_date_str,
                "age_days": age_days,
                "freshness_threshold_days": freshness_window,
                "geographic_coverage": spec["geographic_scope"],
                "source": spec["source"],
                "last_checked": now_str,
                "explanation": (
                    f"Records conclude at {latest_date_str} ({age_days} days old), which exceeds the "
                    f"configured freshness threshold of {freshness_window} days for {spec['freshness_type']}."
                ),
                "recommended_action": f"Update dataset with latest {spec['freshness_type']} releases from {spec['source']}.",
                "is_usable": True # Stale data is usable with historical disclaimers
            }

    # 8. Clean, Fully Available Dataset
    return {
        "dataset_key": dataset_key,
        "dataset_name": spec["name"],
        "filename": filename,
        "status": STATUS_AVAILABLE,
        "record_count": record_count,
        "latest_date": latest_date_str,
        "geographic_coverage": spec["geographic_scope"],
        "source": spec["source"],
        "source_url": spec["source_url"],
        "nature": spec["nature"],
        "dashboard_modules": spec["dashboard_modules"],
        "last_checked": now_str,
        "explanation": f"Verified usable records available ({record_count:,} rows). Latest observation: {latest_date_str}.",
        "recommended_action": "Maintain routine ingestion and validation cycles.",
        "is_usable": True
    }


# ---------------------------------------------------------------------------
# Comprehensive Audit Runner
# ---------------------------------------------------------------------------

def audit_all_datasets(data_dir: str = DATA_DIR) -> Dict[str, Dict[str, Any]]:
    """Runs a complete audit across all datasets in DATASET_CATALOG."""
    results = {}
    for key in DATASET_CATALOG:
        results[key] = evaluate_dataset(key, data_dir=data_dir)
    return results


def get_dataset_inventory_df(data_dir: str = DATA_DIR) -> pd.DataFrame:
    """Returns a consolidated tabular summary dataframe of all audited datasets."""
    results = audit_all_datasets(data_dir=data_dir)
    rows = []
    for key, r in results.items():
        spec = DATASET_CATALOG[key]
        rows.append({
            "Dataset Key": key,
            "Dataset Name": r.get("dataset_name", spec["name"]),
            "File Name": spec["filename"],
            "Status": r["status"],
            "Record Count": r.get("record_count", 0),
            "Latest Date": r.get("latest_date", "N/A"),
            "Geographic Coverage": r.get("geographic_coverage", spec["geographic_scope"]),
            "Source Agency": r.get("source", spec["source"]),
            "Nature": spec.get("nature", "Historical"),
            "Is Usable": r.get("is_usable", False)
        })
    return pd.DataFrame(rows)


def get_module_data_status(page_name: str, data_dir: str = DATA_DIR) -> Dict[str, Any]:
    """Evaluates aggregate data readiness for a specific dashboard page."""
    audit = audit_all_datasets(data_dir=data_dir)
    page_datasets = []

    for key, spec in DATASET_CATALOG.items():
        if page_name in spec["dashboard_modules"]:
            page_datasets.append(audit[key])

    if not page_datasets:
        return {
            "page_name": page_name,
            "overall_status": STATUS_AVAILABLE,
            "datasets": [],
            "message": "All required analytical inputs are verified."
        }

    statuses = [d["status"] for d in page_datasets]

    if all(s == STATUS_AVAILABLE for s in statuses):
        overall = STATUS_AVAILABLE
    elif any(s == STATUS_INVALID_DATA for s in statuses):
        overall = STATUS_INVALID_DATA
    elif any(s == STATUS_DATA_NOT_AVAILABLE for s in statuses):
        # If some are available and some not available
        if any(s == STATUS_AVAILABLE for s in statuses):
            overall = STATUS_PARTIALLY_AVAILABLE
        else:
            overall = STATUS_DATA_NOT_AVAILABLE
    elif any(s == STATUS_INSUFFICIENT_DATA for s in statuses):
        overall = STATUS_INSUFFICIENT_DATA
    elif any(s == STATUS_STALE_DATA for s in statuses):
        overall = STATUS_STALE_DATA
    else:
        overall = STATUS_PARTIALLY_AVAILABLE

    return {
        "page_name": page_name,
        "overall_status": overall,
        "datasets": page_datasets,
        "dataset_count": len(page_datasets)
    }


# ---------------------------------------------------------------------------
# Robust CSV Ingestion & Validation Gateway (Task 7)
# ---------------------------------------------------------------------------

def validate_csv_intake(
    file_or_content: Union[str, bytes, io.BytesIO],
    dataset_key: str,
    source_metadata: Optional[Dict[str, str]] = None
) -> Dict[str, Any]:
    """
    Validates a submitted CSV against the master schema requirements:
    1. Parsing check
    2. Column presence and name matching
    3. Date format validation
    4. Geographic boundary enforcement (Luzon only)
    5. Duplicate row detection
    6. Non-fabrication & source attribution check
    
    Returns structured validation report without modifying physical files.
    """
    if dataset_key not in DATASET_CATALOG:
        return {
            "success": False,
            "error": f"Unknown dataset key: '{dataset_key}'.",
            "error_details": [f"Key '{dataset_key}' is not registered in the KISLAP master catalog."]
        }

    spec = DATASET_CATALOG[dataset_key]
    errors = []
    warnings = []

    # 1. Parse CSV
    try:
        if isinstance(file_or_content, bytes):
            df = pd.read_csv(io.BytesIO(file_or_content))
        elif isinstance(file_or_content, str):
            if os.path.exists(file_or_content):
                df = pd.read_csv(file_or_content)
            else:
                df = pd.read_csv(io.StringIO(file_or_content))
        elif hasattr(file_or_content, "read"):
            df = pd.read_csv(file_or_content)
        else:
            return {"success": False, "error": "Invalid file input format.", "error_details": []}
    except Exception as e:
        return {"success": False, "error": f"CSV parse error: {str(e)}", "error_details": [str(e)]}

    total_rows = len(df)
    if total_rows == 0:
        return {
            "success": False,
            "error": "The uploaded CSV file contains zero rows of data.",
            "error_details": ["Header-only or empty file submitted."]
        }

    # 2. Required columns check
    missing_cols = [c for c in spec["required_columns"] if c not in df.columns]
    if missing_cols:
        errors.append(f"Missing required column(s): {missing_cols}. Expected: {spec['required_columns']}")

    # 3. Duplicate check
    duplicate_rows = df.duplicated().sum()
    if duplicate_rows > 0:
        warnings.append(f"Found {duplicate_rows} duplicate record(s) in uploaded file.")

    # 4. Geographic check
    # If Grid column exists, verify Luzon only
    for gcol in ["Grid", "grid", "island_group", "Island_Group"]:
        if gcol in df.columns:
            invalid_grids = df[~df[gcol].astype(str).str.lower().str.contains("luzon", na=False)]
            if not invalid_grids.empty:
                errors.append(
                    f"Strict Luzon scope violation: Found {len(invalid_grids)} rows outside Luzon "
                    f"in column '{gcol}' (e.g. Visayas, Mindanao). These are strictly prohibited in KISLAP."
                )

    # 5. Date validation
    date_col = spec.get("date_column")
    if date_col and date_col in df.columns:
        invalid_dates = pd.to_datetime(df[date_col], errors='coerce').isna()
        if invalid_dates.all():
            # Check if it's integer year
            if not pd.to_numeric(df[date_col], errors='coerce').notna().all():
                errors.append(f"Date column '{date_col}' contains unparseable date/time strings.")
        elif invalid_dates.sum() > 0:
            warnings.append(f"Column '{date_col}' has {invalid_dates.sum()} unparseable date values.")

    # 6. Source Attribution Check
    source_agency = source_metadata.get("source_agency") if source_metadata else None
    if not source_agency:
        warnings.append("No official source agency specified. Records will be tagged as UNVERIFIED pending audit.")

    success = len(errors) == 0
    return {
        "success": success,
        "dataset_key": dataset_key,
        "filename": spec["filename"],
        "total_rows_submitted": total_rows,
        "valid_rows_accepted": total_rows - duplicate_rows if success else 0,
        "duplicate_rows_detected": int(duplicate_rows),
        "errors": errors,
        "warnings": warnings,
        "parsed_columns": df.columns.tolist(),
        "preview_records": df.head(5).to_dict(orient="records") if success else []
    }


def safe_save_csv_intake(
    valid_df: pd.DataFrame,
    dataset_key: str,
    backup: bool = True,
    data_dir: str = DATA_DIR
) -> Dict[str, Any]:
    """
    Safely writes validated records into the target dataset file with automatic backup.
    """
    if dataset_key not in DATASET_CATALOG:
        return {"success": False, "error": f"Unknown dataset key: '{dataset_key}'"}

    spec = DATASET_CATALOG[dataset_key]
    filename = spec["filename"]
    filepath = os.path.join(data_dir, filename)

    # 1. Create backup if file exists
    backup_path = None
    if backup and os.path.exists(filepath):
        os.makedirs(BACKUP_DIR, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"{os.path.splitext(filename)[0]}_{timestamp}.bak"
        backup_path = os.path.join(BACKUP_DIR, backup_filename)
        shutil.copy2(filepath, backup_path)

    # 2. Safe atomic write
    temp_path = f"{filepath}.tmp"
    try:
        valid_df.to_csv(temp_path, index=False)
        if os.path.exists(filepath):
            os.remove(filepath)
        os.rename(temp_path, filepath)
        return {
            "success": True,
            "filepath": filepath,
            "rows_written": len(valid_df),
            "backup_created": backup_path
        }
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return {"success": False, "error": f"Failed to save CSV: {str(e)}"}


# ---------------------------------------------------------------------------
# Streamlit UI Rendering Components (Task 6)
# ---------------------------------------------------------------------------

def render_data_availability_callout(
    dataset_key: str,
    custom_context: str = "",
    container: Optional[Any] = None
) -> None:
    """
    Renders an informative, transparent data availability banner in Streamlit.
    Replaces generic 'Data Not Available' with constructive explanations.
    """
    import streamlit as st
    target = container or st

    eval_result = evaluate_dataset(dataset_key)
    status = eval_result["status"]
    styling = STATUS_COLORS.get(status, STATUS_COLORS[STATUS_DATA_NOT_AVAILABLE])

    # If dataset is fully available, render minimal positive pill or pass
    if status == STATUS_AVAILABLE:
        target.markdown(
            f"""
            <div style="display: inline-flex; align-items: center; gap: 0.5rem; background: {styling['bg']}; 
                        border: 1px solid {styling['border']}; border-radius: 6px; padding: 4px 10px; font-size: 0.75rem; color: {styling['text']};">
                <span>🟢 <b>{eval_result['dataset_name']}</b>: Verified & Available ({eval_result['record_count']:,} records, updated {eval_result['latest_date']})</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        return

    # Informative Explanation Callout Card
    icon = "ℹ️" if status in [STATUS_STALE_DATA, STATUS_PARTIALLY_AVAILABLE] else "🛡️"
    target.markdown(
        f"""
        <div style="background-color: #0C152B; border: 1px solid #1E2D5A; border-left: 5px solid {styling['border']}; 
                    border-radius: 8px; padding: 1rem 1.25rem; margin-bottom: 1.2rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;">
                <div style="font-size: 0.95rem; font-weight: 700; color: #F8FAFC;">
                    {icon} {eval_result.get('dataset_name', dataset_key)}
                </div>
                <span style="background: {styling['bg']}; color: {styling['text']}; border: 1px solid {styling['border']}; 
                             padding: 2px 8px; border-radius: 4px; font-size: 0.72rem; font-weight: 700;">
                    {status}
                </span>
            </div>
            <div style="font-size: 0.85rem; color: #E2E8F0; margin-top: 0.5rem; line-height: 1.5;">
                {eval_result['explanation']}
            </div>
            <div style="font-size: 0.78rem; color: #94A3B8; margin-top: 0.4rem;">
                <b>Official Data Source:</b> {eval_result.get('source', 'Documented Regulatory Source')} |
                <b>Geographic Scope:</b> {eval_result.get('geographic_coverage', 'Luzon Grid Only')}
            </div>
            <div style="background: rgba(255,255,255,0.04); border-radius: 4px; padding: 6px 10px; margin-top: 0.6rem; font-size: 0.78rem; color: #38BDF8;">
                💡 <b>Recommended Action:</b> {eval_result['recommended_action']}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
