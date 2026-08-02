"""
=============================================================================
UNIT TESTS FOR CAGR ENGINE (Sprint 2)
=============================================================================
Verifies all 6 mathematical edge cases for Compound Annual Growth Rate.
=============================================================================
"""

import pytest
from src.analytics.sprint2_cagr import calc_cagr

def test_cagr_normal():
    # 100 to 121 over 2 years = 10%
    cagr, flag = calc_cagr(100, 121, 2)
    assert round(cagr, 1) == 10.0
    assert flag == "NORMAL"

def test_cagr_zero_base():
    cagr, flag = calc_cagr(0, 100, 3)
    assert cagr is None
    assert flag == "ZERO_BASE"

def test_cagr_decline_to_loss():
    cagr, flag = calc_cagr(100, -50, 3)
    assert cagr is None
    assert flag == "DECLINE_TO_LOSS"

def test_cagr_turnaround():
    cagr, flag = calc_cagr(-50, 100, 3)
    assert cagr is None
    assert flag == "TURNAROUND"

def test_cagr_both_negative():
    cagr, flag = calc_cagr(-100, -50, 3)
    assert cagr is None
    assert flag == "BOTH_NEGATIVE"

def test_cagr_insufficient_years():
    cagr, flag = calc_cagr(100, 200, 0)
    assert cagr is None
    assert flag == "INSUFFICIENT"
    
def test_cagr_missing_data():
    cagr, flag = calc_cagr(None, 200, 3)
    assert cagr is None
    assert flag == "INSUFFICIENT"
