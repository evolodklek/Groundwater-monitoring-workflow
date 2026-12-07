# Groundwater monitoring workflow for Chlorinated Hydrocarbons

A modular Python workflow that turns raw groundwater-monitoring records into one validated dataset, maps, trend forecasts and an HTML dashboard. Developed for the Advanced Scientific Programming (Python) course at the University of Tübingen.

## Background

Chlorinated hydrocarbons (CHCs) were detected at a contaminated site in southwest Germany with 11 monitoring wells (B1, B2, B3, D1, D2, GWM18 to GWM23). The workflow covers four compounds: tetrachloroethylene (PCE), trichloroethylene (TCE), 1,2-dichloroethene (1,2-DCE) and vinyl chloride (VC). All coordinates are in ETRS89 / UTM zone 32N (EPSG:25832).

## What the workflow does

1. **Loads and cleans** the concentration records from 11 Excel files (213 records, 1988-05-04 to 2025-12-16) and combines them into one tidy dataset. Missing values (37 in the raw data) are filled with the mean value of each well, so none remain.
2. **Calculates** the total CHC concentration for each well on each sampling date.
3. **Models each well** with a `Well` class that checks whether vinyl chloride has been detected and whether total CHCs exceed 8,000 µg/L, and writes a per-well summary.
4. **Links the data to space** by joining concentrations to well coordinates and a local digital elevation model (DEM) cropped to the well area plus a 20 m buffer, and creating a hillshade for the map background.
5. **Maps** the results as a static map (PNG) and an interactive map (HTML) with a date selector. Concentrations are shown on a log scale, VC detections are marked with red circles and severe pollution with red stars.
6. **Compares compounds** in an interactive Plotly figure with selectors for sampling date and compound.
7. **Forecasts** the total CHC concentration for each well on 16 September 2026 with a linear regression, and reports slope, R² and RMSE per well. Historical data and the forecast are plotted together, one subplot per well.
8. **Delivers everything** in an HTML results dashboard.

## Input data

| File | Content |
|---|---|
| `CHCs concentration_B1.xlsx`, `_B2`, `_B3`, `_D1`, `_D2` | CHC concentrations for five wells |
| `CHCs concentration_GWM18.xlsx` to `_GWM23` | CHC concentrations for six wells |
| `sampling_point_coordinates.csv` | Well positions (semicolon-separated; columns `Point`, `Rechtswert (m)`, `Hochwert (m)`) |
| `dgm1_32_512_5412_1_bw_2023.xyz` | Local DEM |

## Project structure

| Script | Purpose |
|---|---|
| `load_tidy_data.py` | Loads and combines the 11 concentration files, fills missing values, computes total CHC, saves `result/tidy.csv` |
| `[well_model.py]` | `Well` class and per-well summary, saves `result/summary.csv` |
| `[site_mapping.py]` | Loads coordinates (`load_coordinates`) and the DEM, builds the hillshade, creates the static and interactive site maps |
| `[interactive_plot.py]` | Interactive Plotly figure with date and compound selectors, saves `result/interactive.html` |
| `[trend_forecast.py]` | Linear-regression trends and the 16.09.2026 forecast, saves `prediction_plot.png` |
| `[dashboard.py]` | Assembles `dashboard.html` from all results |
| `run_all_tasks.py` | Runs Tasks 1 to 5 in order and builds the dashboard |

## Outputs

| File | Content |
|---|---|
| `result/tidy.csv` | Combined, cleaned dataset (213 rows, 7 columns) |
| `result/summary.csv` | Per-well summary (total CHC, VC detected, severe pollution) |
| `site_map.png`, `site_map.html` | Static and interactive site maps |
| `result/interactive.html` | Interactive compound comparison |
| `prediction_plot.png` | Historical concentrations and forecast per well |
| `dashboard.html` | Combined results dashboard |

## Output illustrations

All figures below are produced by `run_all_tasks.py` and saved in the `result/` folder.

### Site map

Total CHC concentration at the 11 monitoring wells on 2025-06-24 (log scale), on a hillshade made from the local DEM. The interactive version (`site_map.html`) has a date selector, marks VC detections with red circles and wells above 8,000 µg/L with red stars.

![Static site map showing total CHC concentrations on 2025-06-24](result/site_map.png)

### Trend analysis and forecast

One subplot per well. The solid blue line shows the observed total CHC concentration, the dashed orange line connects the last observation to the linear-regression forecast, and the cross marks the forecast for 16 September 2026. Note that each subplot has its own y-axis scale.

![Historical total CHC concentrations and forecast for 16.09.2026 for each well](result/prediction_plot.png)

### Interactive outputs

The Plotly figures  and the dashboard are interactive and cannot be displayed directly in this README. Download the files and open them in a browser.

## Key results

- **VC detected** in 6 of 11 wells: B1, B2, B3, D1, D2 and GWM23.
- **Severely polluted** (> 8,000 µg/L) in 2 wells: B1 and B3.
- **Trends:** only GWM23 shows an increasing trend (+7.06 µg/L/year), and its fit is essentially zero (R² = 0.001). All other wells show decreasing trends.
- **Forecast for 16.09.2026:** no well is predicted to exceed 8,000 µg/L.

## Limitations

- The linear model is simple. R² is below 0.35 for 10 of 11 wells, and only B3 (0.65) and D2 (0.74) have a moderate to good fit. RMSE is large for B1 and B3, whose early values reached 88,000 and 128,000 µg/L. Forecasts should be read as rough indications of direction, not as precise predictions.
- Linear extrapolation gives zero (negative values clipped) for B1, B3 and D2, which is a model artefact. Real concentrations do not reach exactly zero.
- Sampling is very uneven, with a gap between 1998/2013 and 2016 for most wells and dense sampling afterwards. This strongly influences the regression.
- Filling missing values with the well mean can bias trends and smooth out peaks.

## Requirements

Python 3 with `pandas`, `numpy`, `openpyxl`, `matplotlib`, `plotly`, `geopandas`, `shapely`, `rasterio` and `affine`.

```
conda install -c conda-forge pandas numpy openpyxl matplotlib plotly geopandas shapely rasterio affine
```

## Usage

Place the input data in the project folder and run:

```
python run_all_tasks.py
```

Then open `dashboard.html` in a browser. The dashboard embeds the interactive HTML files, so keep it in the same folder as `site_map.html`, `interactive.html` and the PNG files.

## Project structure

| Script | Purpose |
|---|---|
| `load_tidy_data.py` | Loads and combines the 11 concentration
