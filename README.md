# Modular-groundwater-monitoring-workflow-
 Python workflow for groundwater monitoring data: validation, GIS mapping (GeoPandas, Plotly), threshold flags and trend forecasts, delivered as an HTML dashboard.

# Groundwater Monitoring Workflow: Chlorinated Hydrocarbons

A modular Python workflow that turns raw groundwater-monitoring records into one validated dataset, maps, trend forecasts and an HTML dashboard. Developed for the Advanced Scientific Programming (Python) course at the University of Tübingen.

## Background

Chlorinated hydrocarbons (CHCs) were detected at a contaminated site in southwest Germany with 11 monitoring wells: tetrachloroethylene (PCE), trichloroethylene (TCE), 1,2-dichloroethane (1,2-DCE) and vinyl chloride (VC). All coordinates are in ETRS89 / UTM zone 32N (EPSG:25832).

## What the workflow does

1. **Loads and cleans** the concentration records from 11 Excel files (213 records) and combines them into one dataset. Missing values are filled with the mean value of each well.
2. **Calculates** the total CHC concentration for each well on each sampling date.
3. **Models each well** with a `Well` class that checks whether vinyl chloride has been detected and whether total CHCs exceed 8,000 µg/L.
4. **Links the data to space** by joining concentrations to well coordinates and a local digital elevation model (DEM), and creating a hillshade for the map background.
5. **Maps** the results as a static map and an interactive Plotly map with a date selector, concentrations on a log scale, VC detections marked with red circles and severe pollution marked with red stars.
6. **Compares compounds** in an interactive Plotly figure with selectors for sampling date and compound.
7. **Forecasts** concentrations for each well with a linear regression (to 16 September 2026) and plots historical trends together with the prediction.
8. **Delivers everything** in an HTML results dashboard.

## Input data

| File | Content |
|---|---|
| `CHCs concentration_B1.xlsx`, `_B2`, `_B3`, `_D1`, `_D2` | CHC concentrations for five wells |
| `CHCs concentration_GWM18.xlsx` to `_GWM23` | CHC concentrations for six wells |
| `sampling_point_coordinates.csv` | Well positions |
| `dgm1_32_512_5412_1_bw_2023.xyz` | Local DEM |

## Project structure

| Script | Purpose |
|---|---|
| `load_tidy_data.py` | Loads and combines the 11 concentration
