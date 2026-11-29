# Group 3
# Jakob, Sebastian, Vsevolod, Zihan

import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import pandas as pd

def site_map(coord_df, tidy_df, dem_path, date_str="2025-06-24", output_path="result/site_map.png"):
    """
    Create a site map with:
        - Hillshaded DEM background (terrain)
        - Well locations colored by total CHC concentration (log scale)
        - Highlighted wells: VC detected (red circle) and severe pollution (>8000 µg/L, black circle)
        
    Args:
        coord_df (DataFrame): Well coordinates (from gis.load_coordinates)
        tidy_df (DataFrame): Tidy data from Task 1
        dem_path (str): Path to DEM XYZ file
        date_str (str): Date to map (YYYY-MM-DD)
        output_path (str): Path to save the figure
        
    Returns:
        Figure: The matplotlib figure object
    """
    from gis import merge_with_contamination, create_hillshade, create_well_gdf
    
    # Step 1: Prepare data
    merged_df = merge_with_contamination(coord_df, tidy_df, date_str)
    
    hillshade, extent = create_hillshade(dem_path, coord_df)
    
    well_gdf_utm = create_well_gdf(merged_df)
    
    # Step 2: Create figure
    fig, ax = plt.subplots(figsize=(10,8))
    
    # Plot hillshade (DEM is in Cartesian order, so origin="lower")
    ax.imshow(
        hillshade,
        extent=extent,
        origin="lower",
        alpha=0.7
        )
    
    # Step 3: Plot wells (in UTM coordinates)
    # Color by total CHC (log scale)
    scatter = ax.scatter(
        well_gdf_utm.geometry.x,
        well_gdf_utm.geometry.y,
        c=well_gdf_utm["total_chc_ug_L"],
        norm=LogNorm(),
        cmap="viridis",
        edgecolor="black",
        linewidth=0.5,
        label="Total CHC [µg/L]"
        )
        
    # Step 4: Add labels and legend
    ax.set_xlabel("Easting [m] - ETRS89 / UTM zone 32N (EPSG:25832)")
    ax.set_ylabel("Northing [m] - ETRS89 / UTM zone 32N (EPSG:25832)")
    ax.set_title(f"CHC Contamination on {date_str} (Log Scale)", fontsize=14, pad=20)
    
    # Add colorbar
    plt.colorbar(scatter, ax=ax, label="Total CHC [µg/L]")
    
    # Add legend
    ax.legend()
    
    # Step 5: Save and return
    plt.savefig(output_path)
    print(f"Map saved to: {output_path}")
    
    return fig

