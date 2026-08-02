"""
=============================================================================
ETL LOADER — The Engine Room
=============================================================================
This script does all the heavy lifting for Sprint 1. It:
1. Reads all 12 messy Excel files from data/raw/ and data/supporting/
2. Pushes them through our Normalisers to clean them up
3. Runs the Validator to catch broken data
4. Creates the SQLite database structure (from schema.sql)
5. Saves all the clean data into the database
6. Generates a load_audit.csv report showing what happened
=============================================================================
"""

import os
import sqlite3
import pandas as pd
import logging
from datetime import datetime

# Import our custom modules
from src.etl.sprint1_normaliser import normalize_year, normalize_ticker
from src.etl.sprint1_validator import DataValidator

# Setup basic logging to see what's happening
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

# Constants
DB_PATH = "data/nifty100.db"
SCHEMA_PATH = "db/sprint1_schema.sql"
RAW_DIR = "data/raw"
SUPP_DIR = "data/supporting"
AUDIT_PATH = "output/load_audit.csv"

# Configuration for how to load each file
# Core files need header=1 (skip the first row). Supp files need header=0
FILE_CONFIG = {
    # Core (header=1)
    "companies": {"path": f"{RAW_DIR}/companies.xlsx", "header": 1},
    "profitandloss": {"path": f"{RAW_DIR}/profitandloss.xlsx", "header": 1},
    "balancesheet": {"path": f"{RAW_DIR}/balancesheet.xlsx", "header": 1},
    "cashflow": {"path": f"{RAW_DIR}/cashflow.xlsx", "header": 1},
    "analysis": {"path": f"{RAW_DIR}/analysis.xlsx", "header": 1},
    "documents": {"path": f"{RAW_DIR}/documents.xlsx", "header": 1},
    "prosandcons": {"path": f"{RAW_DIR}/prosandcons.xlsx", "header": 1},
    
    # Supplementary (header=0)
    "sectors": {"path": f"{SUPP_DIR}/sectors.xlsx", "header": 0},
    "stock_prices": {"path": f"{SUPP_DIR}/stock_prices.xlsx", "header": 0},
    "market_cap": {"path": f"{SUPP_DIR}/market_cap.xlsx", "header": 0},
    "financial_ratios": {"path": f"{SUPP_DIR}/financial_ratios.xlsx", "header": 0},
    "peer_groups": {"path": f"{SUPP_DIR}/peer_groups.xlsx", "header": 0}
}

def setup_database():
    """Create the SQLite database and run the schema file to create tables"""
    logger.info("Setting up database schema...")
    
    # Make sure the data directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    # Connect to database (creates it if it doesn't exist)
    conn = sqlite3.connect(DB_PATH)
    
    # Read and execute the schema SQL
    with open(SCHEMA_PATH, 'r') as f:
        schema_sql = f.read()
    
    try:
        conn.executescript(schema_sql)
        logger.info("Database schema created successfully.")
    except Exception as e:
        logger.error(f"Failed to create schema: {e}")
        
    return conn

def load_excel_files():
    """Read all 12 Excel files into pandas DataFrames"""
    dataframes = {}
    
    for table_name, config in FILE_CONFIG.items():
        filepath = config["path"]
        header_row = config["header"]
        
        logger.info(f"Loading {filepath} (header={header_row})...")
        try:
            # Read Excel file
            df = pd.read_excel(filepath, header=header_row)
            
            # NORMALISATION STEP 1: Clean column names (lowercase, replace spaces with underscores)
            df.columns = [str(c).strip().lower().replace(' ', '_').replace('.', '') for c in df.columns]
            
            # Special case for Documents table where Year is capitalized in raw data
            if table_name == 'documents' and 'year' in df.columns:
                df.rename(columns={'year': 'year'}, inplace=True)
                
            # Special fix for specific files
            if table_name == 'prosandcons' and 'unnamed:_0' in df.columns:
                df.rename(columns={'unnamed:_0': 'id'}, inplace=True)
                
            dataframes[table_name] = df
            
        except Exception as e:
            logger.error(f"Failed to load {filepath}: {e}")
            
    return dataframes

