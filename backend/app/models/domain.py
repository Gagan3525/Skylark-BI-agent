from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class Deal(BaseModel):
    id: str
    deal_name: str
    owner: str = ""
    client: str = ""
    status: str = "Unknown"
    normalized_status: str = "Unknown"  # Won, Lost, Open
    close_date: Optional[datetime] = None
    tentative_close_date: Optional[datetime] = None
    probability: Optional[float] = None  # 0 to 100
    is_probability_inferred: bool = False
    value: Optional[float] = None
    stage: str = "Unknown"
    product: str = "Unknown"
    sector: str = "Unknown"
    created_date: Optional[datetime] = None
    raw_data: Dict[str, Any] = Field(default_factory=dict)

class WorkOrder(BaseModel):
    id: str
    deal_name: str = ""
    customer: str = ""
    serial_no: str = ""
    nature_of_work: str = ""
    execution_status: str = "Unknown"
    normalized_execution_status: str = "Unknown"  # Completed, Ongoing, Not Started
    data_delivery_date: Optional[datetime] = None
    po_loi_date: Optional[datetime] = None
    document_type: str = ""
    probable_start_date: Optional[datetime] = None
    probable_end_date: Optional[datetime] = None
    owner: str = ""
    sector: str = "Unknown"
    type_of_work: str = ""
    software_platform: str = ""
    last_invoice_date: Optional[datetime] = None
    latest_invoice_no: str = ""
    amount_excl_gst: Optional[float] = None
    amount_incl_gst: Optional[float] = None
    billed_value_excl_gst: Optional[float] = None
    billed_value_incl_gst: Optional[float] = None
    collected_amount: Optional[float] = None
    to_be_billed_excl_gst: Optional[float] = None
    to_be_billed_incl_gst: Optional[float] = None
    receivable: Optional[float] = None
    ar_priority: str = ""
    invoice_status: str = ""
    billing_status: str = ""
    normalized_billing_status: str = "Unknown"
    collection_status: str = ""
    normalized_collection_status: str = "Unknown"
    collection_date: Optional[datetime] = None
    raw_data: Dict[str, Any] = Field(default_factory=dict)

class DataQualityMetrics(BaseModel):
    total_records: int = 0
    missing_value_count: int = 0
    usable_value_count: int = 0
    usable_percentage: float = 0.0
    missing_critical_dates_count: int = 0
    invalid_dates_count: int = 0
    duplicate_identifiers_count: int = 0
    notes: List[str] = Field(default_factory=list)

class DataQualityReport(BaseModel):
    deals_quality: DataQualityMetrics
    work_orders_quality: DataQualityMetrics
    overall_caveats: List[str] = Field(default_factory=list)
