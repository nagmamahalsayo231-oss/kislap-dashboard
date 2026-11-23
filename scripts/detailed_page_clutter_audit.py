"""
scripts/detailed_page_clutter_audit.py
Detailed analysis of clutter, KPI density, charts, and section depth across all 16 pages.
"""

from pathlib import Path
import re

content = Path("app.py").read_text(encoding="utf-8")

# Extract navigation pages
nav_match = re.search(r"NAVIGATION_PAGES\s*=\s*\[(.*?)\]", content, re.DOTALL)
pages = []
for line in nav_match.group(1).splitlines():
    line = line.strip().strip(",").strip('"').strip("'")
    if line and not line.startswith("#"):
        pages.append(line)

print(f"Total Pages: {len(pages)}")

for i, page_name in enumerate(pages):
    start_str = f'if page_selection == "{page_name}":' if i == 0 else f'elif page_selection == "{page_name}":'
    start_idx = content.find(start_str)
    if start_idx == -1:
        print(f"Page {i+1}: NOT FOUND - {page_name}")
        continue
    
    if i < len(pages) - 1:
        next_str = f'elif page_selection == "{pages[i+1]}":'
        end_idx = content.find(next_str, start_idx)
    else:
        end_idx = len(content)
        
    block = content[start_idx:end_idx]
    
    # Analyze block
    lines = block.splitlines()
    subheaders = [l.strip() for l in lines if "st.subheader(" in l or "section-header" in l or "### " in l]
    kpi_calls = len(re.findall(r"render_kpi_card\(", block)) + len(re.findall(r"st\.metric\(", block))
    charts = len(re.findall(r"st\.plotly_chart\(", block))
    tables = len(re.findall(r"st\.dataframe\(", block)) + len(re.findall(r"st\.table\(", block))
    expanders = len(re.findall(r"st\.expander\(", block))
    tabs = len(re.findall(r"st\.tabs\(", block))
    
    print(f"\n--- [Page {i+1:02d}] {page_name} ---")
    print(f"Lines: {len(lines)} | KPIs: {kpi_calls} | Charts: {charts} | Tables: {tables} | Expanders: {expanders} | Tabs: {tabs}")
    print(f"Subsections ({len(subheaders)}):")
    for s in subheaders[:6]:
        # Clean up string
        clean_s = re.sub(r'st\.(subheader|markdown)\(|<.*?>|["\',]', '', s).strip()
        if clean_s:
            print(f"   • {clean_s[:75]}")
    if len(subheaders) > 6:
        print(f"   ... and {len(subheaders) - 6} more subheaders")
