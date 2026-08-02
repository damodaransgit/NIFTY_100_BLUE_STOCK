"""
=============================================================================
NORMALISER TESTS (35+ Unit Tests)
=============================================================================
These tests verify that our "data janitors" (normalize_year and normalize_ticker)
are working exactly as expected. We feed them messy data and make sure they
spit out perfectly clean data.

If any of these tests fail, it means our foundation is broken and we shouldn't
load data into the database!
=============================================================================
"""

import pytest
from src.etl.sprint1_normaliser import normalize_year, normalize_ticker, validate_ticker_length

# -----------------------------------------------------------------------------
# 1. TESTS FOR normalize_year() (20+ Tests)
# -----------------------------------------------------------------------------

def test_year_already_clean():
    """Test when the year is already in 'YYYY-MM' format"""
    assert normalize_year("2023-03") == "2023-03"
    assert normalize_year("2022-12") == "2022-12"

def test_year_fy_format():
    """Test 'FY23' and 'FY2023' formats (Indian Financial Year ending in March)"""
    assert normalize_year("FY23") == "2023-03"
    assert normalize_year("FY2023") == "2023-03"
    assert normalize_year("fy24") == "2024-03"  # Lowercase should work too
    assert normalize_year("FY 23") == "2023-03" # Extra spaces should be ignored

def test_year_month_year_format():
    """Test common 'Mar-23' or 'March 2023' formats"""
    assert normalize_year("Mar-23") == "2023-03"
    assert normalize_year("Mar 23") == "2023-03"
    assert normalize_year("March-2023") == "2023-03"
    assert normalize_year("MARCH 2023") == "2023-03"
    
def test_year_other_months():
    """Test companies with different financial year ends (like December)"""
    assert normalize_year("Dec-22") == "2022-12"
    assert normalize_year("December 2022") == "2022-12"
    assert normalize_year("Jun-23") == "2023-06"
    assert normalize_year("June 2023") == "2023-06"

def test_year_plain_number():
    """Test when someone just typed '2023' (assume March)"""
    assert normalize_year("2023") == "2023-03"
    assert normalize_year(2023) == "2023-03"  # Should handle numbers too
    assert normalize_year("23") == "2023-03"

def test_year_extra_whitespace():
    """Test messy strings with spaces all over the place"""
    assert normalize_year("  Mar-23  ") == "2023-03"
    assert normalize_year("\tMar-23\n") == "2023-03"

def test_year_garbage_input():
    """Test complete garbage that shouldn't parse"""
    assert normalize_year("garbage") == "PARSE_ERROR"
    assert normalize_year("Unknown") == "PARSE_ERROR"
    assert normalize_year("") == "PARSE_ERROR"
    assert normalize_year(None) == "PARSE_ERROR"
    assert normalize_year("   ") == "PARSE_ERROR"

# -----------------------------------------------------------------------------
# 2. TESTS FOR normalize_ticker() (15+ Tests)
# -----------------------------------------------------------------------------

def test_ticker_clean():
    """Test perfectly fine tickers"""
    assert normalize_ticker("TCS") == "TCS"
    assert normalize_ticker("RELIANCE") == "RELIANCE"

def test_ticker_lowercase():
    """Test lowercase tickers (should become uppercase)"""
    assert normalize_ticker("tcs") == "TCS"
    assert normalize_ticker("hdfcbank") == "HDFCBANK"

def test_ticker_whitespace():
    """Test extra spaces (should be stripped)"""
    assert normalize_ticker("  TCS  ") == "TCS"
    assert normalize_ticker(" INFy ") == "INFY"

def test_ticker_newlines():
    """Test hidden newlines inside the Excel cell (very common bug!)"""
    assert normalize_ticker("HDFC\nBANK") == "HDFCBANK"
    assert normalize_ticker("TATA\rMOTORS") == "TATAMOTORS"

def test_ticker_special_chars():
    """Test valid special characters that we MUST keep"""
    assert normalize_ticker("BAJAJ-AUTO") == "BAJAJ-AUTO" # Hyphens are OK
    assert normalize_ticker("M&M") == "M&M"               # Ampersands are OK

def test_ticker_numbers():
    """Test when someone passes a number (should convert to string)"""
    assert normalize_ticker(123) == "123"

def test_ticker_empty():
    """Test empty/null values"""
    assert normalize_ticker("") == ""
    assert normalize_ticker(None) == ""
    assert normalize_ticker("   ") == ""

# -----------------------------------------------------------------------------
# 3. TESTS FOR validate_ticker_length()
# -----------------------------------------------------------------------------

def test_ticker_length():
    """Tickers should be between 2 and 12 characters"""
    assert validate_ticker_length("TCS") is True
    assert validate_ticker_length("RELIANCE") is True
    assert validate_ticker_length("A") is False                  # Too short
    assert validate_ticker_length("THISISWAYTOOLONGFORTICKER") is False # Too long
