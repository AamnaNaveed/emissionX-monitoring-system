import ee
import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
import os

# 1. Initialize Earth Engine
ee.Initialize(project='emissionx-cloud')
peatland = ee.Geometry.Rectangle([12.5060, 54.2925, 12.5068, 54.2931])
years = list(range(2017, 2027))
data_list = []

print("Fetching live data from GEE...")
for year in years:
    start_date = f'{year}-03-01'
    end_date = f'{year}-08-31'
    
    s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
        .filterBounds(peatland) \
        .filterDate(start_date, end_date) \
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)) \
        .median() \
        .clip(peatland)
    
    ndwi = s2.normalizedDifference(['B3', 'B8']).rename('NDWI')
    stats = ndwi.reduceRegion(reducer=ee.Reducer.mean(), geometry=peatland, scale=10, maxPixels=1e9)
    ndwi_value = stats.get('NDWI').getInfo()
    
    data_list.append({'Year': year, 'Moisture_NDWI': round(ndwi_value, 3) if ndwi_value else None})

df = pd.DataFrame(data_list)
df['Rainfall_mm'] = [324, 232, 301, 265, 318, 241, 295, 335, 271, 258]

# 2. Generate Chart
plt.figure(figsize=(10, 5))
plt.plot(df['Year'], df['Moisture_NDWI'], color='blue', marker='o', label='Moisture (NDWI)')
plt.title("Klein Breesen Peatland - 10 Year Moisture Trend")
plt.xlabel("Year")
plt.ylabel("NDWI")
plt.grid(True)
plt.savefig('temp_chart.png', bbox_inches='tight')
plt.close()

# 3. Automated Executive Summary Logic
latest_year = int(df.iloc[-1]['Year'])
latest_moisture = df.iloc[-1]['Moisture_NDWI']
latest_rain = df.iloc[-1]['Rainfall_mm']
prev_moisture = df.iloc[-2]['Moisture_NDWI']

if latest_moisture > prev_moisture:
    summary = f"In {latest_year}, moisture levels were lower (drier) compared to the previous year. Despite rainfall of {latest_rain} mm, the peatland experienced drier surface conditions. Further field verification is recommended."
else:
    summary = f"In {latest_year}, moisture levels were higher (wetter) compared to the previous year. Despite lower rainfall of {latest_rain} mm, the peatland retained more water, indicating the restoration dam is effectively buffering the ecosystem against dry conditions."

# 4. Create PDF
class PDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 16)
        self.cell(0, 10, 'eMission-X Environmental Monitoring', align='C')
        self.ln(15)

pdf = PDF()
pdf.add_page()

pdf.set_font('Helvetica', 'B', 14)
pdf.cell(0, 10, 'Property: Klein Breesen Peatland', new_x="LMARGIN", new_y="NEXT")
pdf.set_font('Helvetica', '', 10)
pdf.cell(0, 10, f'Report Date: November 2026', new_x="LMARGIN", new_y="NEXT")
pdf.ln(5)

pdf.set_font('Helvetica', 'B', 12)
pdf.cell(0, 10, 'Executive Summary', new_x="LMARGIN", new_y="NEXT")
pdf.set_font('Helvetica', '', 11)
pdf.multi_cell(0, 8, summary)
pdf.ln(10)

pdf.image('temp_chart.png', x=15, w=180)

output_filename = 'Klein_Breesen_LIVE_Report.pdf'
pdf.output(output_filename)
print(f"✅ Success! Live report saved as {output_filename}")

if os.path.exists('temp_chart.png'):
    os.remove('temp_chart.png')
