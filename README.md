# The Path of Totality... and Regret

### A Geospatial and Statistical Analysis of Post-Eclipse Visual Discomfort

## Project Overview
On April 8, 2024, a total solar eclipse crossed North America. Despite aggressive public health campaigns warning observers to use ISO-certified viewing equipment, a massive post-eclipse spike in internet searches for "eyes hurt" was recorded across digital networks. 

This project bridges astrophysics and behavioral data science to mathematically quantify this phenomenon. By engineering a custom spatial pipeline that maps 205 Designated Market Areas (DMAs) from Google Trends directly against NASA's verified vector centerline, this research proves a massive, statistically significant correlation between a population's physical proximity to the eclipse trajectory and subsequent localized inquiries regarding eye pain.

### Key Result
* **Sample Size (N):** 205 DMAs
* **Spearman Rank Correlation (rs):** -0.816
* **P-Value (p):** 2.68e-50
> Conclusion: The data definitively demonstrates a massive negative correlation. As the geographic distance from the path of totality increases, the relative search volume for visual discomfort decays exponentially toward zero.

---

## Data Engineering & Architecture
Building a mathematically sound dataset linking astrophysics to human telemetry required overcoming several severe data science hurdles:

### 1. Defeating the Google Trends "Relative Scaling" Trap
Google Trends suppresses raw counts, instead forcing local datasets into a relative 0-100 index based on the maximum in the requested area. Initial attempts to scrape data state-by-state destroyed the dataset's relative variance (e.g., Honolulu, HI received a local maximum of "100" alongside Columbus, OH). 
* **The Fix:** The architecture was refactored to execute a single nationwide query, ensuring all 205 geographic zones were strictly scaled against the exact same national baseline.

### 2. Solving the "Springfield" Anomaly (Fuzzy Joining)
Geographic nomenclature is highly redundant. Joining Google's complex DMA syntax (e.g., "Dallas-Ft. Worth TX") with standard city coordinates requires precision to avoid mapping the search volume of Columbus, OH to the physical distance of Columbus, GA.
* **The Fix:** Engineered a robust parsing script utilizing Regular Expressions (RegEx) to isolate state constraints and Levenshtein Distance matching (fuzzy logic) to pair typographical variations seamlessly and safely.

### 3. Spatial Cartography Mathematics
Calculating geographic proximity over a spherical Earth using standard Lat/Lon coordinates (EPSG:4326) introduces severe lateral distortion.
* **The Fix:** Deployed GeoPandas to mathematically project all coordinate pairs onto a 2D Cartesian plane via the North America Albers Equal Area Conic (EPSG:5070). A spatial engine then calculated the exact perpendicular distance (in kilometers) from the urban centroid directly to the NASA vector geometry.

---

## Repository Structure

* **`distance_extraction.py`**: Ingests raw US City coordinates and NASA's `center.shp` shapefile. Executes the EPSG:5070 projection and calculates physical minimum distances.
* **`DMA_mapping.py`**: The data integration hub. Parses raw Google Trends DMA strings, executes the fuzzy spatial join against the distance dataset, and compiles the final normalized array.
* **`plotting.py`**: Imports the finalized dataset to run `scipy.stats.spearmanr` math and generate high-resolution scatter plots and spatial heatmaps using `seaborn`.
* **`results.csv`**: The synthesized master dataset containing 205 DMAs, their exact distances to totality, and their scaled search volumes.
* **`/assets/`**: Contains the generated visual results (Heatmaps, Scatter Plots, and NASA Vectors).

---

## Visualizations

### 1. Spatial Heatmap 
*Displays the extreme clustering of search volume aligning perfectly with the eclipse trajectory.*
*(Add an image link here to your heatMap.png once uploaded to the repo)*

### 2. Exponential Decay Matrix
*Scatter plot confirming the rs = -0.816 correlation. As distance expands, inquiry volume collapses.*
*(Add an image link here to your correspondance.png once uploaded to the repo)*

---

## Academic Context
This project was developed as a comprehensive final analysis for MAT1007: Statistical Thinking and Probability at the Shiv Nadar Institute of Eminence. 

* **Data Sources:** * NASA Scientific Visualization Studio (.shp trajectories)
  * Google Trends (Geospatial Telemetry)
  * SimpleMaps (US Cities Coordinates Database)