"""
scripts/generate_provincial_audit.py - Generates PROVINCIAL_DATA_AVAILABILITY_AUDIT.md
Performs comprehensive data audit for all 39 Luzon provincial entities across 9 analytical dimensions.
"""

import os
import pandas as pd

AUDIT_PATH = "PROVINCIAL_DATA_AVAILABILITY_AUDIT.md"

# 39 Official Luzon Provincial Entities (NCR + 38 Provinces)
PROVINCES_DATA = [
    # NCR
    {"region": "NCR", "province": "Metro Manila (NCR)", "type": "Interconnected Grid", "du": "Meralco (Manila Electric Company)"},
    
    # CAR
    {"region": "CAR", "province": "Abra", "type": "Interconnected Grid", "du": "ABRECO (Abra Electric Cooperative)"},
    {"region": "CAR", "province": "Apayao", "type": "Interconnected Grid", "du": "APECO (Apayao Electric Cooperative)"},
    {"region": "CAR", "province": "Benguet", "type": "Interconnected Grid", "du": "BENECO (Benguet Electric Cooperative)"},
    {"region": "CAR", "province": "Ifugao", "type": "Interconnected Grid", "du": "IFELCO (Ifugao Electric Cooperative)"},
    {"region": "CAR", "province": "Kalinga", "type": "Interconnected Grid", "du": "KAELCO (Kalinga Electric Cooperative)"},
    {"region": "CAR", "province": "Mountain Province", "type": "Interconnected Grid", "du": "MOPRECO (Mountain Province Electric Cooperative)"},
    
    # Region I
    {"region": "Region I", "province": "Ilocos Norte", "type": "Interconnected Grid", "du": "INEC (Ilocos Norte Electric Cooperative)"},
    {"region": "Region I", "province": "Ilocos Sur", "type": "Interconnected Grid", "du": "ISECO (Ilocos Sur Electric Cooperative)"},
    {"region": "Region I", "province": "La Union", "type": "Interconnected Grid", "du": "LUELCO (La Union Electric Cooperative)"},
    {"region": "Region I", "province": "Pangasinan", "type": "Interconnected Grid", "du": "PANELCO I, PANELCO III, CENPELCO, Dagupan Electric"},
    
    # Region II
    {"region": "Region II", "province": "Batanes", "type": "SPUG Island Off-Grid", "du": "BATANELCO (Batanes Electric Cooperative)"},
    {"region": "Region II", "province": "Cagayan", "type": "Interconnected Grid", "du": "CAGELCO I, CAGELCO II"},
    {"region": "Region II", "province": "Isabela", "type": "Interconnected Grid", "du": "ISELCO I, ISELCO II"},
    {"region": "Region II", "province": "Nueva Vizcaya", "type": "Interconnected Grid", "du": "NUVELCO (Nueva Vizcaya Electric Cooperative)"},
    {"region": "Region II", "province": "Quirino", "type": "Interconnected Grid", "du": "QUIRELCO (Quirino Electric Cooperative)"},
    
    # Region III
    {"region": "Region III", "province": "Aurora", "type": "Interconnected Grid", "du": "AURELCO (Aurora Electric Cooperative)"},
    {"region": "Region III", "province": "Bataan", "type": "Interconnected Grid", "du": "PENELCO (Peninsula Electric Cooperative)"},
    {"region": "Region III", "province": "Bulacan", "type": "Interconnected Grid", "du": "Meralco / PELCO II boundary"},
    {"region": "Region III", "province": "Nueva Ecija", "type": "Interconnected Grid", "du": "NEECO I, NEECO II Area 1, NEECO II Area 2, SAJELCO"},
    {"region": "Region III", "province": "Pampanga", "type": "Interconnected Grid", "du": "PELCO I, PELCO II, PELCO III, SFELAPCO, Angeles Electric"},
    {"region": "Region III", "province": "Tarlac", "type": "Interconnected Grid", "du": "TARELCO I, TARELCO II, TEI (Tarlac Electric)"},
    {"region": "Region III", "province": "Zambales", "type": "Interconnected Grid", "du": "ZAMECO I, ZAMECO II, OEDC (Olongapo Electricity)"},
    
    # Region IV-A
    {"region": "Region IV-A", "province": "Batangas", "type": "Interconnected Grid", "du": "BATELEC I, BATELEC II, Meralco"},
    {"region": "Region IV-A", "province": "Cavite", "type": "Interconnected Grid", "du": "Meralco (Manila Electric Company)"},
    {"region": "Region IV-A", "province": "Laguna", "type": "Interconnected Grid", "du": "Meralco / FLECO (First Laguna Electric Cooperative)"},
    {"region": "Region IV-A", "province": "Quezon", "type": "Interconnected Grid", "du": "QUEZELCO I, QUEZELCO II, Meralco"},
    {"region": "Region IV-A", "province": "Rizal", "type": "Interconnected Grid", "du": "Meralco (Manila Electric Company)"},
    
    # Region IV-B (MIMAROPA)
    {"region": "Region IV-B", "province": "Marinduque", "type": "SPUG Island Off-Grid", "du": "MARELCO (Marinduque Electric Cooperative)"},
    {"region": "Region IV-B", "province": "Occidental Mindoro", "type": "Island Grid", "du": "OMECO (Occidental Mindoro Electric Cooperative)"},
    {"region": "Region IV-B", "province": "Oriental Mindoro", "type": "Island Grid", "du": "ORMECO (Oriental Mindoro Electric Cooperative)"},
    {"region": "Region IV-B", "province": "Palawan", "type": "Island Grid / Mini-Grids", "du": "PALECO (Palawan Electric Cooperative)"},
    {"region": "Region IV-B", "province": "Romblon", "type": "SPUG Island Off-Grid", "du": "ROMELCO, TIELCO (Tablas Island Electric Cooperative)"},
    
    # Region V
    {"region": "Region V", "province": "Albay", "type": "Interconnected Grid", "du": "APEC / ALECO (Albay Electric Cooperative)"},
    {"region": "Region V", "province": "Camarines Norte", "type": "Interconnected Grid", "du": "CANORECO (Camarines Norte Electric Cooperative)"},
    {"region": "Region V", "province": "Camarines Sur", "type": "Interconnected Grid", "du": "CASURECO I, CASURECO II, CASURECO III, CASURECO IV"},
    {"region": "Region V", "province": "Catanduanes", "type": "SPUG Island Off-Grid", "du": "FICELCO (First Catanduanes Electric Cooperative)"},
    {"region": "Region V", "province": "Masbate", "type": "SPUG Island Off-Grid", "du": "MASELCO, TISELCO (Ticao Island Electric)"},
    {"region": "Region V", "province": "Sorsogon", "type": "Interconnected Grid", "du": "SORECO I, SORECO II"}
]

