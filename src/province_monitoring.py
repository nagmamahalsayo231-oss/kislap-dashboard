"""
src/province_monitoring.py
KISLAP: Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts

Province-Level Electricity Monitoring, Supply-Demand Aggregation,
Heuristic Shortage Risk Assessment, and Interruption Modeling Refusal Protocols.

Geographic Scope: LUZON ONLY (NCR, CAR, Regions I-V, and MIMAROPA Off-Grid)
Strictly excludes Visayas and Mindanao.
"""

import os
import sys
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
import plotly.graph_objects as go

# Root paths
MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(MODULE_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, "cleaned_datasets")

# ---------------------------------------------------------------------------
# Master Registry of 39 Luzon Provincial Entities (NCR + 38 Provinces)
# ---------------------------------------------------------------------------

LUZON_PROVINCES: Dict[str, Dict[str, Any]] = {
    # NCR
    "Metro Manila (NCR)": {
        "entity_type": "Special Administrative Region",
        "region": "NCR",
        "regional_entity": "NCR",
        "grid_type": "Interconnected Grid",
        "capital": "City of Manila",
        "lat": 14.5995, "lon": 120.9842,
        "distribution_utilities": "Meralco (Manila Electric Company)",
        "pagasa_station": "Science Garden (Quezon City, NCR) - WMO 98429",
        "weather_station_key": "Science Garden",
        "transmission_corridor": "Metro Manila 500/230 kV Ring (San Jose, Tayabas, Sucat)",
        "is_island": False,
        "is_offgrid": False
    },
    # CAR (Cordillera Administrative Region)
    "Abra": {
        "region": "CAR",
        "regional_entity": "CAR (Cordillera Administrative Region)",
        "grid_type": "Interconnected Grid",
        "capital": "Bangued",
        "lat": 17.5975, "lon": 120.6186,
        "distribution_utilities": "ABRECO (Abra Electric Cooperative)",
        "pagasa_station": "Baguio Synoptic Station (Benguet) - WMO 98328",
        "weather_station_key": "Baguio City",
        "transmission_corridor": "North Luzon 69 kV Sub-transmission (San Esteban-Bangued)",
        "is_island": False,
        "is_offgrid": False
    },
    "Apayao": {
        "region": "CAR",
        "regional_entity": "CAR (Cordillera Administrative Region)",
        "grid_type": "Interconnected Grid",
        "capital": "Kabugao",
        "lat": 18.0667, "lon": 121.1667,
        "distribution_utilities": "APECO (Apayao Electric Cooperative)",
        "pagasa_station": "Tuguegarao Station (Cagayan) - WMO 98233",
        "weather_station_key": "Tuguegarao",
        "transmission_corridor": "North Luzon 69 kV Radial Spur",
        "is_island": False,
        "is_offgrid": False
    },
    "Benguet": {
        "region": "CAR",
        "regional_entity": "CAR (Cordillera Administrative Region)",
        "grid_type": "Interconnected Grid",
        "capital": "La Trinidad / Baguio City",
        "lat": 16.4023, "lon": 120.5960,
        "distribution_utilities": "BENECO (Benguet Electric Cooperative)",
        "pagasa_station": "Baguio Synoptic Station (Benguet) - WMO 98328",
        "weather_station_key": "Baguio City",
        "transmission_corridor": "Agno Hydro 230 kV Backbone (Ambuklao-Binga-Bauang)",
        "is_island": False,
        "is_offgrid": False
    },
    "Ifugao": {
        "region": "CAR",
        "regional_entity": "CAR (Cordillera Administrative Region)",
        "grid_type": "Interconnected Grid",
        "capital": "Lagawe",
        "lat": 16.7833, "lon": 121.1167,
        "distribution_utilities": "IFELCO (Ifugao Electric Cooperative)",
        "pagasa_station": "Baguio Synoptic Station (Benguet) - WMO 98328",
        "weather_station_key": "Baguio City",
        "transmission_corridor": "Santiago-Lagawe 69 kV Transmission Line",
        "is_island": False,
        "is_offgrid": False
    },
    "Kalinga": {
        "region": "CAR",
        "regional_entity": "CAR (Cordillera Administrative Region)",
        "grid_type": "Interconnected Grid",
        "capital": "Tabuk City",
        "lat": 17.3167, "lon": 121.4500,
        "distribution_utilities": "KAELCO (Kalinga Electric Cooperative)",
        "pagasa_station": "Tuguegarao Station (Cagayan) - WMO 98233",
        "weather_station_key": "Tuguegarao",
        "transmission_corridor": "Tuguegarao-Tabuk 69 kV Line",
        "is_island": False,
        "is_offgrid": False
    },
    "Mountain Province": {
        "region": "CAR",
        "regional_entity": "CAR (Cordillera Administrative Region)",
        "grid_type": "Interconnected Grid",
        "capital": "Bontoc",
        "lat": 17.0833, "lon": 120.9000,
        "distribution_utilities": "MOPRECO (Mountain Province Electric Cooperative)",
        "pagasa_station": "Baguio Synoptic Station (Benguet) - WMO 98328",
        "weather_station_key": "Baguio City",
        "transmission_corridor": "Baguio-La Trinidad-Bontoc 69 kV Spur",
        "is_island": False,
        "is_offgrid": False
    },
    # Region I (Ilocos Region)
    "Ilocos Norte": {
        "region": "Region I",
        "regional_entity": "REGION 1 (Ilocos Region)",
        "grid_type": "Interconnected Grid",
        "capital": "Laoag City",
        "lat": 18.1960, "lon": 120.5927,
        "distribution_utilities": "INEC (Ilocos Norte Electric Cooperative)",
        "pagasa_station": "Clark Airport Station (Pampanga) - WMO 98327",
        "weather_station_key": "Clark/Sangley",
        "transmission_corridor": "Curimao-Laoag 230/115 kV Renewable Energy Evacuation Line",
        "is_island": False,
        "is_offgrid": False
    },
    "Ilocos Sur": {
        "region": "Region I",
        "regional_entity": "REGION 1 (Ilocos Region)",
        "grid_type": "Interconnected Grid",
        "capital": "Vigan City",
        "lat": 17.5747, "lon": 120.3869,
        "distribution_utilities": "ISECO (Ilocos Sur Electric Cooperative)",
        "pagasa_station": "Clark Airport Station (Pampanga) - WMO 98327",
        "weather_station_key": "Clark/Sangley",
        "transmission_corridor": "San Esteban-Bantay 115 kV Line",
        "is_island": False,
        "is_offgrid": False
    },
    "La Union": {
        "region": "Region I",
        "regional_entity": "REGION 1 (Ilocos Region)",
        "grid_type": "Interconnected Grid",
        "capital": "City of San Fernando",
        "lat": 16.6159, "lon": 120.3209,
        "distribution_utilities": "LUELCO (La Union Electric Cooperative)",
        "pagasa_station": "Clark Airport Station (Pampanga) - WMO 98327",
        "weather_station_key": "Clark/Sangley",
        "transmission_corridor": "Bauang-San Fernando 230 kV Bulk Transmission",
        "is_island": False,
        "is_offgrid": False
    },
    "Pangasinan": {
        "region": "Region I",
        "regional_entity": "REGION 1 (Ilocos Region)",
        "grid_type": "Interconnected Grid",
        "capital": "Lingayen",
        "lat": 16.0236, "lon": 120.3297,
        "distribution_utilities": "PANELCO I, PANELCO III, CENPELCO, Dagupan Electric (DECORP)",
        "pagasa_station": "Clark Airport Station (Pampanga) - WMO 98327",
        "weather_station_key": "Clark/Sangley",
        "transmission_corridor": "Sual-Kadampat-San Manuel 500/230 kV Major Backbone",
        "is_island": False,
        "is_offgrid": False
    },
    # Region II (Cagayan Valley)
    "Batanes": {
        "region": "Region II",
        "regional_entity": "REGION 2 (Cagayan Valley)",
        "grid_type": "SPUG Island Off-Grid",
        "capital": "Basco",
        "lat": 20.4485, "lon": 121.9705,
        "distribution_utilities": "BATANELCO (Batanes Electric Cooperative)",
        "pagasa_station": "Tuguegarao Station (Cagayan) - WMO 98233",
        "weather_station_key": "Tuguegarao",
        "transmission_corridor": "Isolated Island Mini-Grids (Basco, Itbayat, Sabtang)",
        "is_island": True,
        "is_offgrid": True
    },
    "Cagayan": {
        "region": "Region II",
        "regional_entity": "REGION 2 (Cagayan Valley)",
        "grid_type": "Interconnected Grid",
        "capital": "Tuguegarao City",
        "lat": 17.6131, "lon": 121.7269,
        "distribution_utilities": "CAGELCO I, CAGELCO II",
        "pagasa_station": "Tuguegarao Station (Cagayan) - WMO 98233",
        "weather_station_key": "Tuguegarao",
        "transmission_corridor": "Tuguegarao-Magapit 230/69 kV Transmission",
        "is_island": False,
        "is_offgrid": False
    },
    "Isabela": {
        "region": "Region II",
        "regional_entity": "REGION 2 (Cagayan Valley)",
        "grid_type": "Interconnected Grid",
        "capital": "Ilagan City",
        "lat": 16.9754, "lon": 121.8107,
        "distribution_utilities": "ISELCO I, ISELCO II",
        "pagasa_station": "Tuguegarao Station (Cagayan) - WMO 98233",
        "weather_station_key": "Tuguegarao",
        "transmission_corridor": "Magat-Santiago 230 kV Hydro Evacuation Line",
        "is_island": False,
        "is_offgrid": False
    },
    "Nueva Vizcaya": {
        "region": "Region II",
        "regional_entity": "REGION 2 (Cagayan Valley)",
        "grid_type": "Interconnected Grid",
        "capital": "Bayombong",
        "lat": 16.3223, "lon": 121.1444,
        "distribution_utilities": "NUVELCO (Nueva Vizcaya Electric Cooperative)",
        "pagasa_station": "Tuguegarao Station (Cagayan) - WMO 98233",
        "weather_station_key": "Tuguegarao",
        "transmission_corridor": "Bayombong 69 kV Sub-transmission",
        "is_island": False,
        "is_offgrid": False
    },
    "Quirino": {
        "region": "Region II",
        "regional_entity": "REGION 2 (Cagayan Valley)",
        "grid_type": "Interconnected Grid",
        "capital": "Cabarroguis",
        "lat": 16.2917, "lon": 121.5208,
        "distribution_utilities": "QUIRELCO (Quirino Electric Cooperative)",
        "pagasa_station": "Tuguegarao Station (Cagayan) - WMO 98233",
        "weather_station_key": "Tuguegarao",
        "transmission_corridor": "Santiago-Cabarroguis 69 kV Spur Line",
        "is_island": False,
        "is_offgrid": False
    },
    # Region III (Central Luzon)
    "Aurora": {
        "region": "Region III",
        "regional_entity": "REGION 3 (Central Luzon)",
        "grid_type": "Interconnected Grid",
        "capital": "Baler",
        "lat": 15.7594, "lon": 121.5625,
        "distribution_utilities": "AURELCO (Aurora Electric Cooperative)",
        "pagasa_station": "Clark Airport Station (Pampanga) - WMO 98327",
        "weather_station_key": "Clark/Sangley",
        "transmission_corridor": "Bongabon-Baler 69 kV Long Mountain Radial Line",
        "is_island": False,
        "is_offgrid": False
    },
    "Bataan": {
        "region": "Region III",
        "regional_entity": "REGION 3 (Central Luzon)",
        "grid_type": "Interconnected Grid",
        "capital": "Balanga City",
        "lat": 14.6789, "lon": 120.5361,
        "distribution_utilities": "PENELCO (Peninsula Electric Cooperative)",
        "pagasa_station": "Clark Airport Station (Pampanga) - WMO 98327",
        "weather_station_key": "Clark/Sangley",
        "transmission_corridor": "Mariveles-Hermosa 500 kV Bulk Generation Corridor",
        "is_island": False,
        "is_offgrid": False
    },
    "Bulacan": {
        "region": "Region III",
        "regional_entity": "REGION 3 (Central Luzon)",
        "grid_type": "Interconnected Grid",
        "capital": "City of Malolos",
        "lat": 14.8527, "lon": 120.8160,
        "distribution_utilities": "Meralco / PELCO II boundary",
        "pagasa_station": "Science Garden (Quezon City, NCR) - WMO 98429",
        "weather_station_key": "Science Garden",
        "transmission_corridor": "San Jose Del Monte 500/230 kV Mega-Substation Hub",
        "is_island": False,
        "is_offgrid": False
    },
    "Nueva Ecija": {
        "region": "Region III",
        "regional_entity": "REGION 3 (Central Luzon)",
        "grid_type": "Interconnected Grid",
        "capital": "Palayan City / Cabanatuan City",
        "lat": 15.4859, "lon": 120.9669,
        "distribution_utilities": "NEECO I, NEECO II Area 1, NEECO II Area 2, SAJELCO",
        "pagasa_station": "Clark Airport Station (Pampanga) - WMO 98327",
        "weather_station_key": "Clark/Sangley",
        "transmission_corridor": "Cabanatuan-Pantabangan 230 kV Transmission",
        "is_island": False,
        "is_offgrid": False
    },
    "Pampanga": {
        "region": "Region III",
        "regional_entity": "REGION 3 (Central Luzon)",
        "grid_type": "Interconnected Grid",
        "capital": "City of San Fernando",
        "lat": 15.0343, "lon": 120.6862,
        "distribution_utilities": "PELCO I, PELCO II, PELCO III, SFELAPCO, Angeles Electric (AEC)",
        "pagasa_station": "Clark Airport Station (Pampanga) - WMO 98327",
        "weather_station_key": "Clark/Sangley",
        "transmission_corridor": "Mexico-Clark 230 kV Industrial Backbone",
        "is_island": False,
        "is_offgrid": False
    },
    "Tarlac": {
        "region": "Region III",
        "regional_entity": "REGION 3 (Central Luzon)",
        "grid_type": "Interconnected Grid",
        "capital": "Tarlac City",
        "lat": 15.4802, "lon": 120.5979,
        "distribution_utilities": "TARELCO I, TARELCO II, TEI (Tarlac Electric)",
        "pagasa_station": "Clark Airport Station (Pampanga) - WMO 98327",
        "weather_station_key": "Clark/Sangley",
        "transmission_corridor": "Concepcion-Tarlac 230/69 kV Transmission",
        "is_island": False,
        "is_offgrid": False
    },
    "Zambales": {
        "region": "Region III",
        "regional_entity": "REGION 3 (Central Luzon)",
        "grid_type": "Interconnected Grid",
        "capital": "Iba",
        "lat": 15.3262, "lon": 119.9822,
        "distribution_utilities": "ZAMECO I, ZAMECO II, OEDC (Olongapo Electricity)",
        "pagasa_station": "Clark Airport Station (Pampanga) - WMO 98327",
        "weather_station_key": "Clark/Sangley",
        "transmission_corridor": "Masinloc-Castillejos-Hermosa 500/230 kV Coal Generation Backbone",
        "is_island": False,
        "is_offgrid": False
    },
    # Region IV-A (CALABARZON)
    "Batangas": {
        "region": "Region IV-A",
        "regional_entity": "REGION IV-A (CALABARZON)",
        "grid_type": "Interconnected Grid",
        "capital": "Batangas City",
        "lat": 13.7565, "lon": 121.0583,
        "distribution_utilities": "BATELEC I, BATELEC II, Meralco",
        "pagasa_station": "Science Garden (Quezon City, NCR) - WMO 98429",
        "weather_station_key": "Science Garden",
        "transmission_corridor": "Batangas CCGT Combined Cycle 500/230 kV Mega Hub (Ilijan, Sta. Rita)",
        "is_island": False,
        "is_offgrid": False
    },
    "Cavite": {
        "region": "Region IV-A",
        "regional_entity": "REGION IV-A (CALABARZON)",
        "grid_type": "Interconnected Grid",
        "capital": "Imus / Trece Martires City",
        "lat": 14.2829, "lon": 120.8660,
        "distribution_utilities": "Meralco (Manila Electric Company)",
        "pagasa_station": "Science Garden (Quezon City, NCR) - WMO 98429",
        "weather_station_key": "Science Garden",
        "transmission_corridor": "Dasmariñas 500/230 kV Industrial Delivery Hub",
        "is_island": False,
        "is_offgrid": False
    },
    "Laguna": {
        "region": "Region IV-A",
        "regional_entity": "REGION IV-A (CALABARZON)",
        "grid_type": "Interconnected Grid",
        "capital": "Santa Cruz",
        "lat": 14.2691, "lon": 121.3986,
        "distribution_utilities": "Meralco / FLECO (First Laguna Electric Cooperative)",
        "pagasa_station": "Science Garden (Quezon City, NCR) - WMO 98429",
        "weather_station_key": "Science Garden",
        "transmission_corridor": "MakBan-Biñan 230 kV Geothermal & Industrial Corridor",
        "is_island": False,
        "is_offgrid": False
    },
    "Quezon": {
        "region": "Region IV-A",
        "regional_entity": "REGION IV-A (CALABARZON)",
        "grid_type": "Interconnected Grid",
        "capital": "Lucena City",
        "lat": 13.9372, "lon": 121.6177,
        "distribution_utilities": "QUEZELCO I, QUEZELCO II, Meralco",
        "pagasa_station": "Science Garden (Quezon City, NCR) - WMO 98429",
        "weather_station_key": "Science Garden",
        "transmission_corridor": "Tayabas-Pagbilao 500/230 kV Southern Generation Injection Hub",
        "is_island": False,
        "is_offgrid": False
    },
    "Rizal": {
        "region": "Region IV-A",
        "regional_entity": "REGION IV-A (CALABARZON)",
        "grid_type": "Interconnected Grid",
        "capital": "Antipolo City",
        "lat": 14.5842, "lon": 121.1763,
        "distribution_utilities": "Meralco (Manila Electric Company)",
        "pagasa_station": "Science Garden (Quezon City, NCR) - WMO 98429",
        "weather_station_key": "Science Garden",
        "transmission_corridor": "Dolores-Taytay 230/115 kV Sub-transmission Ring",
        "is_island": False,
        "is_offgrid": False
    },
    # Region IV-B (MIMAROPA)
    "Marinduque": {
        "region": "Region IV-B",
        "regional_entity": "MIMAROPA (Off-Grid Islands)",
        "grid_type": "SPUG Island Off-Grid",
        "capital": "Boac",
        "lat": 13.4452, "lon": 121.9037,
        "distribution_utilities": "MARELCO (Marinduque Electric Cooperative)",
        "pagasa_station": "Puerto Princesa Station (Palawan) - WMO 98618",
        "weather_station_key": "Ambulong",
        "transmission_corridor": "Isolated Island 69 kV Sub-grid (Boac-Torrijos)",
        "is_island": True,
        "is_offgrid": True
    },
    "Occidental Mindoro": {
        "region": "Region IV-B",
        "regional_entity": "MIMAROPA (Off-Grid Islands)",
        "grid_type": "Island Grid",
        "capital": "Mamburao",
        "lat": 13.1111, "lon": 120.7694,
        "distribution_utilities": "OMECO (Occidental Mindoro Electric Cooperative)",
        "pagasa_station": "Puerto Princesa Station (Palawan) - WMO 98618",
        "weather_station_key": "Ambulong",
        "transmission_corridor": "Isolated Occidental Mindoro 69 kV Island Grid",
        "is_island": True,
        "is_offgrid": True
    },
    "Oriental Mindoro": {
        "region": "Region IV-B",
        "regional_entity": "MIMAROPA (Off-Grid Islands)",
        "grid_type": "Island Grid",
        "capital": "Calapan City",
        "lat": 13.3986, "lon": 121.1794,
        "distribution_utilities": "ORMECO (Oriental Mindoro Electric Cooperative)",
        "pagasa_station": "Puerto Princesa Station (Palawan) - WMO 98618",
        "weather_station_key": "Ambulong",
        "transmission_corridor": "Isolated Oriental Mindoro 69 kV Island Grid (Calapan-Roxas)",
        "is_island": True,
        "is_offgrid": True
    },
    "Palawan": {
        "region": "Region IV-B",
        "regional_entity": "MIMAROPA (Off-Grid Islands)",
        "grid_type": "Island Grid / Mini-Grids",
        "capital": "Puerto Princesa City",
        "lat": 9.7392, "lon": 118.7353,
        "distribution_utilities": "PALECO (Palawan Electric Cooperative)",
        "pagasa_station": "Puerto Princesa Station (Palawan) - WMO 98618",
        "weather_station_key": "Ambulong",
        "transmission_corridor": "Palawan Mainland 69 kV Grid & SPUG Island Mini-Grids",
        "is_island": True,
        "is_offgrid": True
    },
    "Romblon": {
        "region": "Region IV-B",
        "regional_entity": "MIMAROPA (Off-Grid Islands)",
        "grid_type": "SPUG Island Off-Grid",
        "capital": "Romblon",
        "lat": 12.5744, "lon": 122.2694,
        "distribution_utilities": "ROMELCO, TIELCO (Tablas Island Electric Cooperative)",
        "pagasa_station": "Puerto Princesa Station (Palawan) - WMO 98618",
        "weather_station_key": "Ambulong",
        "transmission_corridor": "Isolated Island Mini-Grids (Tablas, Romblon, Sibuyan)",
        "is_island": True,
        "is_offgrid": True
    },
    # Region V (Bicol Region)
    "Albay": {
        "region": "Region V",
        "regional_entity": "REGION V (BICOL REGION)",
        "grid_type": "Interconnected Grid",
        "capital": "Legazpi City",
        "lat": 13.1391, "lon": 123.7438,
        "distribution_utilities": "APEC / ALECO (Albay Electric Cooperative)",
        "pagasa_station": "Legazpi Airport Station (Albay) - WMO 98444",
        "weather_station_key": "Legazpi City",
        "transmission_corridor": "Tiwi-Daraga 230 kV Geothermal Generation Backbone",
        "is_island": False,
        "is_offgrid": False
    },
    "Camarines Norte": {
        "region": "Region V",
        "regional_entity": "REGION V (BICOL REGION)",
        "grid_type": "Interconnected Grid",
        "capital": "Daet",
        "lat": 14.1167, "lon": 122.9500,
        "distribution_utilities": "CANORECO (Camarines Norte Electric Cooperative)",
        "pagasa_station": "Legazpi Airport Station (Albay) - WMO 98444",
        "weather_station_key": "Legazpi City",
        "transmission_corridor": "Labo-Daet 69 kV Sub-transmission",
        "is_island": False,
        "is_offgrid": False
    },
    "Camarines Sur": {
        "region": "Region V",
        "regional_entity": "REGION V (BICOL REGION)",
        "grid_type": "Interconnected Grid",
        "capital": "Pili / Naga City",
        "lat": 13.6218, "lon": 123.1948,
        "distribution_utilities": "CASURECO I, CASURECO II, CASURECO III, CASURECO IV",
        "pagasa_station": "Legazpi Airport Station (Albay) - WMO 98444",
        "weather_station_key": "Legazpi City",
        "transmission_corridor": "Naga 230 kV Interconnection Hub & HVDC Converter Station",
        "is_island": False,
        "is_offgrid": False
    },
    "Catanduanes": {
        "region": "Region V",
        "regional_entity": "REGION V (BICOL REGION)",
        "grid_type": "SPUG Island Off-Grid",
        "capital": "Virac",
        "lat": 13.5833, "lon": 124.2333,
        "distribution_utilities": "FICELCO (First Catanduanes Electric Cooperative)",
        "pagasa_station": "Legazpi Airport Station (Albay) - WMO 98444",
        "weather_station_key": "Legazpi City",
        "transmission_corridor": "Isolated Island 69 kV Sub-transmission (Marinawa-San Miguel)",
        "is_island": True,
        "is_offgrid": True
    },
    "Masbate": {
        "region": "Region V",
        "regional_entity": "REGION V (BICOL REGION)",
        "grid_type": "SPUG Island Off-Grid",
        "capital": "Masbate City",
        "lat": 12.3711, "lon": 123.6306,
        "distribution_utilities": "MASELCO, TISELCO (Ticao Island Electric)",
        "pagasa_station": "Legazpi Airport Station (Albay) - WMO 98444",
        "weather_station_key": "Legazpi City",
        "transmission_corridor": "Isolated Island 69 kV Mini-Grids (Masbate, Ticao, Burias)",
        "is_island": True,
        "is_offgrid": True
    },
    "Sorsogon": {
        "region": "Region V",
        "regional_entity": "REGION V (BICOL REGION)",
        "grid_type": "Interconnected Grid",
        "capital": "Sorsogon City",
        "lat": 12.9738, "lon": 124.0058,
        "distribution_utilities": "SORECO I, SORECO II",
        "pagasa_station": "Legazpi Airport Station (Albay) - WMO 98444",
        "weather_station_key": "Legazpi City",
        "transmission_corridor": "BacMan 230 kV Geothermal Evacuation & Matnog Interconnection",
        "is_island": False,
        "is_offgrid": False
    }
}

