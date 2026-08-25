from datetime import datetime, date
from typing import Optional

def parse_date(val: any) -> Optional[datetime]:
    """
    Parses datetime or string into standard UTC/Naive datetime.
    Supports ISO formats, YYYY-MM-DD, DD/MM/YYYY, DD-MM-YYYY, YYYY/MM/DD, etc.
    """
    if val is None:
        return None
    if isinstance(val, datetime):
        return val
    if isinstance(val, date):
        return datetime(val.year, val.month, val.day)
    
    s = str(val).strip()
    if not s or s.lower() in ("n/a", "na", "-", "null", "none", ""):
        return None

    # Handle Monday date column dictionary structure if passed: {"date": "2025-09-27"}
    if isinstance(val, dict) and "date" in val:
        s = str(val["date"]).strip()

    formats = [
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%m/%d/%Y",
        "%Y/%m/%d",
        "%d %b %Y",
        "%d %B %Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass

    # Try ISO fromisoformat
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        pass

    return None

def get_quarter(dt: datetime) -> str:
    """Returns Q1, Q2, Q3, or Q4 along with Year, e.g., '2025-Q3'."""
    quarter = (dt.month - 1) // 3 + 1
    return f"{dt.year}-Q{quarter}"

def is_date_in_quarter(dt: Optional[datetime], year: int, quarter: int) -> bool:
    """Checks if dt falls in specified year and quarter (1..4)."""
    if not dt:
        return False
    dt_q = (dt.month - 1) // 3 + 1
    return dt.year == year and dt_q == quarter
