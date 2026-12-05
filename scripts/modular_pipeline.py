import ee
import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
import os
import json
import requests

# 1. Load the config file
with open('config.json', 'r') as f:
    config = json.load(f)

# 2. Initialize Earth Engine
ee.Initialize(project='emissionx-cloud')
years = list(range(2017, 2027))

# 3. Create the PDF class
class PDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 16)
        self.cell(0, 10, 'eMission-X Environmental Monitoring', align='C')
        self.ln(15)

# 4. Loop through every property in the config!
for prop in config['properties']:
    prop_name = prop['name']
    bbox = prop['bounding_box']
    lat = (bbox[1] + bbox[3]) / 2
    lon = (bbox[0] + bbox[2]) / 2
    
    print(f"\nProcessing {prop_name}...")
    
    # --- Fetch Automated Rainfall ---
    print(f"Fetching weather data...")
    rainfall_data = []
    try:
        weather_url = f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=2017-01-01&end_date=2025-12-31&daily=precipitation_sum&timezone=Europe%2FBerlin"
        weather_response = requests.get(weather_url).json()
        
        dates = pd.to_datetime(weather_response['daily']['time'])
        rain = weather_response['daily']['precipitation_sum']
        weather_df = pd.DataFrame({'Date': dates, 'Rainfall': rain})
        
        for year in years:
            if year == 2026:
                rainfall_data.append(prop.get('rainfall', [0]*10)[-1]) 
            else:
                year_rain = weather_df[(weather_df['Date'].dt.year == year) & 
                                       (weather_df['Date'].dt.month >= 3) & 
                                       (weather_df['Date'].dt.month <= 8)]['Rainfall'].sum()
                rainfall_data.append(round(year_rain, 1) if not pd.isna(year_rain) else 0.0)
    except Exception as e:
        print(f"⚠️ Weather API failed. Using config data.")
        rainfall_data = prop.get('rainfall', [0]*10)

    # --- Fetch Satellite Data (Optical + Radar) ---
    area = ee.Geometry.Rectangle(bbox)
    data_list = []

    print(f"Fetching satellite data...")
    for year in years:
        start_date = f'{year}-03-01'
        end_date = f'{year}-08-31'
        
        s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(area).filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)).median().clip(area)
        
        ndvi = s2.normalizedDifference(['B8', 'B4']).rename('NDVI')
        ndwi = s2.normalizedDifference(['B3', 'B8']).rename('NDWI')
        ndmi = s2.normalizedDifference(['B8', 'B11']).rename('NDMI')
        
        s1 = ee.ImageCollection('COPERNICUS/S1_GRD') \
            .filterBounds(area).filterDate(start_date, end_date) \
            .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VV')) \
            .select('VV').median().clip(area)
        
        combined = ndvi.addBands(ndwi).addBands(ndmi).addBands(s1)
        stats = combined.reduceRegion(reducer=ee.Reducer.mean(), geometry=area, scale=10, maxPixels=1e9)
        
        data_list.append({
            'Year': year, 
            'NDVI': round(stats.get('NDVI').getInfo(), 3) if stats.get('NDVI').getInfo() else None,
            'NDWI': round(stats.get('NDWI').getInfo(), 3) if stats.get('NDWI').getInfo() else None,
            'NDMI': round(stats.get('NDMI').getInfo(), 3) if stats.get('NDMI').getInfo() else None,
            'Radar_VV': round(stats.get('VV').getInfo(), 3) if stats.get('VV').getInfo() else None
        })

    df = pd.DataFrame(data_list)
    df['Rainfall_mm'] = rainfall_data[:len(df)]
    
    csv_filename = f'{prop_name.replace(" ", "_")}_Data.csv'
    df.to_csv(csv_filename, index=False)

    # --- Generate Chart ---
    chart_filename = f'temp_chart_{prop_name.replace(" ", "_")}.png'
    plt.figure(figsize=(10, 5))
    plt.plot(df['Year'], df['NDVI'], color='green', marker='o', label='NDVI (Vegetation)')
    plt.plot(df['Year'], df['NDMI'], color='purple', marker='^', label='NDMI (Moisture)')
    plt.title(f"{prop_name} - 10 Year Indices Trend")
    plt.xlabel("Year"); plt.ylabel("Index Value"); plt.legend(); plt.grid(True)
    plt.savefig(chart_filename, bbox_inches='tight')
    plt.close()

    # --- KPI Calculation ---
    latest_rain = df.iloc[-1]['Rainfall_mm']
    latest_ndmi = df.iloc[-1]['NDMI']
    
    if latest_rain == 0 or pd.isna(latest_rain):
        resilience_score = "N/A"
        resilience_status = "Data Unavailable (No rainfall data)"
    else:
        avg_rain = df['Rainfall_mm'].mean()
        avg_ndmi = df['NDMI'].mean()
        rain_deficit = latest_rain - avg_rain
        ndmi_anomaly = latest_ndmi - avg_ndmi
        
        if rain_deficit < 0 and ndmi_anomaly > 0:
            resilience_score = "100.0%"
            resilience_status = "Highly Resilient (Dam is buffering the drought)"
        elif rain_deficit < 0 and ndmi_anomaly < 0:
            score_val = max(0.0, 100.0 - (abs(ndmi_anomaly / rain_deficit) * 100))
            resilience_score = f"{score_val:.1f}%"
            resilience_status = "Vulnerable (Peatland drying with rainfall)"
        else:
            resilience_score = "100.0%"
            resilience_status = "Stable / Healthy"

    # Add scientific disclaimer for small properties
    disclaimer = "\n\nNote: Visual satellite imagery is not included in this report. For properties smaller than 1 hectare, free Sentinel-2 imagery lacks the resolution for visual mapping. Drone orthomosaics are recommended for visual site monitoring."

    summary = f"In {years[-1]}, rainfall was {latest_rain} mm. NDVI is {df.iloc[-1]['NDVI']}, NDMI is {latest_ndmi}.\n\n" \
              f"PEATLAND RESILIENCE KPI: {resilience_score} - {resilience_status}{disclaimer}"

    # --- Generate PDF ---
    pdf = PDF()
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, f'Property: {prop_name}', new_x="LMARGIN", new_y="NEXT")
    pdf.set_font('Helvetica', '', 10)
    pdf.cell(0, 10, f'Report Date: November 2026', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 10, 'Executive Summary', new_x="LMARGIN", new_y="NEXT")
    pdf.set_font('Helvetica', '', 11)
    pdf.multi_cell(0, 8, summary)
    pdf.ln(10)
    
    # Add Chart
    pdf.image(chart_filename, x=15, w=180)
    
    output_filename = f'{prop_name.replace(" ", "_")}_Full_Report.pdf'
    pdf.output(output_filename)
    
    # Cleanup
    if os.path.exists(chart_filename): os.remove(chart_filename)
        
    print(f"✅ Success! {prop_name} report saved (Map excluded due to resolution limits).")

print("\nAll properties processed successfully!")