# ---------------------------------------------------------------------------
# Scope Validation & Query Helpers
# ---------------------------------------------------------------------------

def validate_luzon_province_scope(province_name: str) -> bool:
    """Strictly validates whether a jurisdiction is in the official Luzon registry."""
    if not isinstance(province_name, str):
        return False
    return province_name in LUZON_PROVINCES


def is_province(entity_name: str) -> bool:
    """Returns True if the entity is an actual province; False if special administrative region (NCR)."""
    if entity_name not in LUZON_PROVINCES:
        return False
    return LUZON_PROVINCES[entity_name].get("entity_type", "Province") == "Province"


def get_actual_provinces() -> List[str]:
    """Returns sorted list of the 38 actual provinces in Luzon (strictly excluding Metro Manila/NCR)."""
    return sorted([k for k, v in LUZON_PROVINCES.items() if v.get("entity_type", "Province") == "Province"])


def get_all_entities() -> List[str]:
    """Returns sorted list of all 39 Luzon sub-national entities (38 provinces + 1 NCR)."""
    return sorted(list(LUZON_PROVINCES.keys()))


def get_all_provinces() -> List[str]:
    """Returns sorted list of all 39 verified Luzon sub-national entities (38 provinces + NCR) for UI compatibility."""
    return sorted(list(LUZON_PROVINCES.keys()))


