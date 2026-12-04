# eMission-X Environmental Monitoring System (EMS)

An automated, modular environmental monitoring system designed for **eMission-X gGmbH**. 

This system pulls satellite and weather data to automatically generate monthly scientific reports on rewilding progress, peatland restoration, and ecosystem resilience across eMission-X properties.

## 🏗️ System Architecture

The system is built in Python and is designed to be fully modular and deployable via Docker on eMission-X's local server infrastructure (Synology NAS).

1. **Configuration:** Properties are managed via a `config.json` file, allowing new plots to be added without changing the core code.
2. **Data Pipeline:** Automatically fetches Sentinel-2 (NDVI, NDWI, NDMI), Sentinel-1 (Radar), and official DWD weather data.
3. **Output Engine:** Generates a monthly PDF "Executive Briefing" with charts, maps, and automated scientific summaries.

## 📂 Repository Structure

*   `config.json`: The list of properties, boundaries, and coordinates.
*   `scripts/`: The Python source code.
    *   `generate_pdf.py`: The report generation engine (Phase 1).
    *   `fetch_data.py`: The satellite and weather API pipeline (Phase 2).
*   `requirements.txt`: The Python dependencies needed to run the system.

## 🚀 Current Status (Phase 1 Complete)

The **Output Engine** is currently functional. It reads historical data (Klein Breesen Peatland), generates a 10-year trend chart, and uses automated logic to write a scientific executive summary into a clean PDF report.

*   *See the `Klein_Breesen_Report_2026_Final.pdf` in this repository for a sample output.*

## 💻 Development Roadmap

*   [x] **Phase 1:** Build the automated PDF generator and charting engine.
*   [ ] **Phase 2:** Connect to Google Earth Engine Python API and DWD Weather API for live data fetching.
*   [ ] **Phase 3:** Dockerize the application for deployment on the eMission-X Synology NAS.
*   [ ] **Phase 4:** Add automated email delivery and Ecological KPI calculations.

## 👩‍💻 Author
**Aamna Naveed**  
*Scientific Monitoring & GIS Developer, eMission-X*