def interactive_site_map(coord_df, tidy_df, output_path="result/interactive_site_map.html"):
    """
    Create an interactive Plotly map of CHC contamination across all sampling dates.
    Features:
        - Dropdown to select date
        - Wells colored by total CHC concentration (logarithmic scale)
        - Hover tooltips show individual compound concentrations
        - VC detected wells marked with red circles
        - Severely polluted wells (> 8000 µg/L) marked with red stars
        
    Args:
        coord_df (DataFrame): Well coordinates (columns: well_id, x, y)
        tidy_df (DataFrame): Tidy data (columns: well_id, date, PCE, TCE, 1,2-DCE, VC, total_chc_ug_L)
        output_path (str): Path to save the HTML file
        
    Returns:
        Figure: The Plotly figure object
    """
    # 1. Merge concentration data with well coordinates
    map_df = tidy_df.merge(coord_df, on="well_id")

    dates = sorted(map_df["date"].dt.date.unique())

    # 2. Define one logarithmic concentration scale for all sampling dates
    min_concentration = map_df["total_chc_ug_L"].min()
    max_concentration = map_df["total_chc_ug_L"].max()

    log_min = np.log10(min_concentration)
    log_max = np.log10(max_concentration)

    log_ticks = np.arange(
        np.floor(log_min),
        np.ceil(log_max) + 1
    )

    tick_text = [f"{10**tick:g}" for tick in log_ticks]

    # 3. Create figure
    fig = go.Figure()

    # 4. Add traces for each sampling date
    for i, date in enumerate(dates):
        date_df = map_df[map_df["date"].dt.date == date].copy()
        date_df["log_total_chc"] = np.log10(date_df["total_chc_ug_L"])

        # Main concentration layer
        fig.add_trace(
            go.Scatter(
                x=date_df["x"],
                y=date_df["y"],
                mode="markers+text",
                text=date_df["well_id"],
                textposition="top center",
                marker=dict(
                    size=14,
                    color=date_df["log_total_chc"],
                    colorscale="Viridis",
                    cmin=log_min,
                    cmax=log_max,
                    showscale=True,
                    colorbar=dict(
                        title="Total CHC<br>[µg/L]",
                        tickvals=log_ticks,
                        ticktext=tick_text
                    ),
                    line=dict(
                        color="black",
                        width=1
                    )
                ),
                customdata=date_df[
                    [
                        "well_id",
                        "PCE",
                        "TCE",
                        "1,2-DCE",
                        "VC",
                        "total_chc_ug_L"
                    ]
                ],
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "PCE: %{customdata[1]:.2f} µg/L<br>"
                    "TCE: %{customdata[2]:.2f} µg/L<br>"
                    "1,2-DCE: %{customdata[3]:.2f} µg/L<br>"
                    "VC: %{customdata[4]:.2f} µg/L<br>"
                    "<b>Total CHC: %{customdata[5]:.2f} µg/L</b>"
                    "<extra></extra>"
                ),
                name="Total CHC",
                visible=(i == 0)
            )
        )

        # VC detected → red circle
        vc_wells = date_df[
            date_df["VC"] > 0
        ]

        fig.add_trace(
            go.Scatter(
                x=vc_wells["x"],
                y=vc_wells["y"],
                mode="markers",
                marker=dict(
                    size=20,
                    symbol="circle-open",
                    color="red",
                    line=dict(
                        color="red",
                        width=2
                    )
                ),
                name="VC detected",
                hoverinfo="skip",
                visible=(i == 0)
            )
        )

        # Total CHC > 8000 µg/L → red star
        severe_wells = date_df[
            date_df["total_chc_ug_L"] > 8000
        ]

        fig.add_trace(
            go.Scatter(
                x=severe_wells["x"],
                y=severe_wells["y"],
                mode="markers",
                marker=dict(
                    size=18,
                    symbol="star",
                    color="red",
                    line=dict(
                        color="black",
                        width=1
                    )
                ),

                name="Total CHC > 8000 µg/L",
                hoverinfo="skip",
                visible=(i == 0)
            )
        )

    # 5. Date dropdown
    date_buttons = []
    traces_per_date = 3
    for i, date in enumerate(dates):
        visibility = [False] * (len(dates) * traces_per_date)
        start = i * traces_per_date
        visibility[start] = True
        visibility[start + 1] = True
        visibility[start + 2] = True
        date_buttons.append(
            dict(
                label=str(date),
                method="update",
                args=[
                    {"visible": visibility},
                    {
                        "title": {
                            "text": f"CHC Contamination - Date: {date}"
                        }
                    }
                ]
            )
        )

    # 6. Layout
    fig.update_layout(
        annotations=[
            dict(
                text="Select Date:",
                x=0.40, xref="paper",
                y=1.18, yref="paper",
                showarrow=False
            ),
            dict(
                text="CRS: ETRS89 / UTM zone 32N (EPSG:25832)",
                x=0.92, xref="paper",
                y=1.16, yref="paper",
                showarrow=False,
                font=dict(size=16)
            )
        ],
        updatemenus=[
            dict(
                buttons=date_buttons,
                pad={"r": 10, "t": 10},
                x=0.40, xanchor="left",
                y=1.15
            )
        ],
        title={
            "text": f"CHC Contamination - Date: {dates[0]}"
        },
        xaxis_title="Easting [m]",
        yaxis_title="Northing [m]",
        legend=dict(
            x=0.02, xanchor="left",
            y=0.98, yanchor="top"
        )
    )

    # Keep equal map proportions
    fig.update_yaxes(
        scaleanchor="x",
        scaleratio=1
    )

    # 7. Save
    pio.write_html(
        fig,
        output_path
    )

    print(f"Interactive site map saved to: {output_path}")

    return fig
        
