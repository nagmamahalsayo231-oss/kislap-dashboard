with open("app.py", "r", encoding="utf-8") as f:
    text = f.read()

target = """    q1, q2, q3, q4, q5, q6 = st.columns(6)
    with q1:
        if st.button("⚡ Demand Profiles", use_container_width=True, key="qnav_demand"):
            st.session_state["nav_selection"] = "⚡ Electricity Demand Monitoring"
            st.rerun()
    with q2:
        if st.button("🌱 Generation Supply", use_container_width=True, key="qnav_gen"):
            st.session_state["nav_selection"] = "🌱 Power Generation and Supply"
            st.rerun()
    with q3:
        if st.button("🚨 Grid Alert Center", use_container_width=True, key="qnav_alert"):
            st.session_state["nav_selection"] = "🚨 Grid Alert Center"
            st.rerun()
    with q4:
        if st.button("🔮 Demand Forecast", use_container_width=True, key="qnav_df"):
            st.session_state["nav_selection"] = "🔮 Electricity Demand Forecasting"
            st.rerun()
    with q5:
        if st.button("📈 Supply Outlook", use_container_width=True, key="qnav_sf"):
            st.session_state["nav_selection"] = "📈 Electricity Supply Forecasting & Reserves"
            st.rerun()
    with q6:
        if st.button("🌡️ Weather & Constraints", use_container_width=True, key="qnav_ext"):
            st.session_state["nav_selection"] = "🌡️ External Factors & Supply Constraints"
            st.rerun()"""

replacement = """    q1, q2, q3, q4, q5, q6, q7 = st.columns(7)
    with q1:
        if st.button("⚡ Demand Profiles", use_container_width=True, key="qnav_demand"):
            st.session_state["nav_selection"] = "⚡ Electricity Demand Monitoring"
            st.rerun()
    with q2:
        if st.button("🌱 Generation Supply", use_container_width=True, key="qnav_gen"):
            st.session_state["nav_selection"] = "🌱 Power Generation and Supply"
            st.rerun()
    with q3:
        if st.button("🚨 Grid Alert Center", use_container_width=True, key="qnav_alert"):
            st.session_state["nav_selection"] = "🚨 Grid Alert Center"
            st.rerun()
    with q4:
        if st.button("🔮 Demand Forecast", use_container_width=True, key="qnav_df"):
            st.session_state["nav_selection"] = "🔮 Electricity Demand Forecasting"
            st.rerun()
    with q5:
        if st.button("📈 Supply Outlook", use_container_width=True, key="qnav_sf"):
            st.session_state["nav_selection"] = "📈 Electricity Supply Forecasting & Reserves"
            st.rerun()
    with q6:
        if st.button("🌡️ Weather & Factors", use_container_width=True, key="qnav_ext"):
            st.session_state["nav_selection"] = "🌡️ External Factors & Supply Constraints"
            st.rerun()
    with q7:
        if st.button("🗺️ Province Grid", use_container_width=True, key="qnav_prov"):
            st.session_state["nav_selection"] = "🗺️ Province-Level Electricity Monitoring"
            st.rerun()"""

# Normalize
text_norm = text.replace("\r\n", "\n")
target_norm = target.replace("\r\n", "\n")
replacement_norm = replacement.replace("\r\n", "\n")

if target_norm in text_norm:
    text_norm = text_norm.replace(target_norm, replacement_norm, 1)
    with open("app.py", "w", encoding="utf-8") as f:
        f.write(text_norm)
    with open("src/app.py", "w", encoding="utf-8") as f:
        f.write(text_norm)
    print("Page 1 navigation updated with 7th province button!")
else:
    print("Target not found!")