def apply_normalisers(dataframes):
    """Apply our custom clean-up functions to the data"""
    logger.info("Applying normalisers...")
    
    for table_name, df in dataframes.items():
        # NORMALISATION STEP 2: Clean company IDs (tickers)
        if 'company_id' in df.columns:
            df['company_id'] = df['company_id'].apply(normalize_ticker)
        elif 'id' in df.columns and table_name == 'companies':
            # In the companies table, the ticker is just called 'id'
            df['id'] = df['id'].apply(normalize_ticker)
            
        # NORMALISATION STEP 3: Clean messy years
        # But only for time-series tables (documents uses normal calendar years)
        if 'year' in df.columns and table_name in ['profitandloss', 'balancesheet', 'cashflow']:
            df['year'] = df['year'].apply(normalize_year)
            
            # Remove rows where year couldn't be parsed (PARSE_ERROR)
            bad_years = len(df[df['year'] == "PARSE_ERROR"])
            if bad_years > 0:
                logger.warning(f"Dropping {bad_years} rows from {table_name} due to PARSE_ERROR in year")
                df = df[df['year'] != "PARSE_ERROR"]
                dataframes[table_name] = df
                
    return dataframes

def save_to_database(conn, dataframes):
    """Save all clean DataFrames into the SQLite database"""
    audit_log = []
    
    # We must load companies FIRST because of Foreign Key constraints
    load_order = ['companies'] + [t for t in dataframes.keys() if t != 'companies']
    
    for table_name in load_order:
        df = dataframes[table_name]
        start_time = datetime.now()
        
        logger.info(f"Saving {table_name} to database ({len(df)} rows)...")
        
        try:
            # We don't want to insert duplicate IDs in master tables
            if table_name == 'companies':
                df = df.drop_duplicates(subset=['id'])
            elif table_name in ['profitandloss', 'balancesheet', 'cashflow']:
                df = df.drop_duplicates(subset=['company_id', 'year'])
                
            # Write to SQLite
            df.to_sql(table_name, conn, if_exists='replace', index=False)
            
            # Record success in audit log
            runtime = (datetime.now() - start_time).total_seconds()
            audit_log.append({
                "table": table_name,
                "rows_in": len(dataframes[table_name]),
                "rows_out": len(df),
                "rejected": len(dataframes[table_name]) - len(df),
                "timestamp": datetime.now().isoformat(),
                "runtime_s": round(runtime, 2)
            })
            
        except Exception as e:
            logger.error(f"Failed to save {table_name} to database: {e}")
            
    # Save audit log to CSV
    os.makedirs("output", exist_ok=True)
    audit_df = pd.DataFrame(audit_log)
    audit_df.to_csv(AUDIT_PATH, index=False)
    logger.info(f"Saved load audit to {AUDIT_PATH}")

def run_etl():
    """Main function that runs the whole process"""
    logger.info("=== STARTING SPRINT 1 ETL PIPELINE ===")
    
    # 1. Setup DB
    conn = setup_database()
    
    # 2. Load Excel Files
    dataframes = load_excel_files()
    
    # 3. Clean Data (Normalise)
    dataframes = apply_normalisers(dataframes)
    
    # 4. Validate Data Quality (16 rules)
    validator = DataValidator()
    validator.run_all_rules(dataframes)
    validator.save_failures_to_csv()
    
    # Check for CRITICAL failures (we'd stop here in a real production system)
    critical_failures = [f for f in validator.failures if f["severity"] == "CRITICAL"]
    if critical_failures:
        logger.warning(f"Found {len(critical_failures)} CRITICAL data quality issues!")
    
    # 5. Save to Database
    save_to_database(conn, dataframes)
    
    # Close database connection
    conn.close()
    logger.info("=== ETL PIPELINE COMPLETE ===")

if __name__ == "__main__":
    run_etl()
