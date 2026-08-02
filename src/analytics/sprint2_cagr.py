"""
=============================================================================
CAGR ENGINE (Sprint 2)
=============================================================================
Calculates Compounded Annual Growth Rate (CAGR).
Formula: ((End Value / Start Value) ^ (1 / Number of Years)) - 1

CAGR is tricky because math breaks when numbers are negative.
This engine handles all 6 edge cases:
1. Positive + Positive -> Normal CAGR
2. Positive to Negative -> DECLINE_TO_LOSS (Returns None)
3. Negative to Positive -> TURNAROUND (Returns None)
4. Negative to Negative -> BOTH_NEGATIVE (Returns None)
5. Zero Base -> ZERO_BASE (Returns None, can't divide by zero)
6. Insufficient Data -> INSUFFICIENT (Returns None)
=============================================================================
"""

def calc_cagr(start_value: float, end_value: float, years: int) -> tuple:
    """
    Computes CAGR and returns a tuple: (cagr_percentage, flag)
    
    Args:
        start_value: Value at the beginning of the period
        end_value: Value at the end of the period
        years: Number of years between start and end (e.g., 5)
        
    Returns:
        (cagr_value, "FLAG_NAME")
    """
    # Edge Case 6: Insufficient years
    if years is None or years <= 0:
        return (None, "INSUFFICIENT")
        
    # Handle missing data
    if start_value is None or end_value is None:
        return (None, "INSUFFICIENT")
        
    # Edge Case 5: Start value is exactly zero
    if start_value == 0:
        return (None, "ZERO_BASE")
        
    # Edge Case 2: Profitable to Loss-making
    if start_value > 0 and end_value < 0:
        return (None, "DECLINE_TO_LOSS")
        
    # Edge Case 3: Loss-making to Profitable
    if start_value < 0 and end_value > 0:
        return (None, "TURNAROUND")
        
    # Edge Case 4: Loss-making to Loss-making
    if start_value < 0 and end_value < 0:
        return (None, "BOTH_NEGATIVE")
        
    # Normal Case: Positive to Positive (or Zero end value)
    try:
        ratio = end_value / start_value
        cagr = (ratio ** (1 / years)) - 1
        return (cagr * 100, "NORMAL")
    except Exception:
        # Just in case of any weird math overflow
        return (None, "MATH_ERROR")
