"""
=============================================================================
CLUSTER PROFILING & STATISTICS MODULE (Sprint 6)
=============================================================================
Computes statistics, correlations, and outliers for the portfolio.
=============================================================================
"""

import sqlite3
import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import seaborn as sns

DB_PATH = "data/nifty100.db"
OUTPUT_STATS = "output/portfolio_stats.csv"
OUTPUT_OUTLIERS = "output/outlier_report.csv"
HEATMAP_PLOT = "reports/correlation_heatmap.png"

def run_profiling():
    print("=== RUNNING SPRINT 6 PROFILING ===")
    
    conn = sqlite3.connect(DB_PATH)
    ratios = pd.read_sql("SELECT r.*, c.company_name, s.broad_sector FROM financial_ratios r JOIN companies c ON r.company_id = c.id LEFT JOIN sectors s ON c.id = s.company_id", conn)
    conn.close()
    
    latest_ratios = ratios.sort_values('year').groupby('company_id').tail(1).copy()
    
    # KPIs for analysis
    kpis = ['return_on_equity_pct', 'debt_to_equity', 'net_profit_margin_pct', 'revenue_cagr_5yr', 
            'pat_cagr_5yr', 'free_cash_flow_cr', 'interest_coverage', 'eps_cagr_5yr']
    
    kpis = [k for k in kpis if k in latest_ratios.columns]
    
    # 1. Correlation Heatmap
    corr = latest_ratios[kpis].corr()
    
    os.makedirs("reports", exist_ok=True)
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f", vmin=-1, vmax=1)
    plt.title('KPI Correlation Heatmap (Latest Year)')
    plt.tight_layout()
    plt.savefig(HEATMAP_PLOT)
    plt.close()
    
    # 2. Outlier Detection (Z-score > 3 per sector)
    outliers = []
    
    for sector, group in latest_ratios.groupby('broad_sector'):
        for kpi in kpis:
            if group[kpi].notna().sum() < 3: # Not enough data for z-score
                continue
                
            mean = group[kpi].mean()
            std = group[kpi].std()
            
            if std > 0:
                z_scores = (group[kpi] - mean) / std
                outlier_rows = group[abs(z_scores) > 3]
                
                for _, row in outlier_rows.iterrows():
                    outliers.append({
                        'company_id': row['company_id'],
                        'company_name': row['company_name'],
                        'sector': sector,
                        'metric': kpi,
                        'value': row[kpi],
                        'z_score': abs((row[kpi] - mean) / std)
                    })
                    
    outliers_df = pd.DataFrame(outliers)
    os.makedirs("output", exist_ok=True)
    if not outliers_df.empty:
        outliers_df.to_csv(OUTPUT_OUTLIERS, index=False)
    else:
        pd.DataFrame(columns=['company_id', 'metric', 'z_score']).to_csv(OUTPUT_OUTLIERS, index=False)
        
    # 3. Portfolio Statistics (P10, P25, P50, P75, P90, Mean, Std)
    stats_data = []
    for kpi in kpis:
        s = latest_ratios[kpi].dropna()
        if not s.empty:
            stats_data.append({
                'Metric': kpi,
                'P10': np.percentile(s, 10),
                'P25': np.percentile(s, 25),
                'P50 (Median)': np.percentile(s, 50),
                'P75': np.percentile(s, 75),
                'P90': np.percentile(s, 90),
                'Mean': s.mean(),
                'Std': s.std()
            })
            
    stats_df = pd.DataFrame(stats_data)
    stats_df.to_csv(OUTPUT_STATS, index=False)
    
    print(f"Generated Heatmap at {HEATMAP_PLOT}")
    print(f"Found {len(outliers_df)} outliers. Saved to {OUTPUT_OUTLIERS}")
    print(f"Generated Portfolio Stats for {len(stats_df)} KPIs. Saved to {OUTPUT_STATS}")

if __name__ == "__main__":
    run_profiling()