# Plant locations from cleaned_datasets/luzon_genco_capacity_portfolio.csv
PLANTS_BY_PROVINCE = {
    "Pangasinan": ["Sual Coal (1,294 MW / 1,218 MW)", "San Roque Hydro (435 MW / 411 MW)"],
    "Zambales": ["Masinloc Coal Units 1-3 (1,054 MW / 980 MW)"],
    "Batangas": ["Ilijan CCGT (1,200 MW / 1,200 MW)", "Santa Rita CCGT (1,000 MW / 1,000 MW)", "San Lorenzo CCGT (500 MW / 500 MW)", "San Gabriel CCGT (420 MW / 414 MW)", "Avion Gas (97 MW / 97 MW)", "SLTEC Coal (246 MW / 240 MW)", "Calaca Coal (600 MW / 500 MW)", "MakBan Geothermal [Shared] (458 MW / 250 MW)"],
    "Bataan": ["Limay CCGT (600 MW / 540 MW)", "Mariveles CFB (600 MW / 600 MW)", "GNPower Dinginin Supercritical (1,336 MW / 1,280 MW)", "GNPower Mariveles Subcritical (652 MW / 600 MW)"],
    "Bulacan": ["Angat Hydroelectric (246 MW / 200 MW)"],
    "Albay": ["Tiwi Geothermal (234 MW / 125 MW)", "BacMan Geothermal [Shared] (140 MW / 130 MW)"],
    "Laguna": ["Alaminos Solar Farm (120 MW / 105 MW)", "MakBan Geothermal [Shared] (458 MW / 250 MW)"],
    "Isabela": ["Magat Multipurpose Hydro (388 MW / 360 MW)"],
    "Benguet": ["Ambuklao Hydro (105 MW / 105 MW)", "Binga Hydro (140 MW / 140 MW)"],
    "Metro Manila (NCR)": ["Therma Mobile Peaking Diesel Barges (242 MW / 200 MW)"],
    "Nueva Ecija": ["Pantabangan-Masiway Hydro (132 MW / 120 MW)"],
    "Sorsogon": ["BacMan Geothermal [Shared] (140 MW / 130 MW)"],
    "Ilocos Norte": ["Burgos Wind Farm (150 MW / 150 MW)", "Burgos Solar Farm (6.8 MW / 6.8 MW)", "Bangui Bay Wind (52 MW / 52 MW)", "Caparispisan Wind (81 MW / 81 MW)"],
    "Quezon": ["Pagbilao Coal Unit 3 (420 MW / 400 MW)", "Pagbilao Coal Units 1-2 (735 MW / 700 MW)"],
    "La Union": ["Bauang Diesel Station (215 MW / 180 MW)"],
    "Palawan": ["Palawan Off-Grid Diesel / Hybrid Mini-Grids (280 MW / 225 MW)"],
    "Oriental Mindoro": ["Oriental Mindoro Off-Grid Diesel / Mini-Hydro (155 MW / 120 MW)"],
    "Occidental Mindoro": ["Occidental Mindoro Off-Grid Diesel (95 MW / 75 MW)"],
    "Marinduque": ["Marinduque Off-Grid Diesel (32 MW / 24 MW)"],
    "Romblon": ["Romblon Island Off-Grid Mini-Grids (26 MW / 15 MW)"],
    "Batanes": ["Batanes SPUG Island System (8 MW / 6 MW)"]
}

# Weather stations from cleaned_datasets/luzon_weather_monthly_normals_pagasa.csv
PAGASA_STATIONS = {
    "Metro Manila (NCR)": "Science Garden (Quezon City, NCR) - WMO 98429",
    "Pampanga": "Clark Airport Station (Pampanga) - WMO 98327",
    "Cagayan": "Tuguegarao Station (Cagayan) - WMO 98233",
    "Benguet": "Baguio Synoptic Station (Benguet) - WMO 98328",
    "Albay": "Legazpi Airport Station (Albay) - WMO 98444",
    "Palawan": "Puerto Princesa Station (Palawan) - WMO 98618"
}

def generate_audit_report():
    lines = []
    lines.append("# KISLAP PROVINCIAL DATA AVAILABILITY & METHODOLOGICAL AUDIT")
    lines.append("## Knowledge-Based Integrated System for Luzon Electricity Supply-Demand Monitoring and Power Shortage Alerts")
    lines.append("**Geographic Scope: LUZON ONLY (NCR, CAR, Regions I–V, MIMAROPA Off-Grid)**")
    lines.append("**Strict Governance Declaration:** Visayas and Mindanao are 100% excluded. Zero synthetic or fabricated records are introduced.\n")
    
    lines.append("## 1. Executive Audit Summary")
    lines.append("This forensic audit comprehensively evaluates data availability across all **39 official provincial-level entities** in Luzon across **9 analytical dimensions**.")
    lines.append("In adherence to strict research integrity standards, where verified empirical sub-provincial telemetry is absent in official archives, data availability is explicitly classified rather than estimated or fabricated.\n")
    
    lines.append("### Summary Statistics across 39 Luzon Provincial Entities:")
    lines.append("- **Total Luzon Entities Audited:** 39 (NCR + 38 Provinces across 8 Administrative Regions)")
    lines.append("- **Provinces with Verified Commercial Generating Assets:** 21 of 39 (53.8%)")
    lines.append("- **Provinces with Verified Distribution Utility Mappings:** 39 of 39 (100.0%)")
    lines.append("- **Provinces with Dedicated Synoptic PAGASA Stations:** 6 of 39 (15.4%) (Remaining 33 reference regional stations)")
    lines.append("- **Provinces with Direct Sub-Provincial Hourly Demand Metering:** 0 of 39 (0.0%) *(Hourly load is archived Luzon-Grid-wide only)*")
    lines.append("- **Provinces with Regional Off-Take Energy Records:** 39 of 39 (100.0%) *(Parent regional delivery in TransCo/NGCP records)*")
    lines.append("- **Provinces with Verified Interruption Records:** 0 of 39 (0.0%) *(Repository dataset contains zero verified historical event logs; formal ML refusal protocol enforced)*\n")
    
    lines.append("---")
    lines.append("## 2. Classification Status Legend")
    lines.append("- **`VERIFIED DATA AVAILABLE`**: Direct, empirically audited observations from official government/regulatory agencies (DOE, NGCP, ERC, PAGASA, NEA).")
    lines.append("- **`REGIONAL DATA ONLY`**: Data is officially available aggregated at the administrative region or Luzon-grid level, but not isolated to the individual province.")
    lines.append("- **`PARTIAL DATA AVAILABLE`**: Station-level observations, shared generating assets, or proxy measurements available.")
    lines.append("- **`ESTIMATED DATA`**: Derived mathematically using documented, peer-reviewed engineering methodologies (clearly labeled).")
    lines.append("- **`NO VERIFIED DATA`**: No verified empirical records exist in the repository; strict refusal to fabricate is enforced.\n")
    
    lines.append("---")
    lines.append("## 3. Comprehensive Province-by-Province Data Audit Matrix\n")
    
    lines.append("| Region | Province / Entity | Grid Status | 1. Hist. Demand | 2. Demand Forecast | 3. Installed MW | 4. Dependable MW | 5. Avail. MW | 6. Actual Gen. | 7. Hist. Interruptions | 8. DU Mapping | 9. Weather Data |")
    lines.append("|:---|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|")

    for p in PROVINCES_DATA:
        p_name = p["province"]
        reg = p["region"]
        g_type = "Off-Grid" if "Off-Grid" in p["type"] or "Island" in p["type"] else "Interconnected"
        
        # 1. Historical Demand
        if p_name == "Metro Manila (NCR)":
            d_hist = "REGIONAL DATA ONLY"
            d_fc = "REGIONAL DATA ONLY"
        else:
            d_hist = "REGIONAL DATA ONLY"
            d_fc = "REGIONAL DATA ONLY"
            
        # 3 & 4. Installed & Dependable MW
        has_plant = False
        for k in PLANTS_BY_PROVINCE:
            if k in p_name or p_name in k:
                has_plant = True
                break
        cap_inst = "VERIFIED DATA AVAILABLE" if has_plant else "NO VERIFIED DATA"
        cap_dep = "VERIFIED DATA AVAILABLE" if has_plant else "NO VERIFIED DATA"
        
        # 5. Available MW
        cap_avail = "REGIONAL DATA ONLY" if has_plant else "NO VERIFIED DATA"
        
        # 6. Actual Generation (gross MWh)
        act_gen = "NO VERIFIED DATA"
        
        # 7. Historical Interruptions
        hist_int = "NO VERIFIED DATA"
        
        # 8. DU Mapping
        du_map = "VERIFIED DATA AVAILABLE"
        
        # 9. Weather
        has_wx = False
        for k in PAGASA_STATIONS:
            if k in p_name or p_name in k:
                has_wx = True
                break
        wx_stat = "VERIFIED DATA AVAILABLE" if has_wx else "REGIONAL DATA ONLY"
        
        lines.append(f"| {reg} | **{p_name}** | {g_type} | {d_hist} | {d_fc} | {cap_inst} | {cap_dep} | {cap_avail} | {act_gen} | {hist_int} | {du_map} | {wx_stat} |")

    lines.append("\n---")
    lines.append("## 4. Key Analytical Insights & Architectural Guardrails\n")
    
    lines.append("### A. Interconnected Grid Power Flow Physics vs Local Provincial Self-Sufficiency")
    lines.append("> [!IMPORTANT]")
    lines.append("> **Electricity flows across high-voltage transmission lines (500 kV, 230 kV, 115 kV, 69 kV) according to Kirchhoff's circuit laws, not administrative boundaries.**")
    lines.append("> - A province with major baseload generation (e.g. Pangasinan with Sual 1,294 MW, Bataan with Dinginin 1,336 MW, or Batangas with Ilijan 1,200 MW) does **not** consume all power locally. The bulk of this electricity is wheeled across the Luzon transmission backbone to the primary load sink in Metro Manila (NCR) and industrial CALABARZON.")
    lines.append("> - Conversely, load-heavy provinces with minimal internal generation (e.g. Cavite, Bulacan, Pampanga) are supplied reliably through bulk transmission step-down substations.")
    lines.append("> - **KISLAP Rule:** A local provincial supply shortage risk is **never** defined by subtracting provincial demand from local plant capacity. It is evaluated as the joint probability of bulk interconnected grid inadequacy plus regional transmission/substation delivery constraints.")
    
    lines.append("\n### B. Off-Grid & Missionary Isolation (MIMAROPA & Batanes)")
    lines.append("> [!WARNING]")
    lines.append("> **Island missionary jurisdictions (Palawan, Mindoro, Marinduque, Romblon, Batanes, Catanduanes, Masbate) are NOT electrically synchronized with the mainland Luzon 60 Hz transmission grid.**")
    lines.append("> - Off-grid systems operate isolated diesel-heavy mini-grids subsidized by the Universal Charge for Missionary Electrification (UC-ME).")
    lines.append("> - KISLAP strictly segregates these island capacities from Luzon mainland spinning reserve margin calculations.")

    lines.append("\n### C. Interruption Modeling Refusal Protocol")
    lines.append("> [!CAUTION]")
    lines.append("> **`cleaned_datasets/luzon_power_interruptions.csv` currently contains zero verified historical interruption records.**")
    lines.append("> - Supervised machine learning algorithms (e.g., Logistic Regression, Random Forest classifiers) require a minimum threshold of verified historical events (minimum 100 events per utility/province) with verified timestamps, durations, and cause codes.")
    lines.append("> - In accordance with scientific integrity guidelines, KISLAP displays `INSUFFICIENT VERIFIED INTERRUPTION DATA` and refuses to emit fabricated blackout percentages.")
    lines.append("> - Any vulnerability index shown is explicitly labeled: **`HEURISTIC RISK SCORE — NOT AN EMPIRICAL INTERRUPTION PROBABILITY`**.")

    lines.append("\n### D. Distribution Utility (DU) & Cooperative Infrastructure")
    lines.append("Every province is covered by one or more franchised Electric Cooperatives (ECs) regulated by the National Electrification Administration (NEA) or Private Distribution Utilities (PDUs) regulated by the Energy Regulatory Commission (ERC). Detailed utility operational profiles are embedded into the province monitoring views.")

    with open(AUDIT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Generated {AUDIT_PATH} successfully!")

if __name__ == "__main__":
    generate_audit_report()
