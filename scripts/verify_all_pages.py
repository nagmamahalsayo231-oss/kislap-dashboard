"""
scripts/verify_all_pages.py - Programmatic Functional Verification of all 10 KISLAP Dashboard Pages
"""
import os
import sys

# Configure environment for Streamlit execution
workspace_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["USERPROFILE"] = workspace_dir
os.environ["HOME"] = workspace_dir

from streamlit.testing.v1 import AppTest

def verify_all_pages():
    print("=" * 75)
    print("KISLAP COMPLETE DASHBOARD FUNCTIONAL VERIFICATION (PAGES 1-10)")
    print("=" * 75)

    app_path = os.path.join(workspace_dir, "app.py")
    at = AppTest.from_file(app_path, default_timeout=60)
    at.run()

    if at.exception:
        print(f"FAILED on initialization: {at.exception[0].value}")
        return False

    radio_widget = at.sidebar.radio[0]
    options = radio_widget.options
    print(f"Total Navigation Options Found: {len(options)}\n")

    page_results = []
    all_passed = True

    for i, option in enumerate(options, 1):
        print(f"--- Verifying Page {i}: {option} ---")
        try:
            radio_widget.set_value(option)
            at.run()

            if at.exception:
                err_msg = str(at.exception[0].value)
                print(f"❌ ERROR on Page {i}: {err_msg}")
                page_results.append((i, option, "ERROR", err_msg))
                all_passed = False
            else:
                metrics_count = len(at.metric)
                markdowns_count = len(at.markdown)
                print(f"✅ PASSED: Loaded successfully with {metrics_count} metrics and {markdowns_count} elements rendered without exceptions.")
                page_results.append((i, option, "SUCCESS", f"{metrics_count} metrics, 0 exceptions"))
        except Exception as e:
            print(f"❌ EXCEPTION on Page {i}: {e}")
            page_results.append((i, option, "EXCEPTION", str(e)))
            all_passed = False

    print("\n" + "=" * 75)
    print("PAGE VERIFICATION SUMMARY")
    print("=" * 75)
    for p_num, p_name, status, detail in page_results:
        symbol = "✅" if status == "SUCCESS" else "❌"
        print(f"Page {p_num:02d} [{symbol} {status:7s}]: {p_name} -> {detail}")
    print("=" * 75)

    if all_passed:
        print("ALL 10 PAGES FUNCTIONALLY VERIFIED WITH ZERO EXCEPTIONS!")
    else:
        print("SOME PAGES ENCOUNTERED ERRORS. Please check details above.")

    return all_passed

if __name__ == "__main__":
    success = verify_all_pages()
    sys.exit(0 if success else 1)
