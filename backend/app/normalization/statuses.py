from typing import Optional

def normalize_text(val: any) -> str:
    """Cleans text field: strips whitespace, returns standard empty or string."""
    if val is None:
        return ""
    s = str(val).strip()
    if s.lower() in ("n/a", "na", "-", "null", "none", "nan", ""):
        return ""
    return s

def normalize_deal_status(val: any) -> str:
    """
    Normalizes deal status to canonical values:
    'Won', 'Lost', 'Open', 'Dead', 'Cancelled'
    """
    text = normalize_text(val).lower()
    if not text:
        return "Unknown"
    
    if any(k in text for k in ["won", "closed won", "signed", "awarded"]):
        return "Won"
    if any(k in text for k in ["lost", "closed lost", "dead", "dropped", "cancelled"]):
        return "Lost"
    if any(k in text for k in ["open", "in progress", "pipeline", "active", "negotiation", "proposal"]):
        return "Open"
    
    return normalize_text(val)

def normalize_execution_status(val: any) -> str:
    """
    Normalizes execution status:
    'Completed', 'Ongoing', 'Not Started', 'On Hold', 'Cancelled'
    """
    text = normalize_text(val).lower()
    if not text:
        return "Unknown"
    
    if "complete" in text or "delivered" in text or "done" in text:
        return "Completed"
    if "ongoing" in text or "in progress" in text or "executing" in text or "wip" in text:
        return "Ongoing"
    if "not started" in text or "pending" in text or "planned" in text:
        return "Not Started"
    if "hold" in text or "pause" in text:
        return "On Hold"
    if "cancel" in text or "drop" in text:
        return "Cancelled"
    
    return normalize_text(val)

def normalize_billing_status(val: any) -> str:
    """
    Normalizes billing status:
    'Billed', 'Partial Billed', 'Unbilled', 'Update Required'
    """
    text = normalize_text(val).lower()
    if not text:
        return "Unknown"
    
    if "billed" in text and "part" not in text and "un" not in text:
        return "Billed"
    if "part" in text:
        return "Partial Billed"
    if "unbill" in text or "not bill" in text or "to be bill" in text:
        return "Unbilled"
    if "update" in text or "pending" in text:
        return "Update Required"
    
    return normalize_text(val)

def normalize_collection_status(val: any) -> str:
    """
    Normalizes collection status:
    'Collected', 'Partially Collected', 'Overdue', 'Uncollected', 'Pending'
    """
    text = normalize_text(val).lower()
    if not text:
        return "Unknown"
    
    if "collect" in text and "part" not in text and "un" not in text:
        return "Collected"
    if "part" in text:
        return "Partially Collected"
    if "overdue" in text or "delay" in text:
        return "Overdue"
    if "uncollect" in text or "pending" in text:
        return "Uncollected"
    
    return normalize_text(val)