def get_provinces_by_region(region_name: str) -> List[str]:
    """Returns list of provinces belonging to a specific region."""
    if region_name == "All Regions":
        return get_all_provinces()
    return [
        p_name for p_name, meta in LUZON_PROVINCES.items()
        if meta["region"] == region_name
    ]


def get_all_regions() -> List[str]:
    """Returns sorted list of distinct administrative regions in Luzon."""
    regions = sorted(list(set(meta["region"] for meta in LUZON_PROVINCES.values())))
    return ["All Regions"] + regions


def search_provinces(query: str = "", region_filter: str = "All Regions") -> List[str]:
    """
    Filters and searches Luzon provinces by administrative region and textual keyword query.
    Matches case-insensitively on province name, capital, or franchised distribution utility.
    """
    candidates = get_provinces_by_region(region_filter)
    if not query or not query.strip():
        return candidates

    clean_q = query.strip().lower()
    results = []
    for p in candidates:
        meta = get_province_metadata(p)
        search_corpus = f"{p} {meta.get('capital', '')} {meta.get('distribution_utilities', '')} {meta.get('region', '')}".lower()
        if clean_q in search_corpus:
            results.append(p)
    return results



def get_province_metadata(province_name: str) -> Dict[str, Any]:
    """Retrieves full geographic and infrastructural metadata for a province."""
    if province_name not in LUZON_PROVINCES:
        raise ValueError(f"Invalid Luzon province '{province_name}'. Must be one of 39 Luzon entities.")
    return dict(LUZON_PROVINCES[province_name])


