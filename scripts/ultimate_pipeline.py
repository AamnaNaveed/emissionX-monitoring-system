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
    
    # --- Feature 1: Fetch Automated Rainfall from Open-Meteo ---
    print(f"Fetching weather data for {prop_name}...")
    rainfall_data = []
    
    try:
        # We ask for data up to the end of 2025 to ensure the API has it
        weather_url = f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=2017-01-01&end_date=2025-12-31&daily=precipitation_sum&timezone=Europe%2FBerlin"
        weather_response = requests.get(weather_url).json()
        
        dates = pd.to_datetime(weather_response['daily']['time'])
        rain = weather_response['daily']['precipitation_sum']
        weather_df = pd.DataFrame({'Date': dates, 'Rainfall': rain})
        
        # Sum rainfall for March-August each year
        for year in years:
            year_rain = weather_df[(weather_df['Date'].dt.year == year) & 
                                   (weather_df['Date'].dt.month >= 3) & 
                                   (weather_df['Date'].dt.month <= 8)]['Rainfall'].sum()
            rainfall_data.append(round(year_rain, 1))
            
        print("✅ Live weather data fetched successfully.")
        
    except Exception as e:
        print(f"⚠️ Weather API failed ({e}). Falling back to config.json rainfall data.")
        rainfall_data = prop['rainfall']

    # --- Feature 2 & 3: Calculate NDVI, NDWI, NDMI & Save to CSV ---
    area = ee.Geometry.Rectangle(bbox)
    data_list = []

    print(f"Fetching satellite data for {prop_name}...")
    for year in years:
        start_date = f'{year}-03-01'
        end_date = f'{year}-08-31'
        
        s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(area) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)) \
            .median() \
            .clip(area)
        
        # Calculate Indices
        ndvi = s2.normalizedDifference(['B8', 'B4']).rename('NDVI')
        ndwi = s2.normalizedDifference(['B3', 'B8']).rename('NDWI')
        ndmi = s2.normalizedDifference(['B8', 'B11']).rename('NDMI')
        
        # Combine and reduce
        combined = ndvi.addBands(ndwi).addBands(ndmi)
        stats = combined.reduceRegion(reducer=ee.Reducer.mean(), geometry=area, scale=10, maxPixels=1e9)
        
        # Get values (handle None safely)
        ndvi_val = stats.get('NDVI').getInfo()
        ndwi_val = stats.get('NDWI').getInfo()
        ndmi_val = stats.get('NDMI').getInfo()
        
        data_list.append({
            'Year': year, 
            'NDVI': round(ndvi_val, 3) if ndvi_val else None,
            'NDWI': round(ndwi_val, 3) if ndwi_val else None,
            'NDMI': round(ndmi_val, 3) if ndmi_val else None
        })

    df = pd.DataFrame(data_list)
    # If the API gave us 10 years of data, use it. Otherwise slice the config data to match.
    df['Rainfall_mm'] = rainfall_data[:len(df)]
    
    # Save to Master CSV
    csv_filename = f'{prop_name.replace(" ", "_")}_Data.csv'
    df.to_csv(csv_filename, index=False)
    print(f"✅ Saved raw data to {csv_filename}")

    # Generate Chart
    chart_filename = f'temp_chart_{prop_name.replace(" ", "_")}.png'
    plt.figure(figsize=(10, 5))
    plt.plot(df['Year'], df['NDVI'], color='green', marker='o', label='NDVI (Vegetation)')
    plt.plot(df['Year'], df['NDWI'], color='blue', marker='s', label='NDWI (Water)')
    plt.plot(df['Year'], df['NDMI'], color='purple', marker='^', label='NDMI (Moisture)')
    plt.title(f"{prop_name} - 10 Year Indices Trend")
    plt.xlabel("Year")
    plt.ylabel("Index Value")
    plt.legend()
    plt.grid(True)
    plt.savefig(chart_filename, bbox_inches='tight')
    plt.close()

    # Automated Summary Logic
    latest = df.iloc[-1]
    summary = f"In {years[-1]}, {prop_name} recorded a rainfall of {latest['Rainfall_mm']} mm. The vegetation health (NDVI) is {latest['NDVI']} and vegetation moisture (NDMI) is {latest['NDMI']}. The data has been archived to a master CSV for long-term trend analysis."

    # Generate PDF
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
    
    pdf.image(chart_filename, x=15, w=180)
    
    output_filename = f'{prop_name.replace(" ", "_")}_Full_Report.pdf'
    pdf.output(output_filename)
    
    # Cleanup chart
    if os.path.exists(chart_filename):
        os.remove(chart_filename)
        
    print(f"✅ Success! {prop_name} report saved as {output_filename}")

print("\nAll properties processed successfully! Check your folder for PDFs and CSVs.")
