"""
=============================================================================
VALUATION MODULE (Sprint 4)
=============================================================================
Checks if a company is cheap (Discount) or expensive (Caution) based on 
its P/E ratio compared to its sector median.
Also calculates Free Cash Flow (FCF) yield.
=============================================================================
"""

import sqlite3
import pandas as pd
import os

DB_PATH = "data/nifty100.db"
OUTPUT_SUMMARY = "output/valuation_summary.xlsx"
OUTPUT_FLAGS = "output/valuation_flags.csv"

def get_valuation_data():
    conn = sqlite3.connect(DB_PATH)
    
    # We load latest financial ratios, market cap, and sector
    query = """
    SELECT 
        c.id as company_id, c.company_name, s.broad_sector,
        m.pe_ratio, m.pb_ratio, m.ev_ebitda, m.market_cap_crore,
        f.free_cash_flow_cr, f.year
    FROM companies c
    JOIN sectors s ON c.id = s.company_id
    JOIN financial_ratios f ON c.id = f.company_id
    JOIN market_cap m ON c.id = m.company_id AND CAST(SUBSTR(f.year, 1, 4) AS INTEGER) = m.year
    WHERE f.year = (
        SELECT MAX(year) FROM financial_ratios f2 WHERE f2.company_id = c.id
    )
    """
    df = pd.read_sql(query, conn)
    
    # We also need to get the 5-year median PE for each company
    pe_history_query = """
    SELECT company_id, pe_ratio FROM market_cap
    WHERE pe_ratio IS NOT NULL
    """
    pe_history = pd.read_sql(pe_history_query, conn)
    conn.close()
    
    # Group by company to find 5yr median PE (or all available history)
    median_pe = pe_history.groupby('company_id')['pe_ratio'].median().reset_index()
    median_pe.rename(columns={'pe_ratio': '5yr_median_PE'}, inplace=True)
    
    df = df.merge(median_pe, on='company_id', how='left')
    return df

def apply_valuation_logic(df):
    # 1. Compute FCF Yield = (FCF / Market Cap) * 100
    # Note: FCF is usually absolute (crores), Market Cap is also in crores
    df['FCF_yield_pct'] = (df['free_cash_flow_cr'] / df['market_cap_crore']) * 100
    
    # 2. Compute Sector Median P/E
    sector_medians = df.groupby('broad_sector')['pe_ratio'].median().reset_index()
    sector_medians.rename(columns={'pe_ratio': 'sector_median_pe'}, inplace=True)
    
    df = df.merge(sector_medians, on='broad_sector', how='left')
    
    # 3. Apply Overvaluation flags
    def flag_valuation(row):
        if pd.isna(row['pe_ratio']) or pd.isna(row['sector_median_pe']):
            return 'Fair' # Default if missing data
            
        pe = row['pe_ratio']
        s_med = row['sector_median_pe']
        
        if pe > (s_med * 1.5):
            return 'Caution'
        elif pe < (s_med * 0.7):
            return 'Discount'
        else:
            return 'Fair'
            
    df['flag'] = df.apply(flag_valuation, axis=1)
    
    # % vs Sector Median
    df['PE_vs_sector_median_pct'] = ((df['pe_ratio'] / df['sector_median_pe']) - 1) * 100
    
    return df

def run_valuation():
    print("=== RUNNING SPRINT 4 VALUATION ENGINE ===")
    df = get_valuation_data()
    df = apply_valuation_logic(df)
    
    # Prepare export dataframe
    export_cols = [
        'company_id', 'company_name', 'broad_sector', 'pe_ratio', 'pb_ratio', 
        'ev_ebitda', 'FCF_yield_pct', '5yr_median_PE', 'PE_vs_sector_median_pct', 'flag'
    ]
    export_df = df[export_cols].rename(columns={'pe_ratio': 'P/E', 'pb_ratio': 'P/B', 'ev_ebitda': 'EV/EBITDA', 'broad_sector': 'sector'})
    
    os.makedirs("output", exist_ok=True)
    export_df.to_excel(OUTPUT_SUMMARY, index=False)
    print(f"Saved {OUTPUT_SUMMARY}")
    
    # Generate flags CSV
    flags_df = export_df[export_df['flag'].isin(['Caution', 'Discount'])]
    flags_df.to_csv(OUTPUT_FLAGS, index=False)
    print(f"Saved {OUTPUT_FLAGS} ({len(flags_df)} companies flagged)")

if __name__ == "__main__":
    run_valuation()