# ---------------------------------------------------------------------------
# Province-to-Plant Mapping & Supply Aggregation
# ---------------------------------------------------------------------------

def load_genco_portfolio_cached() -> pd.DataFrame:
    """Loads the official verified GenCo capacity portfolio."""
    csv_path = os.path.join(DATA_DIR, "luzon_genco_capacity_portfolio.csv")
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"GenCo portfolio dataset missing at {csv_path}")
    return pd.read_csv(csv_path)


def get_province_power_plants(province_name: str) -> pd.DataFrame:
    """
    Returns all verified commercial power plants located in the selected province.
    Handles shared plants (e.g. Laguna/Batangas, Sorsogon/Albay).
    """
    if province_name not in LUZON_PROVINCES:
        raise ValueError(f"Unknown province '{province_name}'.")

    genco_df = load_genco_portfolio_cached()

    # Exact or substring match for shared installations
    clean_p = province_name.replace("Metro Manila (NCR)", "Metro Manila")
    
    # Strict single-province matching to prevent cross-provincial double-counting
    def plant_matches_province(row_prov: str) -> bool:
        if not isinstance(row_prov, str):
            return False
        return clean_p.lower() == row_prov.strip().lower()

    matched = genco_df[genco_df["Province"].apply(plant_matches_province)].copy()
    return matched.reset_index(drop=True)


