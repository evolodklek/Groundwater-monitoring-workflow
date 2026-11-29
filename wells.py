# Group 3
# Jakob, Sebastian, Vsevolod, Zihan

import pandas as pd

class Well:
    """
    Represents a single well with its CHC concentration data.
    
    Attributes:
        well_id (str): Unique identifier for the well (e.g., "B1").
        data (DataFrame): Tidy DataFrame of the well's measurements.
    """
    
    def __init__(self, well_id, data):
        """
        Initialize a Well object.
        
        Args:
            well_id (str): Well identifier.
            data (DataFrame): Tidy data for this well (columns: date, PCE, TCE, 1,2-DCE, VC, total_chc_ug_L).
        """
        self.well_id = well_id
        self.data = data
        
    def total_conc(self):
        """
        Calculate the mean total CHC concentration across all dates.
        
        Returns:
            float: Mean total CHC in µg/L.
        """
        return self.data["total_chc_ug_L"].mean()
    
    def vc_exists(self):
        """
        Check if VC (vinyl chloride) has been detected in any sample.
        
        Returns:
            bool: True if VC concentration > 0 in any sample.
        """
        return (self.data["VC"] > 0).any()
    
    def severe_pollution(self):
        """
        Check if the well has severe pollution (mean total CHC > 8000 µg/L).
        
        Returns:
            bool: True if mean total CHC > 8000 µg/L.
        """
        return self.total_conc() > 8000
    
    def __repr__(self):
        """String representation of the Well object"""
        return f"Well ({self.well_id!r}, total = {self.total_conc():.0f} µg/L)"

class Network:
    """
    Represents a network of wells.
    
    Attributes:
        wells (list): List of Well objects.
    """
    
    def __init__(self, wells):
        """
        Initialize a Network object.
        
        Args:
            wells (list): List of Well objects.
        """
        self.wells = wells
    
    def wells_with_vc(self):
        """
        Get wells where VC has been detected.
        
        Returns:
            list: Well objects with VC > 0.
        """
        return [well for well in self.wells if well.vc_exists()]
    
    def severely_polluted_wells(self):
        """
        Get wells with severe pollution (total CHC > 8000 µg/L).
        
        Returns:
            list: Well objects with severe pollution.
        """
        return [well for well in self.wells if well.severe_pollution()]
    
    def to_summary_dataframe(self):
        """
        Convert the network to a summary DataFrame.
        
        Returns:
            DataFrame: Columns: well_id, total_chc_ug_L, vc_exists, severe_pollution
        """
        data = []
        for well in self.wells:
            data.append({
                "well_id": well.well_id,
                "total_chc_ug_L": well.total_conc(),
                "vc_exists": well.vc_exists(),
                "severe_pollution": well.severe_pollution()
                })
        return pd.DataFrame(data)
    
    def __len__(self):
        """Return the number of wells in the network."""
        return len(self.wells)
    
    def __repr__(self):
        """String representation of the Network object."""
        return f"Network ({len(self)} wells)"
    
def build_network(tidy_df):
    """
    Build a Network from a tidy DataFrame.
    
    Args: 
        tidy_df (DataFrame): Tidy data from Task 1 (columns: well_id, date, PCE, TCE, 1,2-DCE, VC, etc.).
        
    Returns:
        Network: Network object containing all wells.
    """
    wells = []
    for well_id, group in tidy_df.groupby("well_id"):
        wells.append(Well(well_id, group))
    return Network(wells)