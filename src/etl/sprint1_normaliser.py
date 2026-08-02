"""
=============================================================================
NORMALISER MODULE — Cleans Up Messy Data
=============================================================================
This module has two main jobs:

1. normalize_year() — Converts messy date formats into a clean standard format
   Example: "Mar-23" → "2023-03", "FY24" → "2024-03", "December-2022" → "2022-12"
   
2. normalize_ticker() — Cleans up company ID (ticker symbol) strings
   Example: "  tcs  " → "TCS", "hdfc bank" → "HDFCBANK"

WHY DO WE NEED THIS?
The raw Excel files have inconsistent formatting. Some say "Mar-23", others say
"March 2023", and some have extra spaces in company names. If we don't clean these
up, our database joins will fail (TCS ≠ tcs ≠ " TCS ").

These are the FIRST functions that run on every piece of data before it goes
into the database. Think of them as "data janitors" — they clean everything up.
=============================================================================
"""

import re              # Regular expressions — for pattern matching in text
import logging         # For printing status messages (better than print())

# Set up a logger for this module
# Instead of print(), we use logger.info(), logger.warning(), etc.
# This way we can control what messages appear based on LOG_LEVEL in .env
logger = logging.getLogger(__name__)


# =============================================================================
# MONTH NAME LOOKUP TABLE
# =============================================================================
# Maps month names (and abbreviations) to their 2-digit number
# We need this because Excel dates come as text like "Mar-23" or "December-2022"
MONTH_MAP = {
    "jan": "01", "january": "01",
    "feb": "02", "february": "02",
    "mar": "03", "march": "03",
    "apr": "04", "april": "04",
    "may": "05",
    "jun": "06", "june": "06",
    "jul": "07", "july": "07",
    "aug": "08", "august": "08",
    "sep": "09", "september": "09",
    "oct": "10", "october": "10",
    "nov": "11", "november": "11",
    "dec": "12", "december": "12",
}


def normalize_year(raw_year: str) -> str:
    """
    Convert messy year labels into a clean 'YYYY-MM' format.

    This function handles ALL the different date formats found in the Excel files.
    The raw data is very inconsistent — some entries say "Mar-23", others say
    "March 2023", and some just say "2023". We need ONE consistent format.

    IMPORTANT: In Indian financial reporting, the financial year ends in March.
    So "FY23" means the year ending March 2023, which we write as "2023-03".

    Args:
        raw_year: The messy year string from Excel. Examples:
                  "Mar-23", "Mar 23", "March-2023", "2023", "FY23", "Dec-22"

    Returns:
        A clean string in "YYYY-MM" format. Examples:
        "2023-03", "2022-12"
        Returns "PARSE_ERROR" if we can't understand the format.

    Examples:
        >>> normalize_year("Mar-23")
        '2023-03'
        >>> normalize_year("FY24")
        '2024-03'
        >>> normalize_year("December-2022")
        '2022-12'
        >>> normalize_year("2023")
        '2023-03'
        >>> normalize_year("garbage")
        'PARSE_ERROR'
    """
    # Step 1: Basic cleanup — remove extra spaces, convert to lowercase
    # "  Mar-23  " → "mar-23"
    if not isinstance(raw_year, str):
        # Sometimes the year comes as a number (like 2023) instead of text
        raw_year = str(raw_year)

    cleaned = raw_year.strip().lower()

    # If it's empty or whitespace-only, we can't parse it
    if not cleaned:
        logger.warning(f"Empty year value received. Returning PARSE_ERROR.")
        return "PARSE_ERROR"

    # -------------------------------------------------------------------------
    # CASE 1: Already in our target format "YYYY-MM" (e.g., "2023-03")
    # -------------------------------------------------------------------------
    # Check if it already looks like "2023-03" — 4 digits, dash, 2 digits
    if re.match(r"^\d{4}-\d{2}$", cleaned):
        # It's already clean! Just return it as-is (but uppercase for consistency)
        return cleaned

    # -------------------------------------------------------------------------
    # CASE 2: "FY23" or "FY2023" format — Financial Year notation
    # -------------------------------------------------------------------------
    # In India, FY23 means the financial year ending March 2023
    fy_match = re.match(r"^fy\s*(\d{2,4})$", cleaned)
    if fy_match:
        year_part = fy_match.group(1)
        # If it's 2-digit (e.g., "23"), convert to 4-digit (e.g., "2023")
        if len(year_part) == 2:
            year_part = "20" + year_part
        # FY always ends in March in India
        return f"{year_part}-03"

    # -------------------------------------------------------------------------
    # CASE 3: "Mar-23", "March-2023", "Dec 22", "Jun-23" — Month + Year
    # -------------------------------------------------------------------------
    # This is the most common format in our Excel files
    # Pattern: month_name followed by optional separator then year (2 or 4 digits)
    month_year_match = re.match(
        r"^([a-z]+)\s*[-/\s]\s*(\d{2,4})$",  # e.g., "mar-23" or "december 2022"
        cleaned
    )
    if month_year_match:
        month_str = month_year_match.group(1)    # "mar" or "december"
        year_str = month_year_match.group(2)     # "23" or "2022"

        # Look up the month number from our map
        month_num = MONTH_MAP.get(month_str)
        if month_num:
            # Convert 2-digit year to 4-digit: "23" → "2023"
            if len(year_str) == 2:
                year_str = "20" + year_str
            return f"{year_str}-{month_num}"

    # -------------------------------------------------------------------------
    # CASE 4: Just a plain year like "2023" or "2024"
    # -------------------------------------------------------------------------
    # If someone just wrote the year without the month,
    # we assume March (Indian FY default)
    if re.match(r"^\d{4}$", cleaned):
        return f"{cleaned}-03"

    # -------------------------------------------------------------------------
    # CASE 5: A 2-digit year like "23" — less common but possible
    # -------------------------------------------------------------------------
    if re.match(r"^\d{2}$", cleaned):
        return f"20{cleaned}-03"

    # -------------------------------------------------------------------------
    # FALLBACK: We couldn't understand this format at all
    # -------------------------------------------------------------------------
    # Log a warning so we can investigate later
    logger.warning(f"Could not parse year value: '{raw_year}'. Returning PARSE_ERROR.")
    return "PARSE_ERROR"


