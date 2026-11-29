# Group 3
# Jakob, Sebastian, Vsevolod, Zihan

"""
CHC Contamination Analysis:
1. Data Loading and Cleaning
2. Well Modeling
3. Site Mapping
4. Interactive Visualization
5. Trend Analysis and Forecast
    
Output:
    - result/tidy.csv
    - result/summary.csv
    - result/site_map.png
    - result/site_map.html
    - result/interactive.html
    - result/verdicts.csv
    - result/prediction_plot.png
"""

import os

# Create result directory
os.makedirs("result", exist_ok=True)

# =============================================================================
# TASK 1: Data Loading and Cleaning
# =============================================================================
print("\n" + "="*70)
print("TASK 1: Data Loading and Cleaning")
print("="*70)
try:
    from load_tidy_data import load_raw_well_data, combine_well_data, fill_missing_values, calculate_total_chc
    
    # Load raw well data from data/
    wells_data = load_raw_well_data(data_dir="data")
    if not wells_data:
        raise FileNotFoundError("No Excel files found in data/.")
    print(f"Loaded {len(wells_data)} well files.")
    
    # Combine into tidy format
    combined_df = combine_well_data(wells_data)
    print(f"Combined shape: {combined_df.shape}")
    
    # Fill missing values
    missing_before = combined_df[["PCE", "TCE", "1,2-DCE", "VC"]].isna().sum().sum()
    filled_df = fill_missing_values(combined_df)
    missing_after = filled_df[["PCE", "TCE", "1,2-DCE", "VC"]].isna().sum().sum()
    print(f"Missing values: {missing_before} -> {missing_after}")
    
    # Calculate total CHC concentration
    tidy_df = calculate_total_chc(filled_df)
    
    # Save tidy data
    tidy_df.to_csv("result/tidy.csv", index=False)
    print("Saved to: result/tidy.csv")
    
    print("\nTask 1 Verification:")
    print(f"   - Shape: {tidy_df.shape}")
    print(f"   - Wells: {tidy_df['well_id'].nunique()}")
    print(f"   - Compounds: {list(tidy_df[['PCE', 'TCE', '1,2-DCE', 'VC']].columns)}")
    print(f"   - Date range: {tidy_df['date'].min()} to {tidy_df['date'].max()}")
    
except Exception as e:
    print(f"\nTask 1 Failed: {e}")
    
# =============================================================================
# TASK 2: Well Modeling
# =============================================================================
print("\n" + "="*70)
print("TASK 2: Well Modeling")
print("="*70)
try:
    from load_tidy_data import load_tidy
    from wells import build_network
    
    # Load tidy data
    tidy_df = load_tidy("result/tidy.csv")
    print(f"Loaded {len(tidy_df)} rows, {tidy_df['well_id'].nunique()} wells.")
    
    # Build well network
    network = build_network(tidy_df)
    print(f"Created network with {len(network)} wells.")
    
    # Generate summary table
    summary_df = network.to_summary_dataframe()
    summary_df.to_csv("result/summary.csv")
    print("Saved to: result/summary.csv")
    
    print("\nTask 2 Verification:")
    print(f"   - Wells with VC: {len(network.wells_with_vc())}")
    print(f"   - Severely polluted (> 8000 µg/L): {len(network.severely_polluted_wells())}")

except Exception as e:
    print(f"\nTask 2 Failed: {e}")

# =============================================================================
# TASK 3: Site Mapping
# =============================================================================
print("\n" + "="*70)
print("TASK 3: Site Mapping")
print("="*70)
try:
    from load_tidy_data import load_tidy
    from gis import load_coordinates
    from plot import site_map, interactive_site_map
    
    # Load data
    tidy_df = load_tidy("result/tidy.csv")
    coord_df = load_coordinates("data/sampling_point_coordinates.csv")
    print(f"Loaded data for {len(coord_df)} wells.")
    
    # Create static site map
    site_map(
        coord_df=coord_df, 
        tidy_df=tidy_df,
        dem_path="data/dgm1_32_512_5412_1_bw_2023.xyz",
        date_str="2025-06-24",
        output_path="result/site_map.png"
        )
    
    # Create interactive site map
    interactive_site_map(
        coord_df=coord_df, 
        tidy_df=tidy_df,
        output_path="result/site_map.html"
        )
    
except Exception as e:
    print(f"\nTask 3 Failed: {e}")

# =============================================================================
# TASK 4: Interactive Visualization
# =============================================================================
print("\n" + "="*70)
print("TASK 4: Interactive Visualization")
print("="*70)
try:
    from load_tidy_data import load_tidy
    from plot import interactive_compound_plot
    
    # Load data
    tidy_df = load_tidy("result/tidy.csv")
    print(f"Loaded {len(tidy_df)} rows.")
    
    # Create interactive plot
    interactive_compound_plot(
        tidy_df=tidy_df,
        output_path="result/interactive.html"
        )

except Exception as e:
    print(f"\nTask 4 Failed: {e}")

# =============================================================================
# TASK 5: Trend Analysis and Forecast
# =============================================================================
print("\n" + "="*70)
print("TASK 5: Trend Analysis and Forecast (16.09.2026)")
print("="*70)
try:
    from load_tidy_data import load_tidy
    from stats import forecast_2026
    from plot import prediction_plot
    
    # Load data
    tidy_df = load_tidy("result/tidy.csv")
    coord_df = load_coordinates("data/sampling_point_coordinates.csv")
    print(f"Loaded data for {len(coord_df)} wells.")
    
    # Fit trends and forecast
    verdict_df = forecast_2026(tidy_df, target_date="2026-09-16")
    print(f"Forecasted for {len(verdict_df)} wells.")
    
    # Save verdict table
    verdict_df.to_csv("result/verdicts.csv")
    print("Saved to: result/verdicts.csv")
    
    # Create prediction map
    prediction_plot(
        tidy_df=tidy_df,
        verdict_df=verdict_df,
        prediction_date="2026-09-16",
        output_path="result/prediction_plot.png"
    )
    
    print("\nTask 5 Verification:")
    increasing = verdict_df[verdict_df["slope"] > 0]
    high_forecast = verdict_df[verdict_df["forecast_2026"] > 8000]
    print(f"   - Wells with increasing trends: {len(increasing)}")
    print(f"   - Wells forecasted > 8000 µg/L: {len(high_forecast)}")
    
    print("\nTrend Summary:")
    print(verdict_df[["well_id", "slope", "r2", "forecast_2026"]])
    
    if not increasing.empty:
        print("\nIncreasing Trends:")
        print(increasing[["well_id", "slope", "r2"]])
        
    if not high_forecast.empty:
        print("\nHigh Forecast (> 8000 µg/L):")
        print(high_forecast[["well_id", "forecast_2026"]])
    
except Exception as e:
    print(f"\nTask 5 Failed: {e}")
    
