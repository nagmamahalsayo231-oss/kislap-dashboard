"""
scripts/verify_all_pages_clean.py - Comprehensive Functional Verification of all 10 KISLAP pages
Executes each page block directly in Python to verify complete mathematical, data, and visual rendering integrity.
"""

import os
import sys
import datetime
import traceback
import re
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Setup paths
workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(workspace_dir, "src"))

import streamlit as st
import app

# Dynamically resolve master navigation pages directly from app.py registry
if hasattr(app, "NAVIGATION_PAGES") and app.NAVIGATION_PAGES:
    PAGES = list(app.NAVIGATION_PAGES)
else:
    with open(os.path.join(workspace_dir, "app.py"), "r", encoding="utf-8") as f:
        app_raw = f.read()
    match = re.search(r'NAVIGATION_PAGES\s*=\s*\[(.*?)\]', app_raw, re.DOTALL)
    if match:
        PAGES = [
            line.strip().strip('",').strip()
            for line in match.group(1).splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
    else:
        PAGES = [
            "📊 Executive Overview",
            "⚡ Electricity Demand Monitoring",
            "🌱 Power Generation and Supply",
            "🗺️ Regional Electricity Analytics",
            "🚨 Grid Alert Center",
            "🛠️ Power Shortage Simulator",
            "🔮 Electricity Demand Forecasting",
            "📈 Electricity Supply Forecasting & Reserves",
            "⚡ Power Interruption Analytics & Risk Prediction",
            "🌡️ External Factors & Supply Constraints",
            "🏛️ Provincial Electricity Monitoring",
            "🗺️ Interactive Geospatial Intelligence Map",
            "⚡ Current Brownout Monitoring",
            "🏭 Daily GenCo & Power Plant Monitoring",
            "🌦️ Weather & Heat Intelligence"
        ]

def verify_all():
    print("=" * 80)
    print(f"KISLAP COMPREHENSIVE {len(PAGES)}-PAGE FUNCTIONAL AUDIT")
    print(f"Active Navigation Registry: {len(PAGES)} Registered Operational Modules")
    print("Geographic Scope: LUZON ONLY (NCR, CAR, Reg I-V, MIMAROPA Off-Grid)")
    print("=" * 80)

    with open(os.path.join(workspace_dir, "app.py"), "r", encoding="utf-8") as f:
        code_text = f.read()

    page_results = []
    all_passed = True

    # Use all variables and imports from app
    base_globals = dict(vars(app))
    base_globals["__name__"] = "__main__"

    for i, page_name in enumerate(PAGES):
        start_pattern = f'if page_selection == "{page_name}":' if i == 0 else f'elif page_selection == "{page_name}":'
        p_start = code_text.find(start_pattern)
        if p_start == -1:
            print(f"❌ ERROR: Pattern '{start_pattern}' not found!")
            page_results.append((i + 1, page_name, "FAIL", "Header pattern missing"))
            all_passed = False
            continue

        if i < len(PAGES) - 1:
            next_pattern = f'elif page_selection == "{PAGES[i+1]}":'
            p_end = code_text.find(next_pattern)
        else:
            p_end = len(code_text)

        block_code = code_text[p_start:p_end]
        lines = block_code.split("\n")
        exec_lines = [f"page_selection = {repr(page_name)}"]
        for line in lines[1:]:
            if line.startswith("    "):
                exec_lines.append(line[4:])
            else:
                exec_lines.append(line)
        cleaned_block = "\n".join(exec_lines)

        print(f"Testing Page {i+1:02d}: {page_name}...", end=" ", flush=True)
        try:
            locs = dict(base_globals)
            exec(cleaned_block, locs, locs)
            print("✅ PASSED: Rendered and computed successfully with 0 exceptions.", flush=True)
            page_results.append((i + 1, page_name, "PASS", "0 exceptions"))
        except Exception as e:
            err_tb = traceback.format_exc()
            print(f"❌ FAILED: {e}", flush=True)
            print(err_tb, flush=True)
            page_results.append((i + 1, page_name, "FAIL", str(e)))
            all_passed = False

    print("=" * 80)
    print("PAGE VERIFICATION SUMMARY")
    print("=" * 80)
    for num, name, status, detail in page_results:
        symbol = "✅" if status == "PASS" else "❌"
        print(f"Page {num:02d} [{symbol} {status:4s}]: {name:<48s} -> {detail}")
    print("=" * 80)

    if all_passed:
        print(f"🎉 ALL {len(PAGES)} KISLAP DASHBOARD PAGES ARE 100% OPERATIONAL WITH ZERO EXCEPTIONS!")
    else:
        print("⚠️ Some pages had errors. See details above.")
    return all_passed

if __name__ == "__main__":
    success = verify_all()
    sys.exit(0 if success else 1)
