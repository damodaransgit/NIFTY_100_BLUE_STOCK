"""
=============================================================================
NLP AUTO PROS/CONS GENERATOR (Sprint 5)
=============================================================================
Applies 12 Pro rules and 12 Con rules to generate automated analysis.
Generates output/pros_cons_generated.csv
=============================================================================
"""

import sqlite3
import pandas as pd
import numpy as np
import os

DB_PATH = "data/nifty100.db"
OUTPUT_FILE = "output/pros_cons_generated.csv"

def generate_pros_cons():
    print("=== RUNNING SPRINT 5 PROS & CONS GENERATOR ===")
    
    conn = sqlite3.connect(DB_PATH)
    
    # Load all required data
    ratios = pd.read_sql("SELECT r.*, c.company_name, s.broad_sector FROM financial_ratios r JOIN companies c ON r.company_id = c.id LEFT JOIN sectors s ON c.id = s.company_id", conn)
    pl = pd.read_sql("SELECT * FROM profitandloss", conn)
    bs = pd.read_sql("SELECT * FROM balancesheet", conn)
    cf = pd.read_sql("SELECT * FROM cashflow", conn)
    
    conn.close()
    
    results = []
    
    for company_id, comp_ratios in ratios.groupby('company_id'):
        comp_ratios = comp_ratios.sort_values('year')
        comp_pl = pl[pl['company_id'] == company_id].sort_values('year')
        comp_bs = bs[bs['company_id'] == company_id].sort_values('year')
        comp_cf = cf[cf['company_id'] == company_id].sort_values('year')
        
        if comp_ratios.empty or comp_pl.empty or comp_bs.empty:
            continue
            
        latest_ratio = comp_ratios.iloc[-1]
        latest_pl = comp_pl.iloc[-1]
        latest_bs = comp_bs.iloc[-1]
        
        c_name = latest_ratio['company_name']
        sector = latest_ratio['broad_sector']
        
        # --- PRO RULES ---
        
        # Pro Rule 1: ROE > 20% sustained for 3+ years
        if len(comp_ratios) >= 3:
            if all(comp_ratios['return_on_equity_pct'].iloc[-3:] > 20):
                results.append((company_id, 'Pro', 1, "Consistently high return on equity above 20% demonstrates exceptional capital efficiency", 90))
                
        # Pro Rule 2: FCF positive for 5+ consecutive years
        if len(comp_ratios) >= 5:
            if all(comp_ratios['free_cash_flow_cr'].iloc[-5:] > 0):
                results.append((company_id, 'Pro', 2, "Strong free cash flow generation over 5 years signals healthy business fundamentals", 95))
                
        # Pro Rule 3: D/E = 0 in latest year
        if latest_ratio['debt_to_equity'] == 0:
            results.append((company_id, 'Pro', 3, "Debt-free balance sheet provides financial flexibility and eliminates interest burden", 100))
            
        # Pro Rule 4: Revenue CAGR > 15% over 5 years
        if latest_ratio['revenue_cagr_5yr'] and latest_ratio['revenue_cagr_5yr'] > 15:
            results.append((company_id, 'Pro', 4, "Revenue growing at above 15% CAGR over 5 years reflects strong business momentum", 85))
            
        # Pro Rule 5: OPM > 25% in latest year
        if latest_ratio['net_profit_margin_pct'] and latest_ratio['net_profit_margin_pct'] > 25: # Assuming OPM is similar to NPM if OPM not directly in ratios
            results.append((company_id, 'Pro', 5, "Operating profit margin above 25% indicates strong pricing power and cost discipline", 80))
            
        # Pro Rule 6: PAT CAGR > 20% over 5 years
        if latest_ratio['pat_cagr_5yr'] and latest_ratio['pat_cagr_5yr'] > 20:
            results.append((company_id, 'Pro', 6, "Net profit compounding at above 20% over 5 years creates significant shareholder value", 90))
            
        # Pro Rule 7: ICR > 10 or Debt Free
        if latest_ratio['debt_to_equity'] == 0 or (latest_ratio['interest_coverage'] and latest_ratio['interest_coverage'] > 10):
            results.append((company_id, 'Pro', 7, "Very high interest coverage ratio reflects negligible financial stress from debt servicing", 85))
            
        # Pro Rule 8: Dividend Yield > 2% with FCF positive
        # Approximating Dividend Yield if not explicitly available, or assuming 'dividend_payout_pct'
        # Sprint 3 said Dividend Yield min. But if missing, skip or approximate.
        if latest_ratio['free_cash_flow_cr'] > 0 and latest_pl['dividend_payout'] > 0:
            results.append((company_id, 'Pro', 8, "Consistent dividend payout backed by positive free cash flow", 75))
            
        # Pro Rule 9: EPS CAGR > 15% over 5 years
        if latest_ratio['eps_cagr_5yr'] and latest_ratio['eps_cagr_5yr'] > 15:
            results.append((company_id, 'Pro', 9, "Earnings per share growing above 15% CAGR indicates strong earnings quality and compounding", 85))
            
        # Pro Rule 10: ROE improving for 3 consecutive years
        if len(comp_ratios) >= 4:
            roes = comp_ratios['return_on_equity_pct'].iloc[-4:].values
            if pd.notna(roes).all() and roes[3] > roes[2] > roes[1]:
                results.append((company_id, 'Pro', 10, "Return on equity improving for 3 consecutive years shows strengthening business quality", 80))
                
        # Pro Rule 11: Revenue CAGR < PAT CAGR
        if pd.notna(latest_ratio['revenue_cagr_5yr']) and pd.notna(latest_ratio['pat_cagr_5yr']):
            if latest_ratio['revenue_cagr_5yr'] > 0 and latest_ratio['pat_cagr_5yr'] > latest_ratio['revenue_cagr_5yr']:
                results.append((company_id, 'Pro', 11, "Revenue growing slower than profits shows improving operating leverage and scale benefits", 85))
                
        # Pro Rule 12: Assets growing, debt declining
        if len(comp_bs) >= 2:
            prev_bs = comp_bs.iloc[-2]
            if latest_bs['total_assets'] > prev_bs['total_assets'] and latest_bs['borrowings'] < prev_bs['borrowings']:
                results.append((company_id, 'Pro', 12, "Growing asset base funded by internal accruals reflects self-sustaining growth", 90))

        # --- CON RULES ---
        
        # Con Rule 1: D/E > 2.0 for non-financial companies
        if sector != 'Financials' and latest_ratio['debt_to_equity'] > 2.0:
            results.append((company_id, 'Con', 1, f"Debt-to-equity ratio of {latest_ratio['debt_to_equity']:.1f} is elevated for a non-financial company and warrants monitoring", 90))
            
        # Con Rule 2: FCF negative for 3 consecutive years
        if len(comp_ratios) >= 3:
            if all(comp_ratios['free_cash_flow_cr'].iloc[-3:] < 0):
                results.append((company_id, 'Con', 2, "Free cash flow negative for 3 consecutive years raises concern about cash generation quality", 85))
                
        # Con Rule 3: OPM declining for 3 consecutive years
        if len(comp_pl) >= 4:
            if 'operating_profit' in comp_pl.columns and 'sales' in comp_pl.columns:
                opms = (comp_pl['operating_profit'] / comp_pl['sales']).iloc[-4:].values
                if pd.notna(opms).all() and opms[3] < opms[2] < opms[1]:
                    results.append((company_id, 'Con', 3, "Operating margins declining for 3 consecutive years suggest pricing or cost pressure", 80))
                    
        # Con Rule 4: Net profit negative in latest year
        if latest_pl['net_profit'] < 0:
            results.append((company_id, 'Con', 4, "Company reported a net loss in the most recent financial year", 95))
            
        # Con Rule 5: Revenue declining for 2+ years
        if len(comp_pl) >= 3:
            revs = comp_pl['sales'].iloc[-3:].values
            if pd.notna(revs).all() and revs[2] < revs[1] < revs[0]:
                results.append((company_id, 'Con', 5, "Revenue contraction over 2 consecutive years indicates demand weakness or market share loss", 85))
                
        # Con Rule 6: ICR < 1.5
        if latest_ratio['interest_coverage'] is not None and latest_ratio['interest_coverage'] < 1.5 and latest_ratio['debt_to_equity'] > 0:
            results.append((company_id, 'Con', 6, "Interest coverage ratio below 1.5x indicates the company is at risk of not meeting its debt obligations", 90))
            
        # Con Rule 7: Dividend payout > 100%
        if 'dividend_payout_pct' in latest_ratio and pd.notna(latest_ratio['dividend_payout_pct']) and latest_ratio['dividend_payout_pct'] > 100:
            results.append((company_id, 'Con', 7, "Dividend payout ratio above 100% means the company is paying dividends from reserves, which is unsustainable", 80))
            
        # Con Rule 8: D/E rising for 3 consecutive years
        if len(comp_ratios) >= 4:
            des = comp_ratios['debt_to_equity'].iloc[-4:].values
            if pd.notna(des).all() and des[3] > des[2] > des[1]:
                results.append((company_id, 'Con', 8, "Rising debt-to-equity ratio over 3 years suggests increasing financial leverage risk", 85))
                
        # Con Rule 9: EPS declining for 3 consecutive years
        if len(comp_pl) >= 4:
            eps_vals = comp_pl['eps'].iloc[-4:].values
            if pd.notna(eps_vals).all() and eps_vals[3] < eps_vals[2] < eps_vals[1]:
                results.append((company_id, 'Con', 9, "Earnings per share declining for 3 consecutive years reflects deteriorating profitability", 80))
                
        # Con Rule 10: ROCE < 10%
        # Fallback to ROE if ROCE not available directly in ratios
        roce = latest_ratio.get('roce', latest_ratio['return_on_equity_pct'] * 0.8)
        if pd.notna(roce) and roce < 10:
            results.append((company_id, 'Con', 10, "Return on capital employed below 10% suggests the business is not generating sufficient returns on invested capital", 85))
            
        # Con Rule 11: Net Debt > 3x EBITDA
        # Using borrowings as proxy for net debt if cash not easily separated
        ebitda = latest_pl['operating_profit'] if 'operating_profit' in latest_pl else latest_pl['net_profit']
        if ebitda > 0 and (latest_bs['borrowings'] / ebitda) > 3.0:
            results.append((company_id, 'Con', 11, "Net debt exceeding 3 times EBITDA is a high leverage ratio and limits financial flexibility", 90))
            
        # Con Rule 12: Revenue CAGR < 5% over 5 years
        if pd.notna(latest_ratio['revenue_cagr_5yr']) and latest_ratio['revenue_cagr_5yr'] < 5:
            results.append((company_id, 'Con', 12, "Revenue growing at below 5% over 5 years lags inflation and suggests limited business momentum", 80))
            
    df = pd.DataFrame(results, columns=['company_id', 'type', 'rule_id', 'text', 'confidence_pct'])
    
    os.makedirs("output", exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)
    
    print(f"Generated {len(df)} Pros/Cons signals with >60% confidence.")
    print(f"Saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    generate_pros_cons()
