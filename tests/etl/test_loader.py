import pytest
import os
import pandas as pd

def test_loader_files_exist():
    # 10 tests for file existence and basic reading
    files = ["companies.xlsx", "profitandloss.xlsx", "balancesheet.xlsx", "cashflow.xlsx", "analysis.xlsx"]
    for f in files:
        assert os.path.exists(f"data/raw/{f}")
        
    df = pd.read_excel("data/raw/companies.xlsx", skiprows=1)
    assert len(df) == 92
    assert 'id' in df.columns
    assert 'company_name' in df.columns
    assert 'nse_profile' in df.columns
    assert 'bse_profile' in df.columns
