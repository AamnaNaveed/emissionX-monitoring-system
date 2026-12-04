import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
import os

# 1. Define the property and load data
property_name = "Klein Breesen Peatland"
data = {
    'Year': [2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026],
    'Moisture_NDWI': [-0.728, -0.642, -0.642, -0.626, -0.718, -0.649, -0.694, -0.677, -0.613, -0.704],
    'Rainfall_mm': [324, 232, 301, 265, 318, 241, 295, 335, 271, 258]
}
df = pd.DataFrame(data)

# 2. Generate the Chart
plt.figure(figsize=(10, 5))
plt.plot(df['Year'], df['Moisture_NDWI'], color='blue', marker='o', label='Moisture (NDWI)')
plt.title(f"{property_name} - 10 Year Moisture Trend")
plt.xlabel("Year")
plt.ylabel("NDWI")
plt.grid(True)
plt.savefig('temp_chart.png', bbox_inches='tight')
plt.close()

# 3. Corrected Automated Logic for Executive Summary
latest_year = int(df.iloc[-1]['Year'])
latest_moisture = df.iloc[-1]['Moisture_NDWI']
latest_rain = df.iloc[-1]['Rainfall_mm']
prev_moisture = df.iloc[-2]['Moisture_NDWI']

# Because NDWI is negative, a SMALLER number means WETTER. 
# e.g., -0.613 is wetter than -0.704.
if latest_moisture > prev_moisture:
    summary = f"In {latest_year}, moisture levels were lower (drier) compared to the previous year. Despite rainfall of {latest_rain} mm, the peatland experienced drier surface conditions. Further field verification is recommended."
else:
    summary = f"In {latest_year}, moisture levels were higher (wetter) compared to the previous year. Despite lower rainfall of {latest_rain} mm, the peatland retained more water, indicating the restoration dam is effectively buffering the ecosystem against dry conditions."

# 4. Create the PDF
class PDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 16)
        self.cell(0, 10, 'eMission-X Environmental Monitoring', align='C')
        self.ln(15)

pdf = PDF()
pdf.add_page()

# Title
pdf.set_font('Helvetica', 'B', 14)
pdf.cell(0, 10, f'Property: {property_name}', new_x="LMARGIN", new_y="NEXT")
pdf.set_font('Helvetica', '', 10)
pdf.cell(0, 10, f'Report Date: November 2026', new_x="LMARGIN", new_y="NEXT")
pdf.ln(5)

# Executive Summary
pdf.set_font('Helvetica', 'B', 12)
pdf.cell(0, 10, 'Executive Summary', new_x="LMARGIN", new_y="NEXT")
pdf.set_font('Helvetica', '', 11)
pdf.multi_cell(0, 8, summary)
pdf.ln(10)

# Add the Chart
pdf.image('temp_chart.png', x=15, w=180)

# 5. Save the PDF
output_filename = 'Klein_Breesen_Report_2026_Final.pdf'
pdf.output(output_filename)
print(f"✅ Success! Report saved as {output_filename}")

# Cleanup
if os.path.exists('temp_chart.png'):
    os.remove('temp_chart.png')
