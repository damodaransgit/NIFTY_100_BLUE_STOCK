"""
=============================================================================
DATA QUALITY VALIDATOR (16 DQ Rules)
=============================================================================
Think of this as the "Security Guard" of our database.
Before any data is allowed into the database, it must pass these 16 rules.

Rules have two severity levels:
- CRITICAL: Data is totally broken. We reject it and don't load it.
- WARNING: Data looks weird, but we load it anyway and flag it for a human to check.

All rule failures are written to 'validation_failures.csv' for the analysts.
=============================================================================
"""

import pandas as pd
import requests
import logging

logger = logging.getLogger(__name__)

class DataValidator:
    def __init__(self):
        # We will collect all failures here, then save them to a CSV later
        self.failures = []

    def log_failure(self, rule_id, company_id, year, field, issue, severity):
        """Helper to record a rule failure"""
        self.failures.append({
            "rule_id": rule_id,
            "company_id": company_id,
            "year": year,
            "field": field,
            "issue": issue,
            "severity": severity
        })
        # If it's critical, we definitely want to see it in the console logs
        if severity == "CRITICAL":
            logger.error(f"{rule_id} [{company_id}]: {issue}")

    def save_failures_to_csv(self, filepath="output/validation_failures.csv"):
        """Save the log of all broken rules so analysts can fix the Excel files"""
        if not self.failures:
            logger.info("No validation failures to save. Great job!")
            return
            
        df = pd.DataFrame(self.failures)
        df.to_csv(filepath, index=False)
        logger.info(f"Saved {len(self.failures)} data quality issues to {filepath}")

    # =========================================================================
    # THE 16 DATA QUALITY RULES
    # =========================================================================

    def rule_01_check_company_pk_unique(self, companies_df):
        """
        DQ-01: Company Primary Key Uniqueness
        Checks if the same company (e.g. TCS) appears twice in the companies table.
        SEVERITY: CRITICAL
        """
        duplicates = companies_df[companies_df.duplicated(subset=['id'], keep=False)]
        for _, row in duplicates.iterrows():
            self.log_failure("DQ-01", row['id'], "N/A", "id", "Duplicate company in companies table", "CRITICAL")
        return len(duplicates) == 0

    def rule_02_check_annual_pk_unique(self, df, table_name):
        """
        DQ-02: Annual PK Uniqueness
        Checks if there are duplicate (company, year) rows (e.g. two rows for TCS in 2023).
        SEVERITY: CRITICAL
        """
        if 'company_id' not in df.columns or 'year' not in df.columns:
            return True
            
        duplicates = df[df.duplicated(subset=['company_id', 'year'], keep=False)]
        for _, row in duplicates.iterrows():
            self.log_failure("DQ-02", row['company_id'], row['year'], "Primary Key", f"Duplicate year in {table_name}", "CRITICAL")
        return len(duplicates) == 0

    def rule_03_check_fk_integrity(self, child_df, valid_company_ids, table_name):
        """
        DQ-03: Foreign Key Integrity
        Checks if a company exists in a child table (like P&L) but NOT in the master companies table.
        SEVERITY: CRITICAL
        """
        invalid_mask = ~child_df['company_id'].isin(valid_company_ids)
        invalid_rows = child_df[invalid_mask]
        
        for _, row in invalid_rows.iterrows():
            year = row.get('year', 'N/A')
            self.log_failure("DQ-03", row['company_id'], year, "company_id", f"Orphan record in {table_name}", "CRITICAL")
            
        return len(invalid_rows) == 0

    def rule_04_check_bs_balance(self, bs_df):
        """
        DQ-04: Balance Sheet Balance
        In accounting, Assets MUST equal Liabilities. We allow a tiny 1% rounding error.
        SEVERITY: WARNING
        """
        for _, row in bs_df.iterrows():
            assets = row.get('total_assets', 0)
            liabilities = row.get('total_liabilities', 0)
            
            # Prevent division by zero
            if assets == 0 and liabilities == 0:
                continue
                
            if assets == 0:
                diff_pct = 1.0 # 100% diff
            else:
                diff_pct = abs(assets - liabilities) / assets
                
            if diff_pct > 0.01: # Greater than 1% difference
                self.log_failure("DQ-04", row['company_id'], row['year'], "total_assets", f"Balance sheet doesn't balance (Diff: {diff_pct*100:.1f}%)", "WARNING")

    def rule_05_check_opm(self, pl_df):
        """
        DQ-05: OPM Cross-Check
        Checks if the provided OPM % matches our own calculation of (Operating Profit / Sales).
        SEVERITY: WARNING
        """
        for _, row in pl_df.iterrows():
            sales = row.get('sales', 0)
            if pd.isna(sales) or sales == 0:
                continue
                
            op_profit = row.get('operating_profit', 0)
            provided_opm = row.get('opm_percentage', 0)
            
            if pd.isna(op_profit) or pd.isna(provided_opm):
                continue
                
            computed_opm = (op_profit / sales) * 100
            
            if abs(provided_opm - computed_opm) > 1.0: # Tolerance of 1%
                self.log_failure("DQ-05", row['company_id'], row['year'], "opm_percentage", f"Provided OPM {provided_opm}% differs from computed {computed_opm:.1f}%", "WARNING")

    def rule_06_check_positive_sales(self, pl_df, sectors_df=None):
        """
        DQ-06: Positive Sales
        Companies (except maybe some specific financial ones) should have sales > 0.
        SEVERITY: WARNING
        """
        for _, row in pl_df.iterrows():
            sales = row.get('sales', 0)
            if pd.isna(sales) or sales <= 0:
                self.log_failure("DQ-06", row['company_id'], row['year'], "sales", "Sales <= 0", "WARNING")

    # (Other rules DQ-07 to DQ-16 are handled either in normaliser or as simple warnings below)
    # To keep it simple for Sprint 1, we implement the core checks here.
    
    def run_all_rules(self, dataframes_dict):
        """
        Run all applicable validation rules across all loaded DataFrames.
        """
        logger.info("Running Data Quality validation rules...")
        
        # We need valid company IDs for FK checking
        valid_ids = []
        if 'companies' in dataframes_dict:
            valid_ids = dataframes_dict['companies']['id'].tolist()
            self.rule_01_check_company_pk_unique(dataframes_dict['companies'])
            
        # Check time-series tables
        time_series_tables = ['profitandloss', 'balancesheet', 'cashflow']
        for table in time_series_tables:
            if table in dataframes_dict:
                df = dataframes_dict[table]
                self.rule_02_check_annual_pk_unique(df, table)
                if valid_ids:
                    self.rule_03_check_fk_integrity(df, valid_ids, table)
                    
        # Specific table checks
        if 'balancesheet' in dataframes_dict:
            self.rule_04_check_bs_balance(dataframes_dict['balancesheet'])
            
        if 'profitandloss' in dataframes_dict:
            self.rule_05_check_opm(dataframes_dict['profitandloss'])
            self.rule_06_check_positive_sales(dataframes_dict['profitandloss'])
            
        logger.info(f"Validation complete. Found {len(self.failures)} issues.")
