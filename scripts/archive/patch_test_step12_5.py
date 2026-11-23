"""
scripts/patch_test_step12_5.py
Updates test_registry_completeness_and_provinces_count to explicitly verify
the distinction between the 38 provinces and Metro Manila (NCR).
"""

import os

test_path = os.path.join("tests", "test_province_monitoring.py")

with open(test_path, "r", encoding="utf-8") as f:
    code = f.read()

# Update import
old_import = "get_province_data_availability_matrix"
new_import = "get_province_data_availability_matrix,\n    is_province,\n    get_actual_provinces,\n    get_all_entities"

if "is_province" not in code and old_import in code:
    code = code.replace(old_import, new_import, 1)

# Update test_registry_completeness_and_provinces_count
old_test = '''    def test_registry_completeness_and_provinces_count(self):
        """Verifies that all 39 official Luzon provincial entities are registered."""
        all_provinces = get_all_provinces()
        self.assertEqual(len(all_provinces), 39, "Expected exactly 39 Luzon provincial entities (NCR + 38 provinces).")
        self.assertIn("Metro Manila (NCR)", all_provinces)
        self.assertIn("Batangas", all_provinces)
        self.assertIn("Pangasinan", all_provinces)
        self.assertIn("Palawan", all_provinces)
        self.assertIn("Batanes", all_provinces)'''

new_test = '''    def test_registry_completeness_and_provinces_count(self):
        """Verifies that all 38 official Luzon provinces and 1 special administrative region (NCR) are registered."""
        all_entities = get_all_entities()
        self.assertEqual(len(all_entities), 39, "Expected exactly 39 Luzon sub-national entities (38 provinces + 1 NCR).")
        self.assertIn("Metro Manila (NCR)", all_entities)

        actual_provinces = get_actual_provinces()
        self.assertEqual(len(actual_provinces), 38, "Expected exactly 38 actual Luzon provinces.")
        self.assertNotIn("Metro Manila (NCR)", actual_provinces, "Metro Manila must NOT be counted as a province.")
        self.assertFalse(is_province("Metro Manila (NCR)"), "Metro Manila must have entity_type != Province.")
        self.assertTrue(is_province("Batangas"), "Batangas must have entity_type == Province.")
        self.assertTrue(is_province("Pangasinan"))
        self.assertTrue(is_province("Palawan"))
        self.assertTrue(is_province("Batanes"))'''

if old_test in code:
    code = code.replace(old_test, new_test, 1)
    print("Updated test_registry_completeness_and_provinces_count with 38 vs 1 checks.")

with open(test_path, "w", encoding="utf-8") as f:
    f.write(code)

print("Saved test_province_monitoring.py successfully.")
