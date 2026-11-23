import re

with open('app.py', 'r', encoding='utf-8') as f:
    text = f.read()

matches = re.findall(r'(?:if|elif)\s+page_selection\s*==\s*"([^"]+)"', text)
print("Found pages:")
for i, p in enumerate(matches):
    print(f"Index {i+1:02d}: {p}")
