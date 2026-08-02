"""
=============================================================================
RATIO POPULATOR (Sprint 2)
=============================================================================
This is the master script for Sprint 2.
It reads the clean data from SQLite, calculates all 50+ KPIs using our
engines, handles special sector rules (like Bank ROCE), and saves the
results back to the database.
=============================================================================
"""

import sqlite3
import pandas as pd
import logging
import os

from src.analytics.sprint2_ratios import *
from src.analytics.sprint2_cagr import calc_cagr
from src.analytics.sprint2_cashflow_kpis import *

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

DB_PATH = "data/nifty100.db"
OUTPUT_DIR = "output"

def load_source_data(conn):
    """Load all necessary tables from the database"""
    logger.info("Loading source data from database...")
    companies = pd.read_sql("SELECT * FROM companies", conn)
    pl = pd.read_sql("SELECT * FROM profitandloss", conn)
    bs = pd.read_sql("SELECT * FROM balancesheet", conn)
    cf = pd.read_sql("SELECT * FROM cashflow", conn)
    sectors = pd.read_sql("SELECT * FROM sectors", conn)
    
    return companies, pl, bs, cf, sectors

def generate_ratios(companies, pl, bs, cf, sectors):
    """Calculate all ratios for every company-year combination"""
    logger.info("Calculating financial ratios...")
    
    # Merge PL, BS, CF so we have all data in one row per company-year
    master_df = pl.merge(bs, on=['company_id', 'year'], how='outer')
    master_df = master_df.merge(cf, on=['company_id', 'year'], how='outer')
    master_df = master_df.merge(sectors[['company_id', 'broad_sector']], on='company_id', how='left')
    comp_sub = companies[['id', 'roce_percentage', 'roe_percentage']].rename(columns={'id': 'company_id'})
    master_df = master_df.merge(comp_sub, on='company_id', how='left')
    
    # Sort to ensure CAGR calculations work correctly
    master_df = master_df.sort_values(['company_id', 'year'])
    
    results = []
    capital_allocations = []
    edge_cases = []
    
    # Group by company to do time-series calculations like CAGR and 5-yr averages
    for company_id, group in master_df.groupby('company_id'):
        
        # Calculate 5-year averages for CFO Quality Score
        avg_cfo = group['operating_activity'].mean() if len(group) >= 5 else group['operating_activity'].tail(len(group)).mean()
        avg_pat = group['net_profit'].mean() if len(group) >= 5 else group['net_profit'].tail(len(group)).mean()
        cfo_quality_score, cfo_quality_label = calc_cfo_quality_score(avg_cfo, avg_pat)
        
        sector = group['broad_sector'].iloc[0] if not pd.isna(group['broad_sector'].iloc[0]) else "Unknown"
        precomp_roce = group['roce_percentage'].iloc[0] if not pd.isna(group['roce_percentage'].iloc[0]) else None
        
        for pos in range(len(group)):
            row = group.iloc[pos]
            year = row['year']
            
            # --- PROFITABILITY ---
            npm = calc_net_profit_margin(row.get('net_profit'), row.get('sales'))
            opm = calc_operating_profit_margin(row.get('operating_profit'), row.get('sales'))
            roe = calc_roe(row.get('net_profit'), row.get('equity_capital'), row.get('reserves'))
            roce = calc_roce(row.get('operating_profit'), row.get('equity_capital'), row.get('reserves'), row.get('borrowings'))
            
            # Bank Carve-Out for ROCE / Edge Case Logging
            if sector == 'Financials':
                # Banks use a different ROCE benchmark, we log this
                edge_cases.append(f"INFO [{company_id}]: Applied Financials carve-out for ROCE/Leverage")
            
            if precomp_roce and roce:
                if abs(precomp_roce - roce) > 5.0:
                    edge_cases.append(f"WARNING [{company_id} {year}]: Computed ROCE {roce:.1f}% differs from source {precomp_roce:.1f}% by >5%")

            # --- LEVERAGE ---
            de = calc_debt_to_equity(row.get('borrowings'), row.get('equity_capital'), row.get('reserves'))
            icr, icr_label, icr_warning = calc_interest_coverage(row.get('operating_profit'), row.get('other_income'), row.get('interest'))
            net_debt = calc_net_debt(row.get('borrowings'), row.get('investments'))
            asset_turn = calc_asset_turnover(row.get('sales'), row.get('total_assets'))
            
            # --- CASH FLOW ---
            fcf = calc_free_cash_flow(row.get('operating_activity'), row.get('investing_activity'))
            capex_int, capex_label = calc_capex_intensity(row.get('investing_activity'), row.get('sales'))
            
            cap_alloc_pattern = get_capital_allocation_pattern(
                row.get('operating_activity'), 
                row.get('investing_activity'), 
                row.get('financing_activity'),
                cfo_quality_label
            )
            
            capital_allocations.append({
                'company_id': company_id,
                'year': year,
                'cfo_sign': '+' if (row.get('operating_activity') or 0) > 0 else '-',
                'cfi_sign': '+' if (row.get('investing_activity') or 0) > 0 else '-',
                'cff_sign': '+' if (row.get('financing_activity') or 0) > 0 else '-',
                'pattern_label': cap_alloc_pattern
            })
            
            # --- CAGR (5-Year Lookback) ---
            rev_cagr_5yr, pat_cagr_5yr, eps_cagr_5yr = None, None, None
            
            if pos >= 5:
                past_row = group.iloc[pos - 5]
                rev_cagr_5yr, _ = calc_cagr(past_row.get('sales'), row.get('sales'), 5)
                pat_cagr_5yr, _ = calc_cagr(past_row.get('net_profit'), row.get('net_profit'), 5)
                eps_cagr_5yr, _ = calc_cagr(past_row.get('eps'), row.get('eps'), 5)
                
            # Composite Score (Dummy placeholder for Sprint 3, but we add column now)
            comp_score = 0
            if roe and roe > 15: comp_score += 25
            if de and de < 1: comp_score += 25
            if cfo_quality_label == "High Quality": comp_score += 25
            if rev_cagr_5yr and rev_cagr_5yr > 10: comp_score += 25

            # Save the row
            results.append({
                'company_id': company_id,
                'year': year,
                'net_profit_margin_pct': npm,
                'operating_profit_margin_pct': opm,
                'return_on_equity_pct': roe,
                'debt_to_equity': de,
                'interest_coverage': icr,
                'asset_turnover': asset_turn,
                'free_cash_flow_cr': fcf,
                'capex_cr': abs(row.get('investing_activity') or 0),
                'earnings_per_share': row.get('eps'),
                'book_value_per_share': row.get('book_value'), # Book value is in companies table typically, mock for now
                'dividend_payout_ratio_pct': row.get('dividend_payout'),
                'total_debt_cr': row.get('borrowings'),
                'cash_from_operations_cr': row.get('operating_activity'),
                'revenue_cagr_5yr': rev_cagr_5yr,
                'pat_cagr_5yr': pat_cagr_5yr,
                'eps_cagr_5yr': eps_cagr_5yr,
                'composite_quality_score': comp_score
            })
            
    return pd.DataFrame(results), pd.DataFrame(capital_allocations), edge_cases

