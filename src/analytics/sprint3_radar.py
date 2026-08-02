"""
=============================================================================
RADAR CHART GENERATOR (Sprint 3)
=============================================================================
Creates a PNG Radar (Polar) Chart for each company comparing it to its
peer group median across 8 key metrics.
=============================================================================
"""

import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import math

DB_PATH = "data/nifty100.db"
OUTPUT_DIR = "reports/radar_charts"

def generate_radar_charts():
    print("=== RUNNING SPRINT 3 RADAR CHART GENERATOR ===")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    percentiles_df = pd.read_sql("SELECT * FROM peer_percentiles", conn)
    companies = pd.read_sql("SELECT id, company_name FROM companies", conn)
    conn.close()
    
    if len(percentiles_df) == 0:
        print("No percentiles found, run peer engine first.")
        return
        
    # We will plot 8 axes using the percentile ranks (0 to 100 scale)
    axes = [
        'return_on_equity_pct', 'roce_proxy', 'net_profit_margin_pct', 
        'debt_to_equity', 'free_cash_flow_cr', 'pat_cagr_5yr', 
        'revenue_cagr_5yr', 'interest_coverage'
    ]
    
    # Calculate angles for the radar chart
    N = len(axes)
    angles = [n / float(N) * 2 * math.pi for n in range(N)]
    angles += angles[:1]
    
    # Process company by company
    count = 0
    for company_id, group in percentiles_df.groupby('company_id'):
        company_name = companies[companies['id'] == company_id]['company_name'].iloc[0]
        peer_group = group['peer_group_name'].iloc[0]
        
        # Get values for this company
        values = []
        for axis in axes:
            val_df = group[group['metric'] == axis]
            if len(val_df) > 0:
                values.append(val_df['percentile_rank'].iloc[0])
            else:
                values.append(0) # Default to 0 if missing
        
        values += values[:1]
        
        # Peer median is simply 50th percentile for all metrics by definition
        peer_values = [50] * N
        peer_values += peer_values[:1]
        
        fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))
        
        # Draw axes
        plt.xticks(angles[:-1], [a.replace('_', '\\n').upper()[:15] for a in axes], color='grey', size=8)
        
        # Draw ylabels
        ax.set_rlabel_position(0)
        plt.yticks([25, 50, 75], ["25th", "Median", "75th"], color="grey", size=7)
        plt.ylim(0, 100)
        
        # Plot Company
        ax.plot(angles, values, linewidth=2, linestyle='solid', label=company_name, color='#1f77b4')
        ax.fill(angles, values, '#1f77b4', alpha=0.25)
        
        # Plot Peer Median
        ax.plot(angles, peer_values, linewidth=1.5, linestyle='dashed', label=f'Peer Median ({peer_group})', color='#ff7f0e')
        
        plt.legend(loc='upper right', bbox_to_anchor=(0.1, 0.1))
        plt.title(f"{company_name} - Peer Comparison\nPercentile Rank (Higher is Better)", size=12, pad=20)
        
        # Clean filename
        clean_name = "".join([c for c in company_name if c.isalpha() or c.isdigit()]).rstrip()
        filepath = f"{OUTPUT_DIR}/{clean_name}_radar.png"
        
        plt.savefig(filepath, bbox_inches='tight')
        plt.close()
        count += 1
        
    print(f"Generated {count} radar charts in {OUTPUT_DIR}")

if __name__ == "__main__":
    generate_radar_charts()