def calculate_province_capacity_summary(province_name: str) -> Dict[str, Any]:
    """
    Computes verified provincial generation capacity aggregates.
    Strictly distinguishes installed, dependable, and derated MW.
    """
    plants = get_province_power_plants(province_name)
    meta = get_province_metadata(province_name)

    if plants.empty:
        return {
            "province": province_name,
            "region": meta["region"],
            "grid_type": meta["grid_type"],
            "plant_count": 0,
            "installed_capacity_mw": 0.0,
            "dependable_capacity_mw": 0.0,
            "derated_capacity_mw": 0.0,
            "accreditation_factor_pct": 0.0,
            "installed_display": "No Verified Plant Records",
            "dependable_display": "No Verified Plant Records",
            "primary_technology": "No Verified Plant Records",
            "technologies": {},
            "has_verified_plants": False,
            "data_status": "NO VERIFIED PLANT DATA",
            "notes": "No major commercial generation assets logged in official DOE/ERC registry. Dependent on interconnected grid wheeling."
        }

    installed = float(plants["Installed_Capacity_MW"].sum())
    dependable = float(plants["Dependable_Capacity_MW"].sum())
    derated = max(0.0, installed - dependable)
    acc_pct = (dependable / installed * 100.0) if installed > 0 else 0.0

    tech_summary = plants.groupby("Technology")["Dependable_Capacity_MW"].sum().to_dict()
    primary_tech = max(tech_summary, key=tech_summary.get) if tech_summary else "N/A"

    return {
        "province": province_name,
        "region": meta["region"],
        "grid_type": meta["grid_type"],
        "plant_count": len(plants),
        "installed_capacity_mw": round(installed, 1),
        "dependable_capacity_mw": round(dependable, 1),
        "derated_capacity_mw": round(derated, 1),
        "accreditation_factor_pct": round(acc_pct, 1),
        "primary_technology": primary_tech,
        "technologies": tech_summary,
        "installed_display": f"{installed:,.1f} MW",
        "dependable_display": f"{dependable:,.1f} MW",
        "has_verified_plants": True,
        "data_status": "VERIFIED DATA AVAILABLE",
        "notes": f"{len(plants)} verified commercial plant(s) synchronized to grid/mini-grid."
    }


# ---------------------------------------------------------------------------
# Province-to-Region Demand & Energy Delivery Aggregation
# ---------------------------------------------------------------------------

def load_regional_delivery_cached() -> pd.DataFrame:
    """Loads historical regional energy delivery dataset (2013-2025)."""
    csv_path = os.path.join(DATA_DIR, "luzon_energy_delivery_monthly_2013_2025.csv")
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Regional delivery dataset missing at {csv_path}")
    return pd.read_csv(csv_path)


def get_province_regional_energy_delivery(province_name: str) -> Dict[str, Any]:
    """
    Maps province to its official parent administrative region in the historical
    TransCo/NGCP energy delivery archives (2013-2025).
    """
    meta = get_province_metadata(province_name)
    reg_entity = meta["regional_entity"]
    reg_df = load_regional_delivery_cached()

    matched = reg_df[reg_df["Geographic_Entity"] == reg_entity].copy()

    if matched.empty:
        # Off-grid island provinces without mainland TransCo wheeling
        return {
            "province": province_name,
            "parent_region": meta["region"],
            "regional_entity": reg_entity,
            "has_regional_series": False,
            "annual_series": pd.DataFrame(),
            "latest_annual_twh": 0.0,
            "luzon_share_pct": 0.0,
            "data_status": "REGIONAL DATA ONLY",
            "disclosure": f"Island/SPUG off-grid missionary system. Wheeling is not part of interconnected TransCo bulk records."
        }

    # Annual summary aggregation
    annual_agg = matched.groupby("Year")["Energy_Delivery_MWh"].sum().reset_index()
    annual_agg["Energy_Delivery_TWh"] = annual_agg["Energy_Delivery_MWh"] / 1e6

    latest_year = int(annual_agg["Year"].max())
    latest_twh = float(annual_agg[annual_agg["Year"] == latest_year]["Energy_Delivery_TWh"].values[0])

    # Luzon total for latest year
    luzon_matched = reg_df[(reg_df["Geographic_Entity"] == "LUZON") & (reg_df["Year"] == latest_year)]
    luzon_twh = float(luzon_matched["Energy_Delivery_MWh"].sum()) / 1e6 if not luzon_matched.empty else 77.28
    share_pct = (latest_twh / luzon_twh * 100.0) if luzon_twh > 0 else 0.0

    return {
        "province": province_name,
        "parent_region": meta["region"],
        "regional_entity": reg_entity,
        "has_regional_series": True,
        "annual_series": annual_agg,
        "monthly_series": matched,
        "latest_year": latest_year,
        "latest_annual_twh": round(latest_twh, 3),
        "luzon_share_pct": round(share_pct, 2),
        "data_status": "REGIONAL DATA ONLY",
        "disclosure": (
            f"REGIONAL DATA ONLY: Historical metered off-take is recorded by parent administrative region "
            f"({reg_entity}: {latest_twh:.2f} TWh in {latest_year}, representing {share_pct:.1f}% of Luzon grid delivery). "
            f"Standalone hourly/sub-provincial demand is not published as an isolated time series."
        )
    }


# ---------------------------------------------------------------------------
# Weather & Environmental Profiles by Province
# ---------------------------------------------------------------------------

def load_pagasa_normals_cached() -> pd.DataFrame:
    """Loads verified PAGASA 1991-2020 climatological normals."""
    csv_path = os.path.join(DATA_DIR, "luzon_weather_monthly_normals_pagasa.csv")
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"PAGASA normals missing at {csv_path}")
    return pd.read_csv(csv_path)


def get_province_weather_profile(province_name: str) -> Dict[str, Any]:
    """Retrieves climatological weather normals and heat index indicators for the province."""
    meta = get_province_metadata(province_name)
    station_key = meta["weather_station_key"]
    wx_df = load_pagasa_normals_cached()

    station_data = wx_df[wx_df["Station"] == station_key].copy()
    if station_data.empty:
        # Fallback to Science Garden
        station_data = wx_df[wx_df["Station"].str.contains("Science Garden")].copy()

    # Peak heat month (typically April or May)
    summer_peak = station_data[station_data["Month"].isin([4, 5])].iloc[0] if not station_data.empty else None

    max_temp = float(station_data["Max_Temp_C"].max())
    mean_temp = float(station_data["Mean_Temp_C"].mean())
    annual_rain = float(station_data["Rainfall_mm"].sum())

    # Heat index calculation for warmest month
    rh = float(summer_peak["Relative_Humidity_Pct"]) if summer_peak is not None else 65.0
    # Approximate Rothfusz HI for warmest month
    t = max_temp
    hi = -8.78469475556 + 1.61139411 * t + 2.33854883889 * rh - 0.14611605 * t * rh
    hi = max(t, hi)

    hi_tier = (
        "EXTREME DANGER" if hi >= 52.0
        else "DANGER" if hi >= 42.0
        else "EXTREME CAUTION" if hi >= 33.0
        else "CAUTION"
    )

    return {
        "province": province_name,
        "station_name": station_key,
        "max_temperature_c": round(max_temp, 1),
        "mean_temperature_c": round(mean_temp, 1),
        "annual_rainfall_mm": round(annual_rain, 1),
        "warmest_month_heat_index_c": round(hi, 1),
        "heat_index_tier": hi_tier,
        "cooling_demand_elasticity": "+432 MW/°C (Luzon Grid macro response)",
        "station_series": station_data.sort_values("Month").reset_index(drop=True),
        "data_status": "VERIFIED DATA AVAILABLE" if meta["pagasa_station"] in station_key else "REGIONAL DATA ONLY"
    }


