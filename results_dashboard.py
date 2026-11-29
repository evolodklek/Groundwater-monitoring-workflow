# Group 3
# Jakob, Sebastian, Vsevolod, Zihan

"""
CHC Contamination Analysis: Results Dashboard

Generates a standalone HTML dashboard to visualize all results from Tasks 1-5.
Open the output file (result/dashboard.html) in any browser.
"""

from load_tidy_data import load_tidy
import pandas as pd
from datetime import datetime

def generate_dashboard():
    """
    Generate the HTML dashboard by reading all result files.
    """
    # --- Load all result data ---
    
    # Task 1: Tidy data
    tidy_df = load_tidy("result/tidy.csv")
    task1_rows = len(tidy_df)
    task1_wells = tidy_df["well_id"].nunique()
    task1_dates = f"{tidy_df['date'].min().date()} to {tidy_df['date'].max().date()}"
    task1_compounds = list(tidy_df[["PCE", "TCE", "1,2-DCE", "VC"]].columns)
    task1_sample = tidy_df.head(15)
    
    # Task 2: Summary
    summary_df = pd.read_csv("result/summary.csv")
    task2_vc_wells = summary_df[summary_df["vc_exists"]]["well_id"]
    task2_severe_wells = summary_df[summary_df["severe_pollution"]]["well_id"]
    
    # Task 5: Verdicts
    verdict_df = pd.read_csv("result/verdicts.csv")
    task5_increasing = verdict_df[verdict_df["slope"] > 0]["well_id"]
    task5_high_forecast = verdict_df[verdict_df["forecast_2026"] > 8000]["well_id"]
    
    # --- Generate HTML ---
    
    # Convert sample DataFrame to HTML table
    task1_sample_html = task1_sample.to_html(index=False, classes="dataframe")
    
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>CHC Contamination Analysis Dashboard</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
            .container {{ max-width: 1400px; margin: 0 auto; }}
            h1 {{ color: #2c3e50; text-align: center; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
            h2 {{ color: #34495e; margin-top: 30px; }}
            .task {{ background: white; border-radius: 8px; padding: 20px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            .task h3 {{ color: #3498db; margin-top: 0; }}
            .summary {{ background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 10px 0; }}
            table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
            th, td {{padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
            th {{ background-color: #3498db; color: white; }}
            tr:hover {{ background-color: #f5f5f5; }}
            img {{ max-width: 100%; height: auto; display: block; margin: 10px auto; border-radius: 5px; }}
            iframe {{ width: 100%; height: 600px; border: 1px solid #ddd; border-radius: 5px; }}
            .highlight {{ color: #e74c3c; font-weight: bold; }}
            .good {{ color: #27ae60; font-weight: bold; }}
            .metadata {{ font-size: 0.9em; color: #7f8c8d; margin-top: 5px; }}
            .sample-table {{ font-size: 0.85em; overflow-x: auto; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>CHC Contamination Analysis Dashboard</h1>
            <p class="metadata">Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            
            <!-- Task 1: Data Loading -->
            <div class="task">
                <h3>Task 1: Data Loading and Cleaning</h3>
                <div class="summary">
                    <p><strong>Tidy Data:</strong> {task1_rows} rows, {task1_wells} wells</p>
                    <p><strong>Date Range:</strong> {task1_dates}</p>
                    <p><strong>Compounds:</strong> {', '.join(task1_compounds)}</p>
                </div>
                <h4>Sample of Tidy Data (First 15 Rows)</h4>
                <div class="sample-table">
                    {task1_sample_html}
                </div>
            </div>
            
            <!-- Task 2: Well Modeling -->
            <div class="task">
                <h3>Task 2: Well Modeling</h3>
                <div class="summary">
                    <p><strong>Total Wells:</strong> {task1_wells}</p>
                    <p><strong>Wells with VC:</strong> {len(task2_vc_wells)} ({', '.join(task2_vc_wells)})</p>
                    <p><strong>Severely Polluted (> 8000 µg/L):</strong> {len(task2_severe_wells)} ({', '.join(task2_severe_wells)})</p>
                </div>
                <h4>Well Summary Table</h4>
                <table>
                    <tr><th>Well ID</th><th>Total CHC [µg/L]</th><th>VC Detected</th><th>Severe Pollution</th></tr>
                    {''.join([f"<tr><td>{row['well_id']}</td><td>{row['total_chc_ug_L']:.0f}</td>"
                              f"<td>{'\u2705' if row['vc_exists'] else '\u274c'}</td>"
                              f"<td>{'\u2705' if row['severe_pollution'] else '\u274c'}</td></tr>"
                              for _, row in summary_df.iterrows()])}
                </table>
            </div>
            
            <!-- Task 3: Site Mapping -->
            <div class="task">
                <h3>Task 3: Interactive Site Mapping</h3>
                <div class="summary">
                    <p><strong>Coordinate System:</strong> ETRS89 / UTM Zone 32N (EPSG:25832)</p>
                    <p><strong>DEM:</strong> dgm1_32_512_5410_1_bw_2023.xyz (cropped to well area + 20 m buffer)</p>
                </div>
                <h4>Interactive Site Map</h4>
                <iframe src = "site_map.html" frameborder = "0"></iframe>
                <p class="metadata">Select a sampling date to display the total CHC concentration distribution across the wells. Wells colored by total CHC concentration (log scale). Red circles = VC detected. Red stars = >8000 µg/L.</p>
            </div>
            
            <!-- Task 4: Interactive Visualization -->
            <div class="task">
                <h3>Task 4: Interactive Visualization</h3>
                <div class="summary">
                    <p><strong>Features:</strong> Dropdowns for date and compound. Hover for details.</p>
                </div>
                <h4>Interactive Plotly Figure</h4>
                <iframe src="interactive.html" frameborder="0"></iframe>
                <p class="metadata">Select a date and compound to explore concentrations across wells.</p>
            </div>
            
            <!-- Task 5: Trend Analysis -->
            <div class="task">
                <h3>Task 5: Trend Analysis and Forecast (16.09.2026)</h3>
                <div class="summary">
                    <p><strong>Wells with Increasing Trends:</strong> {len(task5_increasing)} ({', '.join(task5_increasing)})</p>
                    <p><strong>Wells Forecasted > 8000 µg/L:</strong> {len(task5_high_forecast)} ({', '.join(task5_high_forecast)})</p>
                </div>
                
                <h4>Verdict Table</h4>
                <table>
                    <tr>
                        <th>Well ID</th>
                        <th>Slope [µg/L/year]</th>
                        <th>R²</th>
                        <th>RMSE</th>
                        <th>Forecast (16.09.2026)</th>
                    </tr>
                    {''.join([f"<tr><td>{row['well_id']}</td>"
                              f"<td class='{'highlight' if row['slope'] > 0 else 'good'}'>"
                              f"{row['slope']:+.2f}</td>"
                              f"<td>{row['r2']:.3f}</td>"
                              f"<td>{row['rmse']:.2f}</td>"
                              f"<td class='{'highlight' if row['forecast_2026'] > 8000 else 'good'}'>"
                              f"{row['forecast_2026']:.0f}</td></tr>"
                              for _, row in verdict_df.iterrows()])}
                </table>
                
                <h4>Historical Concentrations and Forecast</h4>
                <img src="prediction_plot.png" alt="Historical and Forecasted CHC Concentrations">
                <p class="metadata">
                    Each subplot represents one monitoring well.
                    Historical Total CHC concentrations are shown as
                    a solid line with observation points.
                    The forecast for 16.09.2026 is highlighted with
                    a separate marker and connected to the last
                    observation using a dashed line.
                </p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Save HTML
    with open("result/dashboard.html", "w", encoding="utf-8") as f:
        f.write(html)
        
    print("Dashboard saved to: result/dashboard.html")
    print("\nOpen 'result/dashboard.html' in a browser to view the dashboard.")

if __name__ == "__main__":
    try:
        generate_dashboard()
    except FileNotFoundError as e:
        print(f"\nMissing result file: {e}")
        print("Run 'run_all_tasks.py' first to generate all result files.")
    except Exception as e:
        print(f"\nError: {e}")