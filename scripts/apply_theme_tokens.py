"""
KISLAP Theme Token Harmonizer (Step 19.4)
Harmonizes background and accent colors across visualization modules.
"""
files = [
    'src/geospatial_engine.py',
    'src/province_monitoring.py',
    'src/generation_monitoring.py',
    'src/integrated_risk_engine.py',
    'src/weather_intelligence.py'
]

for fp in files:
    with open(fp, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # Update chart backgrounds
    text = text.replace('paper_bgcolor="#0C142A"', 'paper_bgcolor="#090B16"')
    text = text.replace('plot_bgcolor="#080E21"', 'plot_bgcolor="#111426"')
    text = text.replace('paper_bgcolor="#080E21"', 'paper_bgcolor="#090B16"')
    text = text.replace('plot_bgcolor="#0C142A"', 'plot_bgcolor="#111426"')
    text = text.replace('bgcolor="#080E21"', 'bgcolor="#090B16"')
    text = text.replace('bordercolor="rgba(56, 189, 248, 0.25)"', 'bordercolor="#202139"')
    text = text.replace('bordercolor="rgba(56, 189, 248, 0.2)"', 'bordercolor="#202139"')
    text = text.replace('"#00F0FF"', '"#62E6E0"')
    
    with open(fp, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'Updated {fp}')
print("Done harmonizing theme tokens.")
