"""
run_dashboard.py - KISLAP Streamlit Web Dashboard Launcher
Ensures sandbox-compatible user profile and headless execution.
"""
import os
import sys

# Point HOME / USERPROFILE to workspace so Streamlit reads ./.streamlit/credentials.toml
workspace_dir = os.path.dirname(os.path.abspath(__file__))
os.environ["USERPROFILE"] = workspace_dir
os.environ["HOME"] = workspace_dir

import streamlit.web.cli as stcli

if __name__ == "__main__":
    sys.argv = [
        "streamlit",
        "run",
        "app.py",
        "--server.port=8501",
        "--server.headless=true",
        "--browser.gatherUsageStats=false"
    ]
    sys.exit(stcli.main())