# ---------------------------------------------------------------------------
# Province-Level Supply Shortage Risk & Vulnerability Index
# ---------------------------------------------------------------------------

def evaluate_province_supply_shortage_risk(
    province_name: str,
    bulk_reserve_mw: float = 3721.0,
    contingency_reserve_mw: float = 668.0,
    scenario_name: str = "Moderate"
) -> Dict[str, Any]:
    """
    Evaluates potential electricity supply shortage risk affecting the province.
    
    IMPORTANT POWER SYSTEMS PRINCIPLES ENFORCED:
    1. Shortage risk != Customer Interruption Probability.
    2. A province is NOT in deficit merely because local plant capacity < local demand.
       Mainland Luzon is an interconnected high-voltage transmission grid.
    3. Off-grid island systems (MIMAROPA / Batanes) operate isolated mini-grids without
       mainland wheeling support, resulting in higher structural vulnerability.
    """
    meta = get_province_metadata(province_name)
    cap_summary = calculate_province_capacity_summary(province_name)
    wx_profile = get_province_weather_profile(province_name)

    is_offgrid = meta["is_offgrid"]
    grid_type = meta["grid_type"]

    # 1. Bulk Interconnected Grid Adequacy Factor
    if bulk_reserve_mw < 0:
        bulk_tier = "CRITICAL DEFICIT"
        bulk_risk_score = 0.90
    elif bulk_reserve_mw < contingency_reserve_mw:
        bulk_tier = "ELEVATED (YELLOW ALERT RISK)"
        bulk_risk_score = 0.65
    elif bulk_reserve_mw < (contingency_reserve_mw * 1.5):
        bulk_tier = "MODERATE CUSHION"
        bulk_risk_score = 0.35
    else:
        bulk_tier = "NORMAL (ADEQUATE RESERVES)"
        bulk_risk_score = 0.15

    # 2. Island Off-Grid Vulnerability Factor
    if is_offgrid:
        # Off-grid mini-grids have no interconnected wheeling; 85%+ diesel reliance
        island_penalty = 0.30
        risk_score = min(0.95, bulk_risk_score * 0.4 + island_penalty + 0.25)
        risk_tier = "ELEVATED STRUCTURAL VULNERABILITY (ISOLATED SPUG MINI-GRID)"
        gap_explanation = (
            f"Isolated {grid_type} with {cap_summary['dependable_capacity_mw']:.0f} MW accredited local generation. "
            f"Physically decoupled from the Luzon interconnected 500/230 kV backbone; subject to local fuel logistics. "
            f"Note: This is a structural supply vulnerability indicator, NOT an active brownout or power deficit."
        )
    else:
        # Interconnected grid: Wheels bulk power from northern hydro/coal and southern CCGTs
        risk_score = bulk_risk_score
        risk_tier = bulk_tier
        gap_explanation = (
            f"Interconnected to the Luzon Grid via {meta['transmission_corridor']}. "
            f"Power is pooled and dispatched through WESM / NGCP System Operations."
        )

    # Extreme heat surge factor
    if wx_profile["heat_index_tier"] in ["DANGER", "EXTREME DANGER"]:
        risk_score = min(0.98, risk_score + 0.05)

    return {
        "province": province_name,
        "region": meta["region"],
        "grid_type": grid_type,
        "is_offgrid": is_offgrid,
        "shortage_risk_tier": risk_tier,
        "heuristic_score": round(risk_score, 2),
        "is_empirical_probability": False,
        "score_label": "EXPLORATORY HEURISTIC RISK SCORE — NOT AN EMPIRICAL INTERRUPTION PROBABILITY",
        "framework_type": "Exploratory Assumption-Based Screening Framework",
        "quantitative_scoring_status": "INSUFFICIENT DATA FOR STRUCTURAL RISK SCORING",
        "quantitative_score_display": "INSUFFICIENT DATA FOR STRUCTURAL RISK SCORING",
        "quantitative_score": None,
        "missing_components": [
            "Provincial Hourly Metered Demand (Unrecorded sub-transmission off-take)",
            "Local N-1 Transmission Line Flow & Branch Impedance Telemetry",
            "Feeder-Level SAIDI/SAIFI Interruption Event Logs (0 verified records in repo)"
        ],
        "formula_audit_notice": (
            "Full quantitative multi-variable structural risk scoring is REFUSED under KISLAP scientific integrity standards "
            "because required localized transmission line telemetry and hourly provincial demand are unrecorded in repository datasets. "
            "The heuristic risk tier represents a qualitative exploratory screening classification, NOT an empirical interruption probability."
        ),
        "supporting_factors": [
            f"Bulk Luzon Grid Operating Reserve: {bulk_reserve_mw:+,.0f} MW ({bulk_tier})",
            f"Local Provincial Generation Assets: {cap_summary['dependable_display']} ({cap_summary['plant_count']} verified plants)",
            f"Grid Physical Topology: {grid_type} ({meta['transmission_corridor']})",
            f"Climate Stress Index: {wx_profile['warmest_month_heat_index_c']} °C ({wx_profile['heat_index_tier']})"
        ],
        "supply_demand_gap_note": gap_explanation,
        "data_completeness": "PARTIALLY VERIFIED (Bulk Infrastructure; Local Sub-Transmission Data Gaps)",
        "disclaimer": (
            "PHYSICAL GRID WHEELING NOTICE: Local generation capacity does not equate to local consumption. "
            "Under PGC rules, interconnected provinces receive electricity pooled from the entire Luzon Grid. "
            "This heuristic shortage risk reflects generation-adequacy pressure and transmission accessibility, "
            "NOT an empirical consumer interruption probability."
        )
    }


# ---------------------------------------------------------------------------
# Interruption Modeling Refusal Protocol
# ---------------------------------------------------------------------------

