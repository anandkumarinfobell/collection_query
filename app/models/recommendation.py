from pydantic import BaseModel
from datetime import datetime
from typing import Any, Optional

class GenerationStats(BaseModel):
    """
    Total counts categorized by CPU generation.
    """
    milan: int = 0
    genoa: int = 0
    turin: int = 0
    active_records: int = 0
    requests_per_minute: float = 0.0
    average_record_generation_time: float = 0.0

class StandardResponse(BaseModel):
    """
    Standardized API response wrapper.
    """
    status: str
    data: dict[str, Any]

class ErrorDetail(BaseModel):
    message: str
    details: Optional[dict] = None
    type: str

class ErrorResponse(BaseModel):
    """
    Standardized error response wrapper.
    """
    success: bool = False
    error: ErrorDetail
