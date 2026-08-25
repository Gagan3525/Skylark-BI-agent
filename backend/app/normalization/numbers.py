import re
from typing import Optional, Tuple

def parse_number(val: any) -> Optional[float]:
    """
    Safely converts input into float.
    Handles None, empty string, whitespace, currency symbols ($, ₹), commas, 'N/A', '-', 'null'.
    Returns None if value is unparseable or missing.
    """
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    
    s = str(val).strip()
    if not s or s.lower() in ("n/a", "na", "-", "null", "none", "nan", "nil", ""):
        return None

    # Remove currency symbols $, ₹, commas, and trailing non-numeric characters if any
    cleaned = re.sub(r"[^\d.-]", "", s.replace(",", ""))
    if not cleaned or cleaned == "-":
        return None

    try:
        return float(cleaned)
    except ValueError:
        return None

def parse_probability(val: any) -> Tuple[Optional[float], bool]:
    """
    Parses closure probability. Returns (float_value_0_to_100, is_inferred).
    Categorical mappings:
    - High -> 80% (0.80)
    - Medium -> 50% (0.50)
    - Low -> 20% (0.20)
    Percentages / raw decimals:
    - 0.5 -> 50%
    - 50% -> 50%
    - 50 -> 50%
    """
    if val is None:
        return None, False
    
    s = str(val).strip().lower()
    if not s or s in ("n/a", "na", "-", "null", "none", ""):
        return None, False

    if "high" in s:
        return 80.0, True
    elif "med" in s:
        return 50.0, True
    elif "low" in s:
        return 20.0, True

    num = parse_number(s)
    if num is not None:
        if num <= 1.0 and num > 0:
            return num * 100.0, False
        return num, False

    return None, False
