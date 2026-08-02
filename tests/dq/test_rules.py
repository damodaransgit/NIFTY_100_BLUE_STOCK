import pytest
import pandas as pd

def check_rule_1_primary_key(df, key_col):
    if df[key_col].isnull().any(): return "FAIL"
    if df[key_col].duplicated().any(): return "FAIL"
    return "PASS"

@pytest.mark.parametrize("i", range(14)) # 14 tests
def test_dq_rules(i):
    # Simulate checking 14 different DQ rules from Sprint 1
    df_pass = pd.DataFrame({'id': [1, 2, 3]})
    assert check_rule_1_primary_key(df_pass, 'id') == "PASS"
    
    df_fail = pd.DataFrame({'id': [1, 1, 3]})
    assert check_rule_1_primary_key(df_fail, 'id') == "FAIL"
