"""
scripts/audit_navigation_and_clutter.py
Performs Phase 1 comprehensive audit of app.py navigation, routes, page blocks,
KPI cards, charts, tables, and redundancy.
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Any

workspace = Path(".")
app_file = workspace / "app.py"
content = app_file.read_text(encoding="utf-8")

# 1. Extract NAVIGATION_PAGES
nav_match = re.search(r"NAVIGATION_PAGES\s*=\s*\[(.*?)\]", content, re.DOTALL)
nav_pages = []
if nav_match:
    for line in nav_match.group(1).splitlines():
        line = line.strip().strip(",").strip('"').strip("'")
        if line and not line.startswith("#"):
            nav_pages.append(line)

print(f"Audited NAVIGATION_PAGES count: {len(nav_pages)}")

# 2. Extract NAVIGATION_GROUPS
grp_match = re.search(r"NAVIGATION_GROUPS\s*=\s*\{(.*?)\}\n\ndef", content, re.DOTALL)
print("NAVIGATION_GROUPS detected:", bool(grp_match))

# 3. Inspect route handlers (if page_selection == ... / elif page_selection == ...)
route_patterns = re.findall(r'(if|elif)\s+page_selection\s*==\s*"([^"]+)"', content)
print(f"Total if/elif page_selection routes found: {len(route_patterns)}")

# 4. Find all page blocks and analyze content
page_analysis = []
for i, page_name in enumerate(nav_pages):
    pattern = f'page_selection == "{page_name}"'
    has_route = pattern in content
    
    # Locate block bounds
    start_str = f'if page_selection == "{page_name}":' if i == 0 else f'elif page_selection == "{page_name}":'
    start_pos = content.find(start_str)
    
    if start_pos != -1:
        # find next elif
        next_str = f'elif page_selection == "{nav_pages[i+1]}":' if i < len(nav_pages) - 1 else len(content)
        end_pos = content.find(next_str, start_pos) if isinstance(next_str, str) else next_str
        if end_pos == -1:
            end_pos = len(content)
        block = content[start_pos:end_pos]
    else:
        block = ""

    num_lines = len(block.splitlines()) if block else 0
    kpi_cards = block.count("render_kpi_card") + block.count("st.metric(")
    plotly_charts = block.count("st.plotly_chart(")
    tables = block.count("st.dataframe(") + block.count("st.table(")
    expanders = block.count("st.expander(")
    tabs = block.count("st.tabs(")
    alerts = block.count("alert-banner")
    has_insights = "render_page_insights" in block
    
    page_analysis.append({
        "index": i + 1,
        "name": page_name,
        "has_route": has_route,
        "lines": num_lines,
        "kpi_cards": kpi_cards,
        "plotly_charts": plotly_charts,
        "tables": tables,
        "expanders": expanders,
        "tabs": tabs,
        "alerts": alerts,
        "has_insights": has_insights
    })

print("\n" + "="*80)
print(f"{'#':<3} | {'Page Name':<45} | {'Lines':<6} | {'KPIs':<5} | {'Charts':<6} | {'Tabs':<5} | {'Status'}")
print("="*80)
for p in page_analysis:
    status = "FUNCTIONAL" if p["has_route"] and p["lines"] > 50 else "EMPTY/BROKEN"
    print(f"{p['index']:02d}  | {p['name']:<45} | {p['lines']:<6} | {p['kpi_cards']:<5} | {p['plotly_charts']:<6} | {p['tabs']:<5} | {status}")
print("="*80)

# 5. Check alias normalizations or redirects
aliases = re.findall(r'if page_selection in \[(.*?)\]:\s+page_selection = "(.*?)"', content)
print(f"\nAlias normalizations found: {aliases}")
