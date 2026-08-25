from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from app.models.domain import DataQualityReport

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    answer: str
    metrics: Dict[str, Any] = Field(default_factory=dict)
    data_quality: Optional[DataQualityReport] = None
    sources: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    clarification_needed: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    monday_connected: bool
    gemini_configured: bool = True
    openai_configured: bool = False
    llm_configured: bool = True
    deals_count: int = 0
    work_orders_count: int = 0