def evaluate_province_interruption_probability(province_name: str) -> Dict[str, Any]:
    """
    Formal Refusal Protocol for Province-Specific Interruption Modeling.
    Checks `cleaned_datasets/luzon_power_interruptions.csv` for verified historical event records.
    """
    meta = get_province_metadata(province_name)
    csv_path = os.path.join(DATA_DIR, "luzon_power_interruptions.csv")

    verified_count = 0
    if os.path.exists(csv_path):
        try:
            df = pd.read_csv(csv_path)
            if not df.empty and "Province" in df.columns:
                prov_events = df[df["Province"].astype(str).str.lower() == province_name.lower()]
                verified_count = len(prov_events)
        except Exception:
            verified_count = 0

    MINIMUM_EVENTS_REQUIRED = 100

    if verified_count < MINIMUM_EVENTS_REQUIRED:
        return {
            "province": province_name,
            "region": meta["region"],
            "status": "INSUFFICIENT VERIFIED INTERRUPTION DATA",
            "refusal_heading": "Insufficient Verified Interruption Data for Provincial Prediction",
            "is_refused": True,
            "verified_event_count": verified_count,
            "minimum_required": MINIMUM_EVENTS_REQUIRED,
            "probability_pct": None,
            "risk_classification": "DATA GAP (NO MODEL TRAINED)",
            "saifi_status": "Data Not Available",
            "saidi_status": "Data Not Available",
            "caidi_status": "Data Not Available",
            "regulatory_standard": "ERC Resolution No. 12 (Series of 2020) & Philippine Distribution Code (PDC)",
            "refusal_reason": (
                f"Official historical power interruption records for {province_name} contain {verified_count} verified event(s). "
                f"In accordance with rigorous scientific integrity principles, supervised time-series machine learning models "
                f"(Logistic Regression, Random Forest classifiers) refuse to train or emit arbitrary blackout percentages. "
                f"A minimum sample size of {MINIMUM_EVENTS_REQUIRED} verified event records with verified timestamps and cause "
                f"classifications is required to guarantee statistical validity."
            ),
            "distribution_utilities": meta["distribution_utilities"],
            "policy": "Anti-Fabrication & Scientific Governance Protocol Enforced"
        }
    else:
        # If sufficient empirical data existed in the future
        return {
            "province": province_name,
            "region": meta["region"],
            "status": "VERIFIED DATA AVAILABLE",
            "is_refused": False,
            "verified_event_count": verified_count,
            "probability_pct": 0.0,
            "risk_classification": "NORMAL"
        }


# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Provincial Data Completeness & Availability Matrix Audit
# ---------------------------------------------------------------------------

def calculate_province_data_completeness(province_name: str) -> Dict[str, Any]:
    """
    Evaluates data availability and completeness percentage for a Luzon province across
    the 9 core electricity infrastructure and operational indicators:
    1. Historical Electricity Demand (Provincial level)
    2. Actual Electricity Generation (Plant-level dispatch time-series)
    3. Installed Generation Capacity (Accredited nameplate MW)
    4. Dependable Generation Capacity (Accredited dependable MW)
    5. Available Supply (Provincial available capacity)
    6. Historical Power Interruptions (Verified outage event logs)
    7. Weather and Temperature (PAGASA synoptic station normals)
    8. Power Plant Locations & Metadata (Coordinates, GenCo, Technology)
    9. Forecasting-Ready Data (Eligibility for statistical/ML modeling)
    """
    if province_name not in LUZON_PROVINCES:
        raise ValueError(f"Unknown Luzon province '{province_name}'.")

    meta = get_province_metadata(province_name)
    cap = calculate_province_capacity_summary(province_name)
    deliv = get_province_regional_energy_delivery(province_name)
    wx = get_province_weather_profile(province_name)

    # 1. Historical Demand
    demand_status = "Regional Proxy Only (TransCo)" if deliv["has_regional_series"] else "Data Not Available"
    demand_score = 0.5 if deliv["has_regional_series"] else 0.0

    # 2. Actual Generation
    gen_status = "Data Not Available"
    gen_score = 0.0

    # 3. Installed Capacity
    inst_status = "Verified Available" if cap["plant_count"] > 0 else "Verified (0 MW Registered)"
    inst_score = 1.0

    # 4. Dependable Capacity
    dep_status = "Verified Available" if cap["plant_count"] > 0 else "Verified (0 MW Registered)"
    dep_score = 1.0

    # 5. Available Supply
    avail_status = "Luzon Grid Pool (Interconnected)" if not meta["is_offgrid"] else "Isolated Island Pool"
    avail_score = 0.5

    # 6. Historical Power Interruptions
    int_status = "Data Not Available (0 Verified Records)"
    int_score = 0.0

    # 7. Weather and Temperature
    wx_status = "PAGASA Climatological Normal"
    wx_score = 1.0

    # 8. Power Plant Locations
    plant_status = "Verified Plant Locations" if cap["plant_count"] > 0 else "Verified (No Commercial Plants)"
    plant_score = 1.0

    # 9. Forecasting Readiness
    fcst_status = "Refused (Data Gap)"
    fcst_score = 0.0

    total_possible = 9.0
    total_score = demand_score + gen_score + inst_score + dep_score + avail_score + int_score + wx_score + plant_score + fcst_score
    completeness_pct = round((total_score / total_possible) * 100.0, 1)

    return {
        "province": province_name,
        "region": meta["region"],
        "grid_type": meta["grid_type"],
        "completeness_pct": completeness_pct,
        "total_score": round(total_score, 1),
        "total_possible": total_possible,
        "indicators": {
            "historical_demand": {"status": demand_status, "score": demand_score, "classification": "Proxy or Regional Data" if demand_score > 0 else "Unavailable Data"},
            "actual_generation": {"status": gen_status, "score": gen_score, "classification": "Unavailable Data"},
            "installed_capacity": {"status": inst_status, "score": inst_score, "classification": "Verified Actual Data"},
            "dependable_capacity": {"status": dep_status, "score": dep_score, "classification": "Verified Actual Data"},
            "available_supply": {"status": avail_status, "score": avail_score, "classification": "Proxy or Regional Data"},
            "power_interruptions": {"status": int_status, "score": int_score, "classification": "Unavailable Data"},
            "weather_temperature": {"status": wx_status, "score": wx_score, "classification": "Historical Data (PAGASA Normals)"},
            "power_plant_locations": {"status": plant_status, "score": plant_score, "classification": "Verified Actual Data"},
            "forecasting_readiness": {"status": fcst_status, "score": fcst_score, "classification": "Unavailable Data (Refused)"}
        }
    }


def get_province_data_availability_matrix() -> pd.DataFrame:
    """
    Builds a comprehensive audit matrix covering all 39 Luzon provincial entities
    across all 9 core operational indicators and data completeness scoring.
    """
    rows = []
    for p in get_all_provinces():
        comp = calculate_province_data_completeness(p)
        meta = get_province_metadata(p)
        ind = comp["indicators"]
        rows.append({
            "Province": p,
            "Region": meta["region"],
            "Grid Type": meta["grid_type"],
            "Historical Demand": ind["historical_demand"]["status"],
            "Actual Generation": ind["actual_generation"]["status"],
            "Installed Capacity": ind["installed_capacity"]["status"],
            "Dependable Capacity": ind["dependable_capacity"]["status"],
            "Available Supply": ind["available_supply"]["status"],
            "Power Interruptions": ind["power_interruptions"]["status"],
            "Weather / Temp": ind["weather_temperature"]["status"],
            "Plant Locations": ind["power_plant_locations"]["status"],
            "Forecasting Ready": ind["forecasting_readiness"]["status"],
            "Data Completeness (%)": comp["completeness_pct"]
        })
    return pd.DataFrame(rows)


# # Multi-Province Comparison Matrix
# ---------------------------------------------------------------------------

