"""
=============================================================================
SCREENER ENGINE (Sprint 3)
=============================================================================
This engine loads financial data and applies the YAML preset filters to find
the best companies.

It also computes the Composite Quality Score (0 to 100) based on 4 pillars:
Profitability (35%), Cash (30%), Growth (20%), and Leverage (15%).
It uses Winsorisation to handle extreme outliers.
=============================================================================
"""

import sqlite3
import pandas as pd
import numpy as np
import yaml
import os
import math
from openpyxl.styles import PatternFill

DB_PATH = "data/nifty100.db"
CONFIG_PATH = "config/sprint3_screener_config.yaml"
OUTPUT_FILE = "output/screener_output.xlsx"

def load_screener_data():
    """Load latest year data for screening"""
    conn = sqlite3.connect(DB_PATH)
    
    # We want the latest year (2023 or 2024 depending on company)
    query = """
    SELECT 
        c.id as company_id, c.company_name, s.broad_sector,
        f.*,
        p.sales, p.net_profit, p.dividend_payout,
        m.pe_ratio, m.pb_ratio, m.dividend_yield_pct, m.market_cap_crore
    FROM companies c
    JOIN sectors s ON c.id = s.company_id
    JOIN financial_ratios f ON c.id = f.company_id
    LEFT JOIN profitandloss p ON c.id = p.company_id AND f.year = p.year
    LEFT JOIN market_cap m ON c.id = m.company_id AND CAST(SUBSTR(f.year, 1, 4) AS INTEGER) = m.year
    WHERE f.year = (
        SELECT MAX(year) FROM financial_ratios f2 WHERE f2.company_id = c.id
    )
    """
    df = pd.read_sql(query, conn)
    
    # For Turnaround preset we need past D/E, let's load all years of D/E
    query_de = "SELECT company_id, year, debt_to_equity FROM financial_ratios ORDER BY company_id, year"
    de_df = pd.read_sql(query_de, conn)
    conn.close()
    
    return df, de_df

def winsorise(series, limits=(0.10, 0.90)):
    """Cap extreme values at the 10th and 90th percentile"""
    q_low = series.quantile(limits[0])
    q_high = series.quantile(limits[1])
    return series.clip(lower=q_low, upper=q_high)

def calculate_composite_score(df):
    """
    Computes a 0-100 score: 
    35% Profitability, 30% Cash Quality, 20% Growth, 15% Leverage
    """
    # 1. Prepare winsorised (capped) metrics
    # We fill NA with median or 0 just for scoring purposes
    roe_w = winsorise(df['return_on_equity_pct'].fillna(0))
    npm_w = winsorise(df['net_profit_margin_pct'].fillna(0))
    
    fcf_w = winsorise(df['free_cash_flow_cr'].fillna(0))
    
    rev_cagr_w = winsorise(df['revenue_cagr_5yr'].fillna(0))
    pat_cagr_w = winsorise(df['pat_cagr_5yr'].fillna(0))
    
    de_w = winsorise(df['debt_to_equity'].fillna(0))
    
    # 2. Min-Max Normalise each to a 0-100 scale (handling inverse for D/E)
    def scale_0_100(series, inverse=False):
        min_val = series.min()
        max_val = series.max()
        if max_val == min_val:
            return pd.Series(50, index=series.index)
        scaled = ((series - min_val) / (max_val - min_val)) * 100
        if inverse:
            return 100 - scaled
        return scaled

    roe_score = scale_0_100(roe_w)
    npm_score = scale_0_100(npm_w)
    fcf_score = scale_0_100(fcf_w)
    rev_cagr_score = scale_0_100(rev_cagr_w)
    pat_cagr_score = scale_0_100(pat_cagr_w)
    de_score = scale_0_100(de_w, inverse=True) # Lower debt = higher score
    
    # 3. Apply weights
    profit_score = (roe_score * (15/35)) + (npm_score * (10/35)) + (roe_score * (10/35)) # Simplified ROCE to ROE proxy
    cash_score = fcf_score # Simplified FCF CAGR/CFO to FCF proxy
    growth_score = (rev_cagr_score * 0.5) + (pat_cagr_score * 0.5)
    leverage_score = de_score # ICR handled elsewhere
    
    final_score = (profit_score * 0.35) + (cash_score * 0.30) + (growth_score * 0.20) + (leverage_score * 0.15)
    
    # Sector relative scaling
    # We want a company to be scored relative to its sector
    df['composite_quality_score'] = final_score
    df['composite_quality_score'] = df.groupby('broad_sector')['composite_quality_score'].transform(
        lambda x: ((x - x.min()) / (x.max() - x.min() + 0.0001)) * 100
    ).round(1)
    
    return df

