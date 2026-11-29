# Group 3
# Jakob, Sebastian, Vsevolod, Zihan

import pandas as pd
import numpy as np
from affine import Affine
from matplotlib.colors import LightSource
import matplotlib.pyplot as plt
from shapely.geometry import Point
import geopandas as gpd

def load_coordinates(coord_path):
    """
    Load well coordinates from CSV (ETRS89 / UTM zone 32N).
    Handles semicolon delimiters.
    
    Args:
        coord_path (str): Path to sampling_point_coordinates.csv
        
    Returns:
        DataFrame: Columns: well_id, x (Rechtswert), y (Hochwert)
    """
    df = pd.read_csv(coord_path, delimiter=";")
    df = df.rename(columns={
        "Point": "well_id",
        "Rechtswert (m)": "x",
        "Hochwert (m)": "y"
        })
    return df

def merge_with_contamination(coord_df, tidy_df, date_str="2025-06-24"):
    """
    Merge well coordinates with contamination data for a specific date.
    For each well:
        - Uses the target date if available.
        - Falls back to the closest date if missing
    
    Args:
        coord_df (DataFrame): Well coordinates (from load_coordinates)
        tidy_df (DataFrame): Tidy data from Task 1
        date_str (str): Date to filter by (YYYY-MM-DD)
        
    Returns:
        DataFrame: Merged data with coordinates, total_chc_ug_L, and vc_exists
    """
    target_date = pd.to_datetime(date_str).date()
    
    # Get all well_ids from coordinates
    all_wells = coord_df["well_id"]
    well_data = []
    
    for well_id in all_wells:
        # Get all dates for this well
        well_dates = tidy_df[tidy_df["well_id"] == well_id]["date"].dt.date.unique()
        
        if not well_dates.size:
            # No data at all for this well
            print(f"No data found for well {well_id}. Skipping.")
            well_data.append({
                "well_id": well_id,
                "total_chc_ug_L": None,
                "vc_exists": False
                })
            continue
        
        if target_date in well_dates:
            # Use the target date
            well_df = tidy_df[(tidy_df["well_id"] == well_id) & 
                              (tidy_df["date"].dt.date == target_date)]
        else:
            # Find closest date for THIS WELL
            closest_date = min(well_dates, key=lambda d: abs((d - target_date).days))
            well_df = tidy_df[(tidy_df["well_id"] == well_id) & 
                              (tidy_df["date"].dt.date == closest_date)]
            print(f"No data for {well_id} on {date_str}. Using closest date: {closest_date}")
            
        # Extract total CHC and VC status
        if not well_df.empty:
            total_chc = well_df["total_chc_ug_L"].iloc[0]
            # Check if VC exists for this well on the selected date
            vc_exists = (well_df["VC"] > 0).any()
        
        well_data.append({
            "well_id": well_id,
            "total_chc_ug_L": total_chc,
            "vc_exists": vc_exists
            })
        
    # Convert to DataFrame and merge with coordinates
    summary_df = pd.DataFrame(well_data)
    merged = coord_df.merge(summary_df, on="well_id")
    
    return merged

def load_dem_raster(dem_path, coord_df):
    """
    Load DEM from XYZ file and convert to a 2D elevation array.
    Crops the DEM to the area surrounding the wells (+20 m buffer).
    Assumes a regular grid.
    CRS: ETRS89 / UTM zone 32N (EPSG:25832).
    
    Args:
        dem_path (str): Path to DEM XYZ file
        coord_df (DataFrame): Well coordinates to define the crop area
        
    Returns:
        tuple: (elevation 2D array, transform, crs, x_coords, y_coords)
    """
    df = pd.read_csv(dem_path, delimiter=" ", header=None, names=["x", "y", "z"])
    
    # Define a 20 m buffer around the wells to ensure full coverage
    buffer = 20
    
    # Calculate the bounding box for the crop area (with buffer)
    xmin = coord_df["x"].min() - buffer
    xmax = coord_df["x"].max() + buffer
    ymin = coord_df["y"].min() - buffer
    ymax = coord_df["y"].max() + buffer
    
    # Crop the DEM to the bounding box (only keep points within the area of interest)
    df_crop = df[
        (df["x"] >= xmin) &
        (df["x"] <= xmax) &
        (df["y"] >= ymin) &
        (df["y"] <= ymax)
        ].copy()
    
    # Get unique coordinates (assuming regular grid)
    x_coords = np.unique(df_crop["x"].to_numpy())
    y_coords = np.unique(df_crop["y"].to_numpy())
    nx, ny = len(x_coords), len(y_coords)
    
    # Create 2D elevation array
    elevation = np.full((ny, nx), np.nan)
    for _, row in df_crop.iterrows():
        i = np.asarray(x_coords == row["x"]).nonzero()[0][0]
        j = np.asarray(y_coords == row["y"]).nonzero()[0][0]
        elevation[j, i] = row["z"]
    
    # Check if y_coords are decreasing (DEM is flipped vertically)
    if y_coords[0] > y_coords[-1]:
        # Flip elevation array and y_coords to Cartesian order (y increases upward)
        elevation = elevation[::-1, :]
        y_coords = y_coords[::-1]
    print(f"Y-coordinates: {y_coords[0]} -> {y_coords[-1]} (Flipped: {y_coords[0] > y_coords[-1]})")
    
    # Create affine transform for georeferencing
    transform = Affine.translation(x_coords[0], y_coords[0]) * \
        Affine.scale(x_coords[1] - x_coords[0], y_coords[1] - y_coords[0])
        
    # CRS: ETRS89 / UTM zone 32N
    crs = "EPSG:25832"
    
    return elevation, transform, crs, x_coords, y_coords

def create_hillshade(dem_path, coord_df):
    """
    Create a hillshaded array from DEM for visualization.
    The DEM is automatically corrected for flipped y values and cropped to the well area.
    
    Args:
        dem_path (str): Path to DEM XYZ file
        coord_df (DataFrame): Well coordinates
        
    Returns:
        tuple: (hillshade array, extent [xmin, xmax, ymin, ymax])
    """
    elevation, transform, crs, x_coords, y_coords = load_dem_raster(dem_path, coord_df)
    
    # Create LightSource for hillshading
    light = LightSource(azdeg=315, altdeg=45)
    
    # Generate hillshade
    hillshade = light.shade(
        elevation,
        cmap=plt.get_cmap("gist_earth"),
        blend_mode="soft",
        vert_exag=0.1,  # Vertical exaggeration
        dx=1, dy=1
        )
    
    # Extent for imshow (left, right, bottom, top)
    extent = [x_coords[0], x_coords[-1], y_coords[0], y_coords[-1]]
    
    return hillshade, extent

def create_well_gdf(coord_df, crs="EPSG:25832"):
    """
    Create a GeoDataFrame of well locations in ETRS89 / UTM zone 32N.
    
    Args:
        coord_df (DataFrame): DataFrame with well_id, x, y columns
        crs (str): Coordinate system (default: EPSG:25832 for ETRS89 / UTM zone 32N)
        
    Returns:
        GeoDataFrame: Well locations with Point geometry
    """
    geometry = [Point(xy) for xy in zip(coord_df["x"], coord_df["y"])]
    gdf = gpd.GeoDataFrame(coord_df, geometry=geometry, crs=crs)
    return gdf

