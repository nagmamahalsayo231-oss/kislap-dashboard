"""
tests/run_tests.py
Master Test Suite Runner for KISLAP Backend Analytical Engines
"""

import unittest
import sys
import os

# Add project root and src to path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT_DIR, "src")
TESTS_DIR = os.path.join(ROOT_DIR, "tests")

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)


def run_all_tests():
    print("=" * 70)
    print("KISLAP BACKEND ANALYTICAL ENGINE TEST SUITE")
    print("Geographic Scope: LUZON ONLY (NCR, CAR, Reg I-V, MIMAROPA Off-Grid)")
    print("=" * 70)

    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=TESTS_DIR, pattern="test_*.py")

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("\n" + "=" * 70)
    print(f"TEST SUMMARY: Ran {result.testsRun} tests.")
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 70)

    if result.wasSuccessful():
        print("ALL TESTS PASSED SUCCESSFULLY! (Zero Failures, Zero Errors)")
        sys.exit(0)
    else:
        print("TESTS FAILED. Please review the tracebacks above.")
        sys.exit(1)


if __name__ == "__main__":
    run_all_tests()
