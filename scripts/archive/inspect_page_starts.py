with open('app.py', encoding='utf-8') as f:
    lines = f.readlines()

pages = []
for i, line in enumerate(lines):
    if line.strip().startswith('if page_selection ==') or line.strip().startswith('elif page_selection =='):
        pages.append((i+1, line.strip()))

for p in pages:
    print(f"Line {p[0]}: {p[1]}")