def interactive_compound_plot(tidy_df, output_path="result/interactive.html"):
    """
    Create an interactive Plotly figure with dropdowns for:
        - Date (all available sampling dates)
        - Compound (PCE, TCE, 1,2-DCE, VC, Total CHC)
    
    Displays a bar plot of concentration [µg/L] across wells:
        - Hover: shows well_id and concentration
        
    Args: 
        tidy_df (DataFrame): Tidy data from Task 1
        output_path (str): Path to save the HTML file
    
    Returns:
        Figure: The Plotly figure object
    """
    # Prepare data: melt to long format for plotting
    compound_cols = ["PCE", "TCE", "1,2-DCE", "VC"]
    plot_df = tidy_df.melt(
        id_vars=["well_id", "date"],
        value_vars=compound_cols + ["total_chc_ug_L"],
        var_name="compound",
        value_name="conc_ug_L"
        )
    
    # Rename total_chc_ug_L to a more descriptive name
    plot_df.loc[plot_df["compound"] == "total_chc_ug_L", "compound"] = "Total CHC"
    
    # Get unique dates and compounds
    dates = sorted(plot_df["date"].dt.date.unique())
    compounds = list(plot_df["compound"].unique())
    
    # Create figure
    fig = go.Figure()
    
    # Default date: last available sampling date
    default_date = dates[-1]

    # Add a trace for each compound
    for i, compound in enumerate(compounds):
        
        # Only show data from the first date initially
        compound_data = plot_df[
            (plot_df["compound"] == compound) &
            (plot_df["date"].dt.date == default_date)
        ]
    
        fig.add_trace(
            go.Bar(
                x=compound_data["well_id"],
                y=compound_data["conc_ug_L"],
                name=compound,
                visible=(i == 0),
                hovertemplate=(
                    "<b>%{x}</b><br>Concentration: %{y} µg/L<extra></extra>"
                )
            )
        )

    # Date dropdown
    date_buttons = []
    for date in dates:
        date_data = plot_df[plot_df["date"].dt.date == date]
        date_buttons.append(
            dict(
                label=str(date),
                method="update",
                args=[
                    {
                        "x": [date_data[date_data["compound"] == compound]["well_id"].to_list()
                              for compound in compounds],
                        "y": [date_data[date_data["compound"] == compound]["conc_ug_L"].to_list()
                              for compound in compounds]
                        },
                    {
                        "title": {
                            "text": f"CHC Concentration by Well - Date: {date}"
                            }
                        }
                    ]
                )
            )
    
    # Compound dropdown
    compound_buttons = []
    for i, compound in enumerate(compounds):
        visibility = [False] * len(compounds)
        visibility[i] = True
        compound_buttons.append(
            dict(
                label=compound,
                method="update",
                args=[{"visible": visibility}]
                )
            )
    
    # Add dropdowns to layout
    fig.update_layout(
        annotations=[
            dict(
                text="Select Date:",
                x=0.4, xref="paper",
                y=1.18, yref= "paper",
                showarrow=False
                ),
            dict(
                text="Select Compound:",
                x=0.75, xref="paper",
                y=1.18, yref="paper",
                showarrow=False
                )
            ],
        updatemenus=[
            # Date dropdown
            dict(
                buttons=date_buttons,
                active=len(dates) - 1,  # Default to latest date
                pad={"r": 10, "t": 10},
                x=0.4, xanchor="left",
                y=1.15
                ),
            # Compound dropdown
            dict(
                buttons=compound_buttons,
                pad={"r": 10, "t": 10},
                x=0.7, xanchor="left",
                y=1.15
                )
            ],
        title=f"CHC Concentration by Well - Date: {default_date}",
        xaxis_title="Well ID",
        yaxis_title="Concentration [µg/L]"
    )
    
    # Save to HTML
    pio.write_html(fig, output_path)
    print(f"Interactive plot saved to: {output_path}")
    return fig

