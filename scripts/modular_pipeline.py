import ee
import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
import os
import json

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
    rainfall_data = prop['rainfall']
    
    print(f"Processing {prop_name}...")
    
    # Create geometry
    area = ee.Geometry.Rectangle(bbox)
    data_list = []

    # Fetch satellite data for this specific property
    for year in years:
        start_date = f'{year}-03-01'
        end_date = f'{year}-08-31'
        
        s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(area) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)) \
            .median() \
            .clip(area)
        
        ndwi = s2.normalizedDifference(['B3', 'B8']).rename('NDWI')
        stats = ndwi.reduceRegion(reducer=ee.Reducer.mean(), geometry=area, scale=10, maxPixels=1e9)
        ndwi_value = stats.get('NDWI').getInfo()
        
        data_list.append({'Year': year, 'Moisture_NDWI': round(ndwi_value, 3) if ndwi_value else None})

    df = pd.DataFrame(data_list)
    df['Rainfall_mm'] = rainfall_data

    # Generate Chart
    chart_filename = f'temp_chart_{prop_name.replace(" ", "_")}.png'
    plt.figure(figsize=(10, 5))
    plt.plot(df['Year'], df['Moisture_NDWI'], color='blue', marker='o')
    plt.title(f"{prop_name} - 10 Year Moisture Trend")
    plt.xlabel("Year")
    plt.ylabel("NDWI")
    plt.grid(True)
    plt.savefig(chart_filename, bbox_inches='tight')
    plt.close()

    # Automated Logic
    latest_moisture = df.iloc[-1]['Moisture_NDWI']
    prev_moisture = df.iloc[-2]['Moisture_NDWI']
    
    if latest_moisture > prev_moisture:
        summary = f"In {years[-1]}, moisture levels decreased (drier) compared to the previous year."
    else:
        summary = f"In {years[-1]}, moisture levels increased (wetter) compared to the previous year, indicating resilience."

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
    
    output_filename = f'{prop_name.replace(" ", "_")}_LIVE_Report.pdf'
    pdf.output(output_filename)
    
    # Cleanup
    if os.path.exists(chart_filename):
        os.remove(chart_filename)
        
    print(f"✅ Success! {prop_name} report saved as {output_filename}")

print("All properties processed successfully!")
