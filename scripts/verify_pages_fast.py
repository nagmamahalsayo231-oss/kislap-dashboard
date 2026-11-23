"""
scripts/verify_pages_fast.py - Fast verification of each page in KISLAP
"""
import os
import sys

workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["USERPROFILE"] = workspace_dir
os.environ["HOME"] = workspace_dir

from streamlit.testing.v1 import AppTest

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
    "🌡️ External Factors & Supply Constraints"
]

def verify():
    print("=" * 70, flush=True)
    print("KISLAP PROGRAMMATIC 10-PAGE FUNCTIONAL AUDIT", flush=True)
    print("=" * 70, flush=True)

    app_path = os.path.join(workspace_dir, "app.py")
    all_passed = True

    for idx, page in enumerate(PAGES, 1):
        print(f"Testing Page {idx:02d}: {page}...", end=" ", flush=True)
        try:
            at = AppTest.from_file(app_path, default_timeout=30)
            at.run()
            # If default is not this page, set radio
            if at.sidebar.radio[0].value != page:
                at.sidebar.radio[0].set_value(page)
                at.run()

            if at.exception:
                err = str(at.exception[0].value)
                print(f"❌ FAIL: {err}", flush=True)
                all_passed = False
            else:
                print(f"✅ PASS (0 exceptions, {len(at.markdown)} elements)", flush=True)
        except Exception as e:
            print(f"❌ ERROR: {e}", flush=True)
            all_passed = False

    print("=" * 70, flush=True)
    if all_passed:
        print("ALL 10 PAGES SUCCESSFULLY VERIFIED AND RENDER WITH ZERO EXCEPTIONS!", flush=True)
    else:
        print("SOME PAGES ENCOUNTERED ISSUES", flush=True)
    return all_passed

if __name__ == "__main__":
    success = verify()
    sys.exit(0 if success else 1)
