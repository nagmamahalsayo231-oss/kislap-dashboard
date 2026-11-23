with open("src/province_monitoring.py", "r", encoding="utf-8") as f:
    text = f.read()

# Replace column name and station keys
text = text.replace('wx_df["Station_Name"] == station_key', 'wx_df["Station"] == station_key')
text = text.replace('wx_df["Station_Name"].str.contains("Science Garden")', 'wx_df["Station"].str.contains("Science Garden")')

# Replace weather station keys in LUZON_PROVINCES
text = text.replace('"Science Garden (Quezon City, NCR)"', '"Science Garden"')
text = text.replace('"Baguio Synoptic Station (Benguet)"', '"Baguio City"')
text = text.replace('"Clark Airport Station (Pampanga)"', '"Clark/Sangley"')
text = text.replace('"Tuguegarao Station (Cagayan)"', '"Tuguegarao"')
text = text.replace('"Legazpi Airport Station (Albay)"', '"Legazpi City"')
text = text.replace('"Puerto Princesa Station (Palawan)"', '"Ambulong"')

with open("src/province_monitoring.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated src/province_monitoring.py!")