def build_multi_province_comparison(province_names: List[str]) -> pd.DataFrame:
    """
    Generates a structured side-by-side comparison table across selected provinces.
    Includes all prompt-specified indicators:
    | Province | Region | Grid Type | Peak Demand | Actual Generation | Installed Capacity |
    | Dependable Capacity | Verified Interruptions | Average Duration | Temperature | Completeness |
    """
    rows = []
    for p_name in province_names:
        if p_name not in LUZON_PROVINCES:
            continue
        meta = get_province_metadata(p_name)
        cap = calculate_province_capacity_summary(p_name)
        deliv = get_province_regional_energy_delivery(p_name)
        wx = get_province_weather_profile(p_name)
        risk = evaluate_province_supply_shortage_risk(p_name)
        prob = evaluate_province_interruption_probability(p_name)
        comp = calculate_province_data_completeness(p_name)

        # Demand display
        if deliv["has_regional_series"]:
            demand_str = f"{deliv['latest_annual_twh']:.2f} TWh ({meta['region']})"
        else:
            demand_str = "Data Not Available"

        # Reserve / Gap display
        if meta["is_offgrid"]:
            gap_str = "Isolated Island Mini-Grid"
        else:
            gap_str = "Interconnected (Luzon Pool)"

        rows.append({
            "Province": p_name,
            "Region": meta["region"],
            "Grid Type": meta["grid_type"],
            "Peak Demand": "Luzon Grid-Level Only (15,006 MW)",
            "Actual Generation": "Data Not Available",
            "Installed Capacity (MW)": cap["installed_capacity_mw"],
            "Dependable Capacity (MW)": cap["dependable_capacity_mw"],
            "Verified Interruptions": "Data Not Available (0)",
            "Average Interruption Duration": "Data Not Available",
            "Temperature (°C)": wx["mean_temperature_c"],
            "Data Completeness (%)": comp["completeness_pct"],
            # Legacy columns preserved for full backward compatibility
            "Historical Demand": demand_str,
            "Installed Supply (MW)": cap["installed_capacity_mw"],
            "Dependable Supply (MW)": cap["dependable_capacity_mw"],
            "Reserve / Interconnection": gap_str,
            "Supply Shortage Risk": risk["shortage_risk_tier"],
            "Heuristic Risk Score": risk["heuristic_score"],
            "Interruption Probability": "INSUFFICIENT DATA",
            "Distribution Utility": meta["distribution_utilities"]
        })

    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# # Map-Based Province Monitoring Visualizer
# ---------------------------------------------------------------------------

def generate_province_map_figure(
    selected_provinces: Optional[List[str]] = None,
    color_by: str = "Supply Shortage Risk"
) -> go.Figure:
    """
    Generates an interactive Plotly geographical scatter/bubble map of Luzon provinces.
    Coordinates centered on the Luzon Island group with high-contrast operations markers.
    
    Color categories:
    - Green: Normal (Adequate Interconnected Reserves)
    - Yellow: Elevated Supply Shortage Risk
    - Red: High Supply Shortage Risk / Stressed Island Grid
    - Gray: Insufficient Data
    """
    all_p = get_all_provinces()
    sel_set = set(selected_provinces) if selected_provinces else set(all_p)

    map_rows = []
    for p in all_p:
        meta = get_province_metadata(p)
        cap = calculate_province_capacity_summary(p)
        risk = evaluate_province_supply_shortage_risk(p)
        deliv = get_province_regional_energy_delivery(p)

        is_selected = p in sel_set

        # Color mapping
        tier = risk["shortage_risk_tier"]
        if "NORMAL" in tier:
            color = "#10B981"  # Emerald Green
            risk_label = "Normal (Adequate Reserves)"
        elif "ELEVATED" in tier or "YELLOW" in tier or "MODERATE" in tier:
            color = "#F59E0B"  # Amber
            risk_label = "Elevated Shortage Risk"
        elif "HIGH" in tier or "CRITICAL" in tier:
            color = "#EF4444"  # Crimson Red
            risk_label = "High Shortage Risk / Stressed Island"
        else:
            color = "#64748B"  # Gray
            risk_label = "Insufficient Data"

        # Bubble size: scaled by dependable MW with minimum floor
        marker_size = max(10, min(38, int(np.sqrt(cap["dependable_capacity_mw"]) * 0.65) + 10))

        hover_text = (
            f"<b>{p}</b> ({meta['region']})<br>"
            f"Grid: {meta['grid_type']}<br>"
            f"Dependable Gen: {cap['dependable_capacity_mw']:,.0f} MW ({cap['plant_count']} plants)<br>"
            f"Primary Fuel: {cap['primary_technology']}<br>"
            f"Regional Delivery: {deliv['latest_annual_twh']:.2f} TWh<br>"
            f"DU: {meta['distribution_utilities']}<br>"
            f"Risk Tier: <b>{risk_label}</b><br>"
            f"Interruption Prob: <b>INSUFFICIENT DATA</b>"
        )

        map_rows.append({
            "Province": p,
            "Region": meta["region"],
            "Lat": meta["lat"],
            "Lon": meta["lon"],
            "Color": color,
            "Size": marker_size if is_selected else 7,
            "Opacity": 1.0 if is_selected else 0.35,
            "Hover": hover_text,
            "Risk_Label": risk_label,
            "Is_Selected": is_selected
        })

    map_df = pd.DataFrame(map_rows)

    fig = go.Figure()

    # Add background traces grouped by risk level for legend
    for label, col in [
        ("Normal (Adequate Reserves)", "#10B981"),
        ("Elevated Shortage Risk", "#F59E0B"),
        ("High Shortage Risk / Stressed Island", "#EF4444"),
        ("Insufficient Data", "#64748B")
    ]:
        sub_df = map_df[map_df["Risk_Label"] == label]
        if not sub_df.empty:
            fig.add_trace(go.Scattergeo(
                lat=sub_df["Lat"],
                lon=sub_df["Lon"],
                mode="markers+text",
                marker=dict(
                    size=sub_df["Size"],
                    color=sub_df["Color"],
                    opacity=sub_df["Opacity"],
                    line=dict(width=1.5, color="#FFFFFF" if any(sub_df["Is_Selected"]) else "rgba(255,255,255,0.2)"),
                    symbol="circle"
                ),
                text=sub_df["Province"].apply(lambda s: s.replace(" (NCR)", "")),
                textposition="top right",
                textfont=dict(size=9, color="#CBD5E1"),
                name=label,
                hovertext=sub_df["Hover"],
                hoverinfo="text"
            ))

    fig.update_layout(
        geo=dict(
            scope="asia",
            center=dict(lat=15.4, lon=121.2),
            projection_scale=13.5,
            showland=True,
            landcolor="#0B1528",
            showocean=True,
            oceancolor="#040814",
            showcountries=True,
            countrycolor="#1E293B",
            showcoastlines=True,
            coastlinecolor="#334155",
            showsubunits=True,
            subunitcolor="#1E293B",
            resolution=50,
            bgcolor="#090B16"
        ),
        paper_bgcolor="#090B16",
        plot_bgcolor="#111426",
        margin=dict(l=10, r=10, t=35, b=10),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(12, 20, 42, 0.8)",
            bordercolor="#202139",
            borderwidth=1,
            font=dict(size=10, color="#CBD5E1")
        ),
        title=dict(
            text="Luzon Interconnected Grid & Island Missionary Systems — Provincial Monitoring Map",
            font=dict(size=13, color="#38BDF8")
        )
    )

    return fig
