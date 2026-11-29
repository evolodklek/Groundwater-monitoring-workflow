# Group 3
# Jakob, Sebastian, Vsevolod, Zihan

import glob
import os
import pandas as pd

def load_raw_well_data(data_dir="data"):
    """
    Load all Excel files from data_dir and return a list of DataFrames in wide format.
        
    Args:
        data_dir (str): Path to directory containing Excel files
        
    Returns:
        list: List of DataFrames, one per well, in wide format (columns: well_id, date, PCE, TCE, 1,2-DCE, VC)
    """
    excel_files = glob.glob(os.path.join(data_dir, "CHCs concentration_*.xlsx"))
    wells_data = []
    
    for file in excel_files:
        # Extract well_id from filename (e.g., "B1" from "CHCs concentration_B1.xlsx")
        filename = os.path.basename(file)
        well_id = filename.replace("CHCs concentration_", "").replace(".xlsx", "")
        
        # Read Excel file
        df = pd.read_excel(file)
        
        # Rename "Sampling time" to "date"
        df = df.rename(columns={"Sampling time": "date"})
               
        # Add well_id column
        df["well_id"] = well_id
        
        wells_data.append(df)
    
    return wells_data

def combine_well_data(wells_data):
    """
    Combine list of well DataFrames into one tidy DataFrame.
    
    Args:
        wells_data (list): List of DataFrames in wide format (from load_raw_well_data)
        
    Returns:
        DataFrame: Combined DataFrame with columns: well_id, date, PCE, TCE, 1,2-DCE, VC
    """
    combined = pd.concat(wells_data, ignore_index=True)
    # Reorder columns
    combined = combined[["well_id", "date", "PCE", "TCE", "1,2-DCE", "VC"]]
    return combined

def fill_missing_values(df):
    """
    Fill missing compound values with the median per (well_id, compound).
    
    Args:
        df (DataFrame): Tidy DataFrame with potential missing values in compound columns
        
    Returns:
        DataFrame: input DataFrame with missing compound values filled
    """
    # Define compound columns
    compound_cols = ["PCE", "TCE", "1,2-DCE", "VC"]
    
    # Fill each compound column with its median per well
    for col in compound_cols:
        # Calculate median per well and compound
        median_per_group = df.groupby(["well_id"])[col].transform("median")
        # Fill NaN values in compound column
        df[col] = df[col].fillna(median_per_group)
    
    return df

def calculate_total_chc(df):
    """
    Calculate total CHC concentration (PCE + TCE + 1,2-DCE + VC) for each (well_id, date).
    Adds 'total_chc_ug_L' column (same for all 4 compound rows of a given sample).
    
    Args:
        df (DataFrame): Tidy DataFrame
        
    Returns:
        DataFrame: Input DataFrame with additional total_chc_ug_L column
    """
    compound_cols = ["PCE", "TCE", "1,2-DCE", "VC"]
    df["total_chc_ug_L"] = df[compound_cols].sum(axis=1)
    return df

def load_tidy(path="result/tidy.csv"):
    """
    Load the tidy CSV file with parsed dates.
    
    Args:
        path (str): Path to the tidy CSV file
        
    Returns:
        DataFrame: Tidy DataFrame with parsed date column
    """
    df = pd.read_csv(path, parse_dates=["date"])
    return df