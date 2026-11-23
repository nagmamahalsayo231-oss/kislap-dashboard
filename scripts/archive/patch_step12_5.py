"""
scripts/patch_step12_5.py
Implements KISLAP Step 12.5 data validation, administrative geography corrections,
capacity auditing metadata, and risk classification refinements.
"""

import os
import sys

# 1. Update src/province_monitoring.py
pm_path = os.path.join("src", "province_monitoring.py")
with open(pm_path, "r", encoding="utf-8") as f:
    pm_code = f.read()

# Add entity_type to Metro Manila (NCR)
old_ncr = '''    "Metro Manila (NCR)": {
        "region": "NCR",
        "regional_entity": "NCR",
        "grid_type": "Interconnected Grid",
        "capital": "City of Manila",'''

new_ncr = '''    "Metro Manila (NCR)": {
        "entity_type": "Special Administrative Region",
        "region": "NCR",
        "regional_entity": "NCR",
        "grid_type": "Interconnected Grid",
        "capital": "City of Manila",'''

if old_ncr in pm_code:
    pm_code = pm_code.replace(old_ncr, new_ncr, 1)
    print("Added entity_type to Metro Manila in province_monitoring.py")

# Add helper functions is_province, get_actual_provinces, get_all_entities after validate_luzon_province_scope
old_helpers = '''def validate_luzon_province_scope(province_name: str) -> bool:
    """Strictly validates whether a province is in the official Luzon registry."""
    if not isinstance(province_name, str):
        return False
    return province_name in LUZON_PROVINCES


def get_all_provinces() -> List[str]:
    """Returns sorted list of all 39 verified Luzon provincial entities."""
    return sorted(list(LUZON_PROVINCES.keys()))'''

new_helpers = '''def validate_luzon_province_scope(province_name: str) -> bool:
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
    return sorted(list(LUZON_PROVINCES.keys()))'''

if "def get_actual_provinces(" not in pm_code and old_helpers in pm_code:
    pm_code = pm_code.replace(old_helpers, new_helpers, 1)
    print("Added is_province, get_actual_provinces, get_all_entities helper functions.")

# Refine risk tier for offgrid in evaluate_province_supply_shortage_risk
old_offgrid_risk = '''        island_penalty = 0.30
        risk_score = min(0.95, bulk_risk_score * 0.4 + island_penalty + 0.25)
        risk_tier = "HIGH SHORTAGE RISK (ISOLATED MINI-GRID)" if risk_score >= 0.70 else "ELEVATED SHORTAGE RISK"
        gap_explanation = (
            f"Isolated {grid_type} with {cap_summary['dependable_capacity_mw']:.0f} MW accredited local generation. "
            f"Physically decoupled from the Luzon interconnected 500/230 kV backbone; vulnerable to fuel logistics."
        )'''

new_offgrid_risk = '''        island_penalty = 0.30
        risk_score = min(0.95, bulk_risk_score * 0.4 + island_penalty + 0.25)
        risk_tier = "ELEVATED STRUCTURAL VULNERABILITY (ISOLATED SPUG MINI-GRID)"
        gap_explanation = (
            f"Isolated {grid_type} with {cap_summary['dependable_capacity_mw']:.0f} MW accredited local generation. "
            f"Physically decoupled from the Luzon interconnected 500/230 kV backbone; subject to local fuel logistics. "
            f"Note: This is a structural supply vulnerability indicator, NOT an active brownout or power deficit."
        )'''

if old_offgrid_risk in pm_code:
    pm_code = pm_code.replace(old_offgrid_risk, new_offgrid_risk, 1)
    print("Refined off-grid risk tier to 'ELEVATED STRUCTURAL VULNERABILITY'.")

with open(pm_path, "w", encoding="utf-8") as f:
    f.write(pm_code)
print(f"Saved {pm_path}")

# 2. Update app.py and src/app.py headers
for app_path in ["app.py", os.path.join("src", "app.py")]:
    with open(app_path, "r", encoding="utf-8") as f:
        app_code = f.read()

    # Update Scope header banner
    old_banner = "Official Scope: 39 Luzon Provincial Entities (NCR + 38 Provinces)"
    new_banner = "Official Scope: 38 Luzon Provinces + 1 Special Administrative Region (Metro Manila / NCR)"
    if old_banner in app_code:
        app_code = app_code.replace(old_banner, new_banner)

    # Update Tab 3 KPI card
    old_tab3_kpi = '''        with m_kpi1:
            st.markdown(render_kpi_card(
                title="Total Luzon Entities",
                value="39",
                unit="Provinces",
                subtext="NCR + 38 Provinces",
                status="info",
                badge="100% Luzon"
            ), unsafe_allow_html=True)'''

    new_tab3_kpi = '''        with m_kpi1:
            st.markdown(render_kpi_card(
                title="Total Luzon Entities",
                value="39",
                unit="Entities",
                subtext="38 Provinces + 1 NCR",
                status="info",
                badge="38 Prov + 1 NCR"
            ), unsafe_allow_html=True)'''

    if old_tab3_kpi in app_code:
        app_code = app_code.replace(old_tab3_kpi, new_tab3_kpi)

    with open(app_path, "w", encoding="utf-8") as f:
        f.write(app_code)
    print(f"Updated scope labels in {app_path}")

print("Step 12.5 code patches completed successfully.")
