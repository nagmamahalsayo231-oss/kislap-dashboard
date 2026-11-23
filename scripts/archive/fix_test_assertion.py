with open("tests/test_province_monitoring.py", "r", encoding="utf-8") as f:
    text = f.read()

text = text.replace('self.assertIn("Parent Regional", deliv["disclosure"])', 'self.assertIn("parent administrative region", deliv["disclosure"])')

with open("tests/test_province_monitoring.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated test_province_monitoring.py assertion successfully.")