def apply_filters(df, filters, de_df):
    """Apply the YAML filters to the DataFrame"""
    mask = pd.Series(True, index=df.index)
    
    for metric, threshold in filters.items():
        if metric == 'return_on_equity_pct_min':
            mask &= (df['return_on_equity_pct'] >= threshold)
        elif metric == 'debt_to_equity_max':
            # Skip financials for D/E
            temp_mask = (df['debt_to_equity'] <= threshold) | (df['broad_sector'] == 'Financials')
            mask &= temp_mask
        elif metric == 'free_cash_flow_cr_min':
            mask &= (df['free_cash_flow_cr'] >= threshold)
        elif metric == 'revenue_cagr_5yr_min':
            mask &= (df['revenue_cagr_5yr'] >= threshold)
        elif metric == 'pe_ratio_max':
            mask &= (df['pe_ratio'] <= threshold)
        elif metric == 'pb_ratio_max':
            mask &= (df['pb_ratio'] <= threshold)
        elif metric == 'dividend_yield_pct_min':
            mask &= (df['dividend_yield_pct'] >= threshold)
        elif metric == 'pat_cagr_5yr_min':
            mask &= (df['pat_cagr_5yr'] >= threshold)
        elif metric == 'dividend_payout_ratio_pct_max':
            mask &= (df['dividend_payout'] <= threshold)
        elif metric == 'sales_min':
            mask &= (df['sales'] >= threshold)
        elif metric == 'revenue_cagr_3yr_min':
            # We don't have 3yr in the table for now, approximate with 5yr
            mask &= (df['revenue_cagr_5yr'] >= threshold)
            
    return df[mask]

def export_screener_results(results_dict):
    """Export to Excel with colour-coding"""
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    with pd.ExcelWriter(OUTPUT_FILE, engine='openpyxl') as writer:
        for preset_name, preset_df in results_dict.items():
            # Sort by composite score
            preset_df = preset_df.sort_values('composite_quality_score', ascending=False)
            
            # Select key columns to display
            cols = ['company_id', 'company_name', 'broad_sector', 'composite_quality_score', 
                    'return_on_equity_pct', 'debt_to_equity', 'free_cash_flow_cr', 
                    'revenue_cagr_5yr', 'pe_ratio', 'dividend_yield_pct']
            
            # Filter columns that actually exist
            display_cols = [c for c in cols if c in preset_df.columns]
            export_df = preset_df[display_cols]
            
            export_df.to_excel(writer, sheet_name=preset_name[:31], index=False)
            
            # Add simple green fill for the score column
            worksheet = writer.sheets[preset_name[:31]]
            green_fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
            
            # Find the composite score column index (1-based)
            score_col_idx = display_cols.index('composite_quality_score') + 1
            
            for row in range(2, len(export_df) + 2):
                cell = worksheet.cell(row=row, column=score_col_idx)
                if isinstance(cell.value, (int, float)) and not math.isnan(cell.value):
                    if cell.value >= 70:
                        cell.fill = green_fill
                    
    print(f"Exported screener results to {OUTPUT_FILE}")

def run_screener():
    print("=== RUNNING SPRINT 3 SCREENER ENGINE ===")
    
    with open(CONFIG_PATH, 'r') as f:
        config = yaml.safe_load(f)
        
    df, de_df = load_screener_data()
    df = calculate_composite_score(df)
    
    results = {}
    for preset_key, preset_data in config['presets'].items():
        print(f"Applying preset: {preset_data['name']}...")
        filtered_df = apply_filters(df, preset_data['filters'], de_df)
        results[preset_key] = filtered_df
        print(f"Found {len(filtered_df)} companies.")
        
    export_screener_results(results)

if __name__ == "__main__":
    run_screener()
