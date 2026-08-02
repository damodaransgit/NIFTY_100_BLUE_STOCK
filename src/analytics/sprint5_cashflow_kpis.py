"""
=============================================================================
CASH FLOW INTELLIGENCE MODULE (Sprint 5)
=============================================================================
Advanced cash flow analysis generating Quality scores, CapEx intensity, 
and detecting Distress or Deleveraging.
=============================================================================
"""

import sqlite3
import pandas as pd
import numpy as np
import os

DB_PATH = "data/nifty100.db"
OUTPUT_FILE = "output/cashflow_intelligence.xlsx"
OUTPUT_ALERTS = "output/distress_alerts.csv"
CAPITAL_ALLOC_FILE = "output/capital_allocation.csv"

def get_cfo_quality_label(ratio):
    if pd.isna(ratio): return "Unknown"
    if ratio > 1.0: return "High Quality"
    elif ratio > 0.5: return "Moderate"
    else: return "Accrual Risk"

def get_capex_label(intensity):
    if pd.isna(intensity): return "Unknown"
    if intensity < 3: return "Asset Light"
    elif intensity < 8: return "Moderate"
    else: return "Capital Intensive"

def generate_cashflow_intelligence():
    print("=== RUNNING SPRINT 5 CASH FLOW INTELLIGENCE ===")
    
    conn = sqlite3.connect(DB_PATH)
    cf = pd.read_sql("SELECT * FROM cashflow", conn)
    pl = pd.read_sql("SELECT * FROM profitandloss", conn)
    bs = pd.read_sql("SELECT * FROM balancesheet", conn)
    companies = pd.read_sql("SELECT c.id as company_id, c.company_name, s.broad_sector FROM companies c LEFT JOIN sectors s ON c.id = s.company_id", conn)
    ratios = pd.read_sql("SELECT company_id, year, free_cash_flow_cr FROM financial_ratios", conn)
    conn.close()
    
    results = []
    alerts = []
    
    # Capital allocation patterns from Sprint 2
    capital_alloc = pd.DataFrame()
    if os.path.exists(CAPITAL_ALLOC_FILE):
        capital_alloc = pd.read_csv(CAPITAL_ALLOC_FILE)
        if 'year' in capital_alloc.columns:
            # Get latest year per company
            capital_alloc = capital_alloc.sort_values('year').groupby('company_id').tail(1)
            
    for comp_id, group_cf in cf.groupby('company_id'):
        group_cf = group_cf.sort_values('year')
        group_pl = pl[pl['company_id'] == comp_id].sort_values('year')
        group_bs = bs[bs['company_id'] == comp_id].sort_values('year')
        group_ratios = ratios[ratios['company_id'] == comp_id].sort_values('year')
        
        if group_cf.empty or group_pl.empty:
            continue
            
        latest_cf = group_cf.iloc[-1]
        latest_pl = group_pl.iloc[-1]
        latest_year = latest_cf['year']
        
        # 1. CFO Quality Score (Avg over up to 5 years)
        merged = group_cf.merge(group_pl, on=['company_id', 'year'], suffixes=('_cf', '_pl'))
        merged = merged.tail(5)
        # CFO / PAT
        merged['cfo_pat'] = merged['operating_activity'] / merged['net_profit'].replace(0, np.nan)
        avg_cfo_quality = merged['cfo_pat'].mean()
        cfo_label = get_cfo_quality_label(avg_cfo_quality)
        
        # 2. CapEx Intensity (latest year)
        # using absolute investing activity (since it's mostly outflow) / sales
        sales = latest_pl['sales']
        if sales > 0:
            capex_intensity = (abs(latest_cf['investing_activity']) / sales) * 100
        else:
            capex_intensity = np.nan
        capex_label = get_capex_label(capex_intensity)
        
        # FCF CAGR (approximated, we don't strictly have to compute it if not requested directly as a complex math, but let's just get it from ratios if possible)
        fcf_cagr_5yr = np.nan
        fcf_conversion_pct = (latest_cf['operating_activity'] / latest_pl['net_profit'] * 100) if latest_pl['net_profit'] > 0 else np.nan
        
        # 3. Distress Signal
        # CFO < 0 AND CFF > 0
        cfo = latest_cf['operating_activity']
        cff = latest_cf['financing_activity']
        distress_flag = cfo < 0 and cff > 0
        
        # 4. Deleveraging flag
        # CFF < 0 AND borrowings declining
        deleveraging_flag = False
        if len(group_bs) >= 2:
            prev_bs = group_bs.iloc[-2]
            latest_bs = group_bs.iloc[-1]
            if cff < 0 and latest_bs['borrowings'] < prev_bs['borrowings']:
                deleveraging_flag = True
                
        # 5. Capital allocation pattern
        pattern = "Unknown"
        if not capital_alloc.empty:
            ca_row = capital_alloc[capital_alloc['company_id'] == comp_id]
            if not ca_row.empty:
                pattern = ca_row.iloc[0]['pattern_label']
                
        results.append({
            'company_id': comp_id,
            'cfo_quality_score': avg_cfo_quality,
            'cfo_quality_label': cfo_label,
            'capex_intensity_pct': capex_intensity,
            'capex_label': capex_label,
            'fcf_cagr_5yr': fcf_cagr_5yr,
            'fcf_conversion_pct': fcf_conversion_pct,
            'distress_flag': distress_flag,
            'deleveraging_flag': deleveraging_flag,
            'capital_allocation_label': pattern
        })
        
        if distress_flag:
            alerts.append({
                'company_id': comp_id,
                'CFO': cfo,
                'CFF': cff,
                'net_profit': latest_pl['net_profit']
            })
            
    df = pd.DataFrame(results)
    df = df.merge(companies, on='company_id', how='left')
    
    # Reorder columns
    cols = ['company_id', 'company_name', 'broad_sector', 'cfo_quality_score', 'cfo_quality_label', 
            'capex_intensity_pct', 'capex_label', 'fcf_cagr_5yr', 'fcf_conversion_pct', 
            'distress_flag', 'deleveraging_flag', 'capital_allocation_label']
    df = df[[c for c in cols if c in df.columns]]
    
    os.makedirs("output", exist_ok=True)
    df.to_excel(OUTPUT_FILE, index=False)
    
    alerts_df = pd.DataFrame(alerts)
    if not alerts_df.empty:
        alerts_df.to_csv(OUTPUT_ALERTS, index=False)
        print(f"Generated {len(alerts_df)} Distress Alerts.")
        
    print(f"Generated Cash Flow Intelligence for {len(df)} companies. Saved to {OUTPUT_FILE}")
    
if __name__ == "__main__":
    generate_cashflow_intelligence()
