with open('app.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = """    page_selection = st.radio(
        "Navigation",
        [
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
        ],
        label_visibility="collapsed"
    )"""

replacement = """    if "nav_selection" not in st.session_state:
        st.session_state["nav_selection"] = "📊 Executive Overview"

    page_selection = st.radio(
        "Navigation",
        [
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
        ],
        key="nav_selection",
        label_visibility="collapsed"
    )"""

text_norm = text.replace('\r\n', '\n')
target_norm = target.replace('\r\n', '\n')
replacement_norm = replacement.replace('\r\n', '\n')

if target_norm in text_norm:
    text_norm = text_norm.replace(target_norm, replacement_norm, 1)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(text_norm)
    with open('src/app.py', 'w', encoding='utf-8') as f:
        f.write(text_norm)
    print("Successfully updated app.py and src/app.py!")
else:
    print("Target not found!")
