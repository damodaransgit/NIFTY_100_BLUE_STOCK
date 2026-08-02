"""
=============================================================================
FINANCIAL RATIOS ENGINE (Sprint 2)
=============================================================================
This module calculates all the basic profitability, leverage, and efficiency
ratios for a company.

Think of these formulas as the "health check-up" for a business. We handle
edge cases like:
- What if they have 0 sales? (Return None)
- What if they have 0 debt? (Debt Free)
- What if they have negative equity? (ROE is mathematically invalid -> None)
=============================================================================
"""

def calc_net_profit_margin(net_profit: float, sales: float) -> float:
    """
    Net Profit Margin (NPM): How much profit is left from every ₹100 of sales?
    Returns None if sales is 0 or negative (to avoid division by zero).
    """
    if sales is None or sales <= 0:
        return None
    if net_profit is None:
        return None
        
    return (net_profit / sales) * 100


def calc_operating_profit_margin(op_profit: float, sales: float) -> float:
    """
    Operating Profit Margin (OPM): Profit from core business per ₹100 of sales.
    """
    if sales is None or sales <= 0:
        return None
    if op_profit is None:
        return None
        
    return (op_profit / sales) * 100


def calc_roe(net_profit: float, equity: float, reserves: float) -> float:
    """
    Return on Equity (ROE): How much profit they generate using shareholders' money.
    If equity + reserves <= 0 (negative net worth), ROE is invalid.
    """
    if net_profit is None:
        return None
    
    total_equity = (equity or 0) + (reserves or 0)
    
    # Negative or zero equity means mathematically invalid ROE
    if total_equity <= 0:
        return None
        
    return (net_profit / total_equity) * 100


def calc_roce(ebit: float, equity: float, reserves: float, borrowings: float) -> float:
    """
    Return on Capital Employed (ROCE): Profit generated from ALL capital (equity + debt).
    ebit = operating_profit (roughly)
    """
    if ebit is None:
        return None
        
    capital_employed = (equity or 0) + (reserves or 0) + (borrowings or 0)
    
    if capital_employed <= 0:
        return None
        
    return (ebit / capital_employed) * 100


def calc_roa(net_profit: float, total_assets: float) -> float:
    """
    Return on Assets (ROA): Profit generated per ₹100 of total assets.
    """
    if net_profit is None or total_assets is None or total_assets <= 0:
        return None
        
    return (net_profit / total_assets) * 100


def calc_debt_to_equity(borrowings: float, equity: float, reserves: float) -> float:
    """
    Debt to Equity (D/E): How much debt they have compared to shareholders' money.
    Returns 0 if borrowings is 0 (Debt Free).
    Returns None if equity is negative.
    """
    if borrowings is None or borrowings == 0:
        return 0.0
        
    total_equity = (equity or 0) + (reserves or 0)
    
    if total_equity <= 0:
        return None
        
    return borrowings / total_equity


def calc_interest_coverage(op_profit: float, other_income: float, interest: float) -> tuple:
    """
    Interest Coverage Ratio (ICR): How easily can they pay their interest?
    Returns a tuple: (icr_value, icr_label, icr_warning)
    """
    ebit = (op_profit or 0) + (other_income or 0)
    
    # If they pay zero interest, they are debt free
    if interest is None or interest <= 0:
        return (None, "Debt Free", False)
        
    icr = ebit / interest
    warning = True if icr < 1.5 else False
    
    return (icr, "Normal", warning)


def calc_net_debt(borrowings: float, investments: float) -> float:
    """
    Net Debt: Total debt minus liquid investments.
    (We use investments as a proxy for liquid assets based on Sprint 2 rules).
    """
    return (borrowings or 0) - (investments or 0)


def calc_asset_turnover(sales: float, total_assets: float) -> float:
    """
    Asset Turnover: How efficiently do they use assets to generate sales?
    """
    if sales is None or total_assets is None or total_assets <= 0:
        return None
        
    return sales / total_assets
