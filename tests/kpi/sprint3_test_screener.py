"""
=============================================================================
UNIT TESTS FOR SCREENER & PEER ENGINE (Sprint 3)
=============================================================================
Verifies filtering logic and percentile ranking math.
=============================================================================
"""

import pytest
import pandas as pd
from src.screener.sprint3_engine import apply_filters, calculate_composite_score
from src.analytics.sprint3_peer import compute_percentiles

def test_screener_filters_quality_compounder():
    # Setup dummy data
    data = {
        'company_id': [1, 2, 3],
        'broad_sector': ['IT', 'Financials', 'FMCG'],
        'return_on_equity_pct': [20.0, 10.0, 30.0],
        'debt_to_equity': [0.5, 5.0, 1.5], # 1 passes D/E, 2 passes because Financials, 3 fails D/E
        'free_cash_flow_cr': [100, 500, -50],
        'revenue_cagr_5yr': [15.0, 20.0, 12.0]
    }
    df = pd.DataFrame(data)
    de_df = pd.DataFrame()
    
    filters = {
        'return_on_equity_pct_min': 15.0,
        'debt_to_equity_max': 1.0,
        'free_cash_flow_cr_min': 0.1,
        'revenue_cagr_5yr_min': 10.0
    }
    
    result = apply_filters(df, filters, de_df)
    
    # Company 1: Passes all (ROE=20, D/E=0.5, FCF=100, CAGR=15)
    # Company 2: Fails ROE (10 < 15)
    # Company 3: Fails D/E (1.5 > 1.0) and fails FCF (-50 < 0.1)
    
    assert len(result) == 1
    assert result.iloc[0]['company_id'] == 1

def test_peer_percentiles_inverted_debt():
    # Setup dummy data
    data = {
        'company_id': [1, 2, 3],
        'peer_group_name': ['Banks', 'Banks', 'Banks'],
        'debt_to_equity': [5.0, 2.0, 8.0], # Lower is better: 2.0 should be best, 8.0 worst
        'return_on_equity_pct': [10, 10, 10], # dummy
        'year': [2023, 2023, 2023]
    }
    df = pd.DataFrame(data)
    
    percentiles, _ = compute_percentiles(df)
    
    de_ranks = percentiles[percentiles['metric'] == 'debt_to_equity'].set_index('company_id')['percentile_rank']
    
    # 2.0 is rank 1 (lowest). Since we do 1 - pct, it gets highest percentile
    # Wait, pandas rank pct: 2.0 is 0.33, 5.0 is 0.67, 8.0 is 1.0
    # Inverted: 1 - 0.33 = 0.67 (66.7%), 1 - 0.67 = 0.33 (33.3%), 1 - 1.0 = 0.0%
    assert de_ranks[2] > de_ranks[1]
    assert de_ranks[1] > de_ranks[3]
