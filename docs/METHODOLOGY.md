# eMission-X Scientific Methodology

To ensure transparency and reproducibility, this document outlines the indices used in the automated monitoring system.

## 1. Sentinel-2 Optical Indices
*   **NDVI:** Measures vegetation health and density. Higher values indicate healthier plants.
*   **NDWI:** Measures surface water. Note: In peatlands, this can be influenced by vegetation density.
*   **NDMI (B8/B11):** Measures the moisture content inside the vegetation canopy. This is the preferred index for tracking drought stress.

## 2. Sentinel-1 Radar (SAR)
Because optical satellites cannot see through clouds or dense vegetation, we integrate Sentinel-1 Radar. Radar penetrates the canopy and bounces off the ground. Lower backscatter values indicate wetter soil.

## 3. Control Site Validation
To ensure our results are not caused by regional weather patterns, the system monitors a nearby unrestored control peatland (Müritz National Park). If the control site dries out but Klein Breesen remains wet, we have definitive proof that the restoration dam is working.