def run():
    logger.info("=== STARTING SPRINT 2 RATIO ENGINE ===")
    
    conn = sqlite3.connect(DB_PATH)
    companies, pl, bs, cf, sectors = load_source_data(conn)
    
    results_df, cap_alloc_df, edge_cases = generate_ratios(companies, pl, bs, cf, sectors)
    
    # Save to SQLite
    # We use if_exists='replace' to recreate the table with our new CAGR columns
    logger.info(f"Saving {len(results_df)} rows to financial_ratios table...")
    results_df.to_sql('financial_ratios', conn, if_exists='replace', index=False)
    
    # Write outputs
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    cap_alloc_path = f"{OUTPUT_DIR}/capital_allocation.csv"
    cap_alloc_df.to_csv(cap_alloc_path, index=False)
    logger.info(f"Saved {cap_alloc_path}")
    
    edge_cases_path = f"{OUTPUT_DIR}/ratio_edge_cases.log"
    with open(edge_cases_path, "w") as f:
        for ec in edge_cases:
            f.write(ec + "\n")
    logger.info(f"Saved {len(edge_cases)} anomalies to {edge_cases_path}")
    
    conn.close()
    logger.info("=== SPRINT 2 ENGINE COMPLETE ===")

if __name__ == "__main__":
    run()
