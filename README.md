# eMission-X Environmental Monitoring System (EMS)

An automated, modular environmental monitoring system designed for **eMission-X gGmbH**. 

This system pulls satellite and weather data to automatically generate monthly scientific reports on rewetting progress, peatland restoration, and ecosystem resilience across eMission-X properties.

## 🏗️ System Architecture

The system is built in Python and is designed to be fully modular.

1. **Configuration:** Properties are managed via a `config.json` file, allowing new plots to be added without changing the core code.
2. **Data Pipeline:** Automatically fetches Sentinel-2 (NDVI, NDWI, NDMI) and official weather data.
3. **Output Engine:** Generates a PDF "Executive Briefing" with charts and automated scientific summaries.
4. **Archiving:** Automatically saves raw numerical data to CSV files to build a permanent historical database.

## 📂 Repository Structure

*   `config.json`: The list of properties, boundaries, and coordinates.
*   `scripts/`: The Python source code.
    *   `ultimate_pipeline.py`: The complete, integrated data engine.
*   `data/`: The historical database (CSVs).
*   `requirements.txt`: The Python dependencies needed to run the system.

## 🚀 Current Status (Phases 1-3 Complete)

The Python backend is fully functional. When run, the system will:
1. Connect to Google Earth Engine and the Open-Meteo Weather API.
2. Fetch 10 years of historical data for all properties listed in `config.json`.
3. Calculate Vegetation (NDVI), Water (NDWI), and Moisture (NDMI) indices.
4. Generate automated PDF reports with 3-line charts.
5. Save the raw data to CSV files for long-term monitoring.

*   *See the `Klein_Breesen_Full_Report.pdf` and `data/Klein_Breesen_Data.csv` in this repository for sample outputs.*

## 💻 Development Roadmap

*   [x] **Phase 1:** Build the automated PDF generator and charting engine.
*   [x] **Phase 2:** Connect to Google Earth Engine Python API for live data fetching.
*   [x] **Phase 3:** Implement modular config logic, CSV archiving, and live weather APIs.
*   [ ] **Phase 4:** Dockerize the application for deployment on the eMission-X Synology NAS.

## 👩‍💻 Author
**Aamna Naveed**  
*Scientific Monitoring & GIS Developer, eMission-X*
