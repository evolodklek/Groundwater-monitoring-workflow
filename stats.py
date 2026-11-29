# Group 3
# Jakob, Sebastian, Vsevolod, Zihan

import numpy as np
from sklearn.metrics import r2_score, root_mean_squared_error
import pandas as pd

def fit_trend(x, y):
    """
    Fit a linear regression (y = slope * x + intercept) and compute R² and RMSE.
    
    Args:
        x ( array-like): Independent variable (e.g., years or dates).
        y ( array-like): Dependent variable (e.g., total CHC concentration).
        
    Returns:
        dict: {
            "slope": float,
            "intecept": float,
            "r2": float,
            "rmse": float
            }
    """
    # Remove NaN values
    mask = ~(np.isnan(x) | np.isnan(y))
    x_clean = np.array(x)[mask]
    y_clean = np.array(y)[mask]
    
    if len(x_clean) < 2:
        return {
            "slope": np.nan,
            "intecept": np.nan,
            "r2": np.nan,
            "rmse": np.nan
            }
    
    # Fit linear regression (order=1)
    coeffs = np.polyfit(x_clean, y_clean, 1)
    slope, intercept = coeffs
    
    # Predict and compute metrics
    y_pred = np.polyval(coeffs, x_clean)
    r2 = r2_score(y_clean, y_pred)
    rmse = root_mean_squared_error(y_clean, y_pred)
    
    return {
        "slope": float(slope),
        "intercept": float(intercept),
        "r2": r2,
        "rmse": rmse
        }

def predict_future(coeffs, x_future):
    """
    Predict y for a future x value using fitted coefficients.
    
    Args:
        coeffs (list/tuple): [slope, intercept] from np.polyfit.
        x_future (float): Future x value (e.g., year 2026.74 for 26.09.2026)
        
    Returns:
        float: Predicted y value.
    """
    
    return float(np.polyval(coeffs, x_future))

def forecast_2026(tidy_df, target_date="2026-09-16"):
    """
    Forecast total CHC concentration for all wells on 16.09.2026.
    Uses linear regression on decimal years (e.g., 2025.5 for mid-2025) for both:
        - Sampling dates
        - Target date (2026-09-16 -> 2026.71)
    
    Args:
        tidy_df (DataFrame): Tidy data from Task 1.
        target_date (str): Date to forecast (YYYY-MM-DD).
        
    Returns:
        DataFrame: Columns: well_id, slope, intercept, r2, rmse, forecast_2026
    """
    # Helper function to convert datetime to decimal year (handles Series and Timestamp)
    def to_decimal_year(date_input):
        if isinstance(date_input, pd.Series):
            year = date_input.dt.year
            day_of_year = date_input.dt.dayofyear
        else:
            year = date_input.year
            day_of_year = date_input.dayofyear
        return year + (day_of_year / 365.0)
    
    # Aggregate to mean total CHC per well per date (in case of duplicates)
    daily_df = tidy_df.groupby(["well_id", "date"])["total_chc_ug_L"].mean().reset_index()
    
    # Convert sampling dates to decimal years
    daily_df["decimal_year"] = to_decimal_year(daily_df["date"])
    
    # Convert target date to decimal year (2026-09-16 -> 2026.71)
    target_decimal_year = to_decimal_year(pd.to_datetime(target_date))
    
    results = []
    for well_id, well_data in daily_df.groupby("well_id"):
        x = well_data["decimal_year"]
        y = well_data["total_chc_ug_L"]
        
        trend = fit_trend(x, y)
        forecast = predict_future([trend["slope"], trend["intercept"]], target_decimal_year)
        
        # Ensure no negative predictions
        forecast = max(0.0, forecast)
        
        results.append({
            "well_id": well_id,
            "slope": trend["slope"],
            "intercept": trend["intercept"],
            "r2": trend["r2"],
            "rmse": trend["rmse"],
            "forecast_2026": forecast
            })
    
    return pd.DataFrame(results)