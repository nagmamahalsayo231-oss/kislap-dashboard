with open('app.py', 'r', encoding='utf-8') as f:
    text = f.read()

p7_start = text.find('elif page_selection == "🔮 Electricity Demand Forecasting":')
p8_start = text.find('elif page_selection == "📈 Electricity Supply Forecasting & Reserves":')
p9_start = text.find('elif page_selection == "⚡ Power Interruption Analytics & Risk Prediction":')

print('p7_start:', p7_start)
print('p8_start:', p8_start)
print('p9_start:', p9_start)