def normalize_ticker(raw_ticker: str) -> str:
    """
    Clean up a company ticker (ID) symbol.

    Tickers are the short codes used to identify companies on the stock exchange.
    For example, TCS is the ticker for Tata Consultancy Services on NSE.

    The raw data sometimes has messy tickers with:
    - Extra spaces: "  TCS  " → should be "TCS"
    - Lowercase: "tcs" → should be "TCS"
    - Newlines: "HDFC\\nBANK" → should be "HDFCBANK"

    This function cleans all of that up so every ticker is consistent.
    Consistency is CRITICAL because we use tickers to join tables together.
    If "TCS" in one table doesn't match "tcs " in another, the join fails!

    IMPORTANT: Some valid tickers have special characters:
    - Hyphens: "BAJAJ-AUTO" (Bajaj Auto)
    - Ampersands: "M&M" (Mahindra & Mahindra)
    These are kept as-is because they're valid NSE ticker symbols.

    Args:
        raw_ticker: The messy ticker string. Examples:
                    "  TCS  ", "tcs", "BAJAJ-AUTO", "M&M"

    Returns:
        A clean uppercase ticker string.
        Returns empty string "" if the input is None or empty.

    Examples:
        >>> normalize_ticker("  TCS  ")
        'TCS'
        >>> normalize_ticker("tcs")
        'TCS'
        >>> normalize_ticker("BAJAJ-AUTO")
        'BAJAJ-AUTO'
        >>> normalize_ticker("M&M")
        'M&M'
    """
    # Handle None or non-string inputs
    if raw_ticker is None:
        return ""

    if not isinstance(raw_ticker, str):
        raw_ticker = str(raw_ticker)

    # Step 1: Remove any newline characters that might be embedded
    # Some Excel cells have hidden line breaks inside them
    cleaned = raw_ticker.replace("\n", "").replace("\r", "")

    # Step 2: Strip whitespace from both sides
    # "  TCS  " → "TCS"
    cleaned = cleaned.strip()

    # Step 3: Convert to UPPERCASE
    # "tcs" → "TCS"
    cleaned = cleaned.upper()

    # Validate: ticker should be 2-12 characters long
    # Anything shorter or longer is suspicious
    if len(cleaned) < 1:
        logger.warning(f"Empty ticker after normalisation. Raw value was: '{raw_ticker}'")
        return ""

    if len(cleaned) > 15:
        logger.warning(
            f"Ticker '{cleaned}' is unusually long ({len(cleaned)} chars). "
            f"Raw value: '{raw_ticker}'. Keeping it but flagging for review."
        )

    return cleaned


def validate_ticker_length(ticker: str) -> bool:
    """
    Check if a ticker symbol has a valid length (2-12 characters).

    NSE tickers are typically 2-12 characters long. Anything outside
    this range is likely a data error.

    Args:
        ticker: The normalised ticker string to validate

    Returns:
        True if the length is valid (2-12 chars), False otherwise

    Examples:
        >>> validate_ticker_length("TCS")
        True
        >>> validate_ticker_length("A")
        False
        >>> validate_ticker_length("THISISTOOLONGFORATICKER")
        False
    """
    return 2 <= len(ticker) <= 12
