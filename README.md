# eMission-X Environmental Monitoring System (EMS)

An automated, modular environmental monitoring system designed for **eMission-X gGmbH**. 

This system pulls satellite and weather data to automatically generate monthly scientific reports on rewetting progress, peatland restoration, and ecosystem resilience across eMission-X properties.

## 🏗️ System Architecture

The system is built in Python and is designed to be fully modular and deployable via Docker on eMission-X's local server infrastructure.

1. **Configuration:** Properties are managed via a `config.json` file, allowing new plots to be added without changing the core code.
2. **Data Pipeline:** Automatically fetches Sentinel-2 (NDVI, NDWI, NDMI), Sentinel-1 Radar (VV), and official weather data (Open-Meteo API).
3. **Output Engine:** Generates a PDF "Executive Briefing" with a historical trend chart and automated scientific summaries.
4. **Archiving:** Automatically saves raw numerical data to CSV files to build a permanent historical database.

## 📂 Repository Structure

*   `config.json`: The list of properties, boundaries, and coordinates.
*   `scripts/modular_pipeline.py`: The complete Python data engine.
*   `results/`: The output folder containing generated PDF reports and CSV databases.
*   `requirements.txt`: The Python dependencies needed to run the system.
*   `Dockerfile`: The configuration to build the containerized app for the Synology NAS.

## 🚀 Current Features (V2.0)

The system is fully functional and containerized. When run, the system will:
1. Connect to Google Earth Engine and the Open-Meteo Weather API.
2. Fetch 10 years of historical data for all properties listed in `config.json`.
3. Calculate Vegetation (NDVI), Water (NDWI), Vegetation Moisture (NDMI), and **Radar Soil Moisture (Sentinel-1 VV)** indices.
4. Calculate a **Peatland Resilience KPI** based on rainfall deficits vs. moisture anomalies.
5. Generate automated PDF reports with historical charts and automated text.
6. Save the raw data to CSV files for long-term monitoring.
7. Log **Cloud Cover Warnings** to ensure scientific transparency.

*Note on Imagery: Visual satellite maps are omitted for properties smaller than 1 hectare, as free satellite resolution is too low. High-resolution drone orthomosaics are required for visual monitoring of these sites.*

## 🐳 Deployment on eMission-X Synology NAS

This system is fully Dockerized and ready to run on the eMission-X Synology DS220+ (Intel Celeron x86-64).

### Installation Steps
1. Install **Container Manager** (Docker) from the Synology Package Center.
2. Clone this repository to the Synology NAS:
   `git clone https://github.com/YourUsername/emissionx-monitoring-system.git`
3. Authenticate Google Earth Engine (Run this once on a local machine, then copy the `.config/earthengine` folder to the NAS):
   `earthengine authenticate`
4. Build the Docker image:
   `docker build -t emissionx-monitor .`
5. Run the container (This will execute the pipeline and save PDFs/CSVs to the `results/` folder):
   `docker run --rm -v $(pwd)/results:/app/results -v $(pwd)/.config:/root/.config emissionx-monitor`

### Automating Monthly Runs
To run this automatically on the 1st of every month, use the Synology **Task Scheduler** to run the `docker run` command as a scheduled task.

## 👩‍💻 Author
**Aamna Naveed**  
*Scientific Monitoring & GIS Developer, eMission-X*
