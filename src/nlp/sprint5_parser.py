"""
=============================================================================
NLP TEXT PARSER (Sprint 5)
=============================================================================
Parses the unstructured text fields in analysis.xlsx using Regular Expressions.
Extracts the time period and percentage value.
=============================================================================
"""

import pandas as pd
import sqlite3
import re
import os

INPUT_FILE = "data/raw/analysis.xlsx"
DB_PATH = "data/nifty100.db"
OUTPUT_PARSED = "output/analysis_parsed.csv"
OUTPUT_FAILURES = "output/parse_failures.csv"

def parse_analysis_text():
    print("=== RUNNING SPRINT 5 NLP PARSER ===")
    
    # Read Excel, skipping the blank first row
    # The header is on row 2 (index 1 in 0-indexed)
    df = pd.read_excel(INPUT_FILE, skiprows=1)
    
    # In analysis.xlsx, the column 'company_id' is already the ticker string (e.g. HDFCBANK)
    # which matches 'id' in the companies table. So we don't need to join.

    
    target_fields = ['compounded_sales_growth', 'compounded_profit_growth', 'stock_price_cagr', 'roe']
    
    # Regex pattern: optionally matches "Last Year", "1 Year" or "\d+ Years" 
    # Example: "10 Years: 21%" or "5 Years 14%" or "Last Year: 12%"
    # Group 1: period (number, or '1' if Last/1 Year), Group 2: percentage
    
    # Let's make the regex robust:
    # It should extract the digits before Year(s) OR handle "Last Year" as 1
    # Then extract digits before %
    
    parsed_records = []
    failures = []
    
    for idx, row in df.iterrows():
        comp_id = row['company_id']
        
        for metric in target_fields:
            if metric not in row or pd.isna(row[metric]):
                continue
                
            text_val = str(row[metric]).strip()
            if not text_val:
                continue
                
            # Regex to match:
            # - either digits followed by Year(s) OR 'Last Year'
            # - optionally a colon
            # - digits followed by %
            # Note: The sprint instruction says: (\d+)\s*Years?:?\s*([\d.-]+)% 
            # (Adding minus sign to handle negative values like -2%)
            
            # Since 'Last Year' is also in the data, let's normalize it to "1 Year"
            norm_text = text_val.replace("Last Year", "1 Year")
            
            match = re.search(r'(\d+)\s*Years?:?\s*([\d.-]+)%?', norm_text, re.IGNORECASE)
            
            if match:
                period = int(match.group(1))
                value = float(match.group(2))
                
                parsed_records.append({
                    'company_id': comp_id,
                    'metric_type': metric,
                    'period_years': period,
                    'value_pct': value
                })
            else:
                failures.append({
                    'company_id': comp_id,
                    'metric_type': metric,
                    'original_text': text_val
                })
                
    parsed_df = pd.DataFrame(parsed_records)
    failures_df = pd.DataFrame(failures)
    
    os.makedirs("output", exist_ok=True)
    parsed_df.to_csv(OUTPUT_PARSED, index=False)
    failures_df.to_csv(OUTPUT_FAILURES, index=False)
    
    print(f"Parsed {len(parsed_df)} records successfully. Saved to {OUTPUT_PARSED}")
    if len(failures_df) > 0:
        print(f"Failed to parse {len(failures_df)} records. Saved to {OUTPUT_FAILURES}")
        
    return parsed_df

if __name__ == "__main__":
    parse_analysis_text()
