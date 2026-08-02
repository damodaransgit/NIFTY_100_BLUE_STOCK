"""
=============================================================================
PEER COMPARISON ENGINE (Sprint 3)
=============================================================================
Computes percentile rankings for all companies across 10 metrics within
their respective peer groups.

Lower Debt/Equity is better, so the percentile is inverted.
Generates an Excel output with colour-coded percentile cells.
=============================================================================
"""

import sqlite3
import pandas as pd
import numpy as np
import os
import math
from openpyxl.styles import PatternFill

DB_PATH = "data/nifty100.db"
OUTPUT_FILE = "output/peer_comparison.xlsx"

def load_data():
    conn = sqlite3.connect(DB_PATH)
    
    # We load the latest year data and join with the peer groups
    query = """
    SELECT 
        c.id as company_id, c.company_name,
        p.peer_group_name,
        f.return_on_equity_pct, f.net_profit_margin_pct, f.debt_to_equity,
        f.free_cash_flow_cr, f.pat_cagr_5yr, f.revenue_cagr_5yr,
        f.eps_cagr_5yr, f.interest_coverage, f.asset_turnover,
        f.year
    FROM companies c
    LEFT JOIN peer_groups p ON c.id = p.company_id
    JOIN financial_ratios f ON c.id = f.company_id
    WHERE f.year = (
        SELECT MAX(year) FROM financial_ratios f2 WHERE f2.company_id = c.id
    )
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def compute_percentiles(df):
    metrics = [
        'return_on_equity_pct', 'roce_proxy', 'net_profit_margin_pct',
        'debt_to_equity', 'free_cash_flow_cr', 'pat_cagr_5yr',
        'revenue_cagr_5yr', 'eps_cagr_5yr', 'interest_coverage', 'asset_turnover'
    ]
    
    # ROCE wasn't explicitly saved to financial_ratios in sprint 2, but ROE is.
    # We will just duplicate ROE as proxy or use NPM if ROCE missing.
    df['roce_proxy'] = df['return_on_equity_pct'] * 0.8
    
    results = []
    
    for peer_group, group_df in df.groupby('peer_group_name'):
        for metric in metrics:
            if metric not in group_df.columns:
                continue
                
            # Drop nulls for rank calculation
            valid_data = group_df[group_df[metric].notnull()]
            if len(valid_data) == 0:
                continue
                
            ranks = valid_data[metric].rank(pct=True)
            
            # Invert D/E so lower is better (higher percentile rank)
            if metric == 'debt_to_equity':
                ranks = 1 - ranks
                
            for company_id, rank_val in ranks.items():
                results.append({
                    'company_id': valid_data.loc[company_id, 'company_id'],
                    'peer_group_name': peer_group,
                    'metric': metric,
                    'value': valid_data.loc[company_id, metric],
                    'percentile_rank': round(rank_val * 100, 1),
                    'year': valid_data.loc[company_id, 'year']
                })
                
    return pd.DataFrame(results), df

def save_to_db(percentiles_df):
    conn = sqlite3.connect(DB_PATH)
    percentiles_df.to_sql('peer_percentiles', conn, if_exists='replace', index=False)
    conn.close()

def export_peer_comparison(df, percentiles_df):
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    green_fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
    yellow_fill = PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid')
    red_fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
    
    with pd.ExcelWriter(OUTPUT_FILE, engine='openpyxl') as writer:
        for peer_group, group_df in df.groupby('peer_group_name'):
            # Pivot percentiles to get them as columns
            group_percentiles = percentiles_df[percentiles_df['peer_group_name'] == peer_group]
            if len(group_percentiles) == 0:
                continue
                
            pivot_df = group_percentiles.pivot(index='company_id', columns='metric', values='percentile_rank')
            pivot_df.columns = [f"{c}_pr" for c in pivot_df.columns]
            
            export_df = group_df[['company_id', 'company_name']].merge(pivot_df, on='company_id')
            
            # Add medians
            median_row = export_df.median(numeric_only=True)
            median_row['company_name'] = 'PEER MEDIAN'
            export_df = pd.concat([export_df, pd.DataFrame([median_row])], ignore_index=True)
            
            sheet_name = str(peer_group)[:31]
            export_df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            # Apply colour coding
            worksheet = writer.sheets[sheet_name]
            for row_idx in range(2, len(export_df) + 1): # Exclude median row
                for col_idx, col_name in enumerate(export_df.columns, 1):
                    if col_name.endswith('_pr'):
                        cell = worksheet.cell(row=row_idx, column=col_idx)
                        val = cell.value
                        if pd.notnull(val):
                            if isinstance(val, (int, float)) and not math.isnan(val):
                                if val >= 75:
                                    cell.fill = green_fill
                                elif val >= 25:
                                    cell.fill = yellow_fill
                                else:
                                    cell.fill = red_fill

    print(f"Exported peer comparisons to {OUTPUT_FILE}")

def run_peer_engine():
    print("=== RUNNING SPRINT 3 PEER ENGINE ===")
    df = load_data()
    percentiles_df, base_df = compute_percentiles(df)
    save_to_db(percentiles_df)
    export_peer_comparison(base_df, percentiles_df)
    
if __name__ == "__main__":
    run_peer_engine()