def prediction_plot(tidy_df, verdict_df, prediction_date="2026-09-16", output_path="result/prediction_plot.png"):
    """
    Create time-series plots of Total CHC concentration for each well.
    Features:
        - Historical observations shown as a solid line with markers
        - Forecasted concentration for 16.09.2026 shown as a 
        - Prediction trend shown as a dashed line connecting the last observation to the forecast
        - Individual subplot for each well
        
    Args:
        tidy_df (DataFrame): Tidy data (columns: well_id, date, total_chc_ug_L)
        verdict_df (DataFrame): Verdict table from stats.forecast_2026() (columns: well_id, forecast_2026)
        prediction_date (str): Date for prediciton (YYYY-MM-DD)
        output-Path (str): Path to save the PNG file
    
    Returns:
        Figure: The matplotlib figure object
    """
    # Convert prediction date to datetime
    prediction_date = pd.to_datetime(prediction_date)

    # Get all wells
    wells = tidy_df["well_id"].unique()
    
    # Number of columns
    ncols = 2
    
    # Calculate number of rows
    nrows = (len(wells) + ncols - 1) // ncols
    
    # Create figure
    fig, axes = plt.subplots(
        nrows,
        ncols,
        figsize=(14, 3 * nrows),
        sharex=True
    )
    
    # Flatten axes to make looping easier
    axes = axes.flatten()

    # Loop through each well
    for ax, well in zip(axes, wells):
        # Historical data for this well
        well_data = (
            tidy_df[tidy_df["well_id"] == well]
            .drop_duplicates(subset=["well_id", "date"])
            .sort_values("date")
        )

        # Plot historical concentration
        if not well_data.empty:

            ax.plot(
                well_data["date"],
                well_data["total_chc_ug_L"],
                marker="o",
                label="Observed concentration"
            )

        # Get forecast for this well
        forecast_row = verdict_df[verdict_df["well_id"] == well]

        # Plot forecast
        if not forecast_row.empty and not well_data.empty:
            # Get forecast value
            forecast_value = forecast_row["forecast_2026"].iloc[0]

            # Get last observed point
            last_date = well_data["date"].iloc[-1]
            last_value = well_data["total_chc_ug_L"].iloc[-1]

            # Connect last observation to prediction
            ax.plot(
                [last_date, prediction_date],
                [last_value, forecast_value],
                linestyle="--",
                label="Prediction trend"
            )

            # Plot predicted point
            # This will also show when forecast_value == 0
            ax.scatter(
                prediction_date,
                forecast_value,
                s=80,
                marker="X",
                label=f"Forecast 2026 ({forecast_value:.0f} µg/L)",
                zorder=3
            )

        # Linear scale
        ax.set_yscale("linear")

        # Labels
        ax.set_title(f"Well {well}")
        ax.set_ylabel("Total CHC [µg/L]")
        
        # Force every subplot to show x-axis labels
        ax.tick_params(
            axis="x",
            labelbottom=True
        )

        ax.grid(
            True,
            linestyle="--",
            alpha=0.4
        )

        ax.legend()

    # Shared x-axis label
    axes[-1].set_xlabel("Date")
    
    # Remove unused subplot(s)
    for ax in axes[len(wells):]:
        fig.delaxes(ax)

    # Improve layout
    plt.tight_layout()

    # Save figure
    plt.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight"
    )

    print(f"Prediction plot saved to: {output_path}")
    return fig