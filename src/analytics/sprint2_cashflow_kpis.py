"""
=============================================================================
CASH FLOW KPIs & CAPITAL ALLOCATION (Sprint 2)
=============================================================================
This module analyses how a company uses its hard cash.
Profit is an opinion, but cash is a fact!

We compute Free Cash Flow, CapEx Intensity, and most importantly, we 
classify the company into 1 of 8 Capital Allocation Patterns based on 
the signs (+ or -) of their CFO, CFI, and CFF.
=============================================================================
"""

def calc_free_cash_flow(cfo: float, cfi: float) -> float:
    """
    Free Cash Flow (FCF): Cash generated from operations + cash used in investing (which is usually negative).
    Returns a float (negative is allowed and common).
    """
    return (cfo or 0) + (cfi or 0)


def calc_cfo_quality_score(avg_cfo: float, avg_pat: float) -> tuple:
    """
    CFO Quality Score: Do their accounting profits actually translate to cash?
    Uses 5-year averages.
    Returns: (score_value, label)
    """
    if avg_pat is None or avg_pat == 0:
        return (None, "Invalid PAT")
        
    score = avg_cfo / avg_pat
    
    if score > 1.0:
        label = "High Quality"
    elif score >= 0.5:
        label = "Moderate"
    else:
        label = "Accrual Risk"
        
    return (score, label)


def calc_capex_intensity(cfi: float, sales: float) -> tuple:
    """
    CapEx Intensity: How much of their revenue are they reinvesting into assets?
    Returns: (intensity_percentage, label)
    """
    if sales is None or sales <= 0:
        return (None, "Invalid Sales")
        
    # We use abs(cfi) because investing cash flow is usually negative when buying assets
    intensity = (abs(cfi or 0) / sales) * 100
    
    if intensity < 3:
        label = "Asset Light"
    elif intensity <= 8:
        label = "Moderate"
    else:
        label = "Capital Intensive"
        
    return (intensity, label)


def calc_fcf_conversion_rate(fcf: float, op_profit: float) -> float:
    """
    FCF Conversion Rate: What % of operating profit becomes free cash?
    """
    if op_profit is None or op_profit == 0:
        return None
        
    return (fcf / op_profit) * 100


def get_capital_allocation_pattern(cfo: float, cfi: float, cff: float, cfo_quality: str = None) -> str:
    """
    Capital Allocation Classifier.
    Assigns an 8-pattern label based on the sign of CFO, CFI, and CFF.
    """
    # Helper to get the sign (+ or -)
    def sign(val):
        return "+" if (val or 0) > 0 else "-"
        
    pattern = f"({sign(cfo)},{sign(cfi)},{sign(cff)})"
    
    # 8-pattern mapping based on Sprint 2 rules
    if pattern == "(+,-,-)":
        if cfo_quality == "High Quality":
            return "Shareholder Returns"
        else:
            return "Reinvestor"
    elif pattern == "(+,+,-)":
        return "Liquidating Assets"
    elif pattern == "(-,+,+)":
        return "Distress Signal"
    elif pattern == "(-,-,+)":
        return "Growth Funded by Debt"
    elif pattern == "(+,+,+)":
        return "Cash Accumulator"
    elif pattern == "(-,-,-)":
        return "Pre-Revenue / Burn"
    elif pattern == "(+,-,+)":
        return "Mixed"
    else:
        return "Unknown"
