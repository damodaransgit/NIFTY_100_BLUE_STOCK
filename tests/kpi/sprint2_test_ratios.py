"""
=============================================================================
UNIT TESTS FOR RATIO ENGINE (Sprint 2)
=============================================================================
Tests all profitability, leverage, and efficiency ratios.
Specifically checks the edge cases like debt-free companies and negative equity.
=============================================================================
"""

import pytest
from src.analytics.sprint2_ratios import (
    calc_net_profit_margin,
    calc_roe,
    calc_debt_to_equity,
    calc_interest_coverage,
    calc_asset_turnover
)

def test_npm_normal():
    assert calc_net_profit_margin(10, 100) == 10.0

def test_npm_zero_sales():
    assert calc_net_profit_margin(10, 0) is None
    assert calc_net_profit_margin(10, -50) is None

def test_roe_normal():
    # profit = 20, equity = 50, reserves = 50 -> total_equity = 100
    assert calc_roe(20, 50, 50) == 20.0

def test_roe_negative_equity():
    # When equity + reserves <= 0, ROE should be None
    assert calc_roe(10, -50, 10) is None
    assert calc_roe(10, 0, 0) is None

def test_de_normal():
    # borrowings = 50, equity = 100
    assert calc_debt_to_equity(50, 50, 50) == 0.5

def test_de_debt_free():
    # Debt-free companies should return 0.0 (not None)
    assert calc_debt_to_equity(0, 100, 100) == 0.0
    assert calc_debt_to_equity(None, 100, 100) == 0.0

def test_icr_normal():
    # ebit = 100 (op 80 + other 20), interest = 20 -> ICR = 5.0 (No warning)
    icr, label, warning = calc_interest_coverage(80, 20, 20)
    assert icr == 5.0
    assert warning is False

def test_icr_debt_free():
    # interest = 0 -> Debt Free
    icr, label, warning = calc_interest_coverage(100, 0, 0)
    assert icr is None
    assert label == "Debt Free"
    assert warning is False

def test_icr_warning():
    # ebit = 20, interest = 20 -> ICR = 1.0 (Warning: < 1.5)
    icr, label, warning = calc_interest_coverage(20, 0, 20)
    assert icr == 1.0
    assert warning is True

def test_asset_turnover_zero():
    assert calc_asset_turnover(100, 0) is None
