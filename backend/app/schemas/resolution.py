
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, Literal


class ResolutionCreate(BaseModel):
    resolution_text: str
    resolution_status: Literal[
        "resolved",
        "rejected",
        "escalated"
    ]
    resolved_by: Optional[str] = None


class ResolutionResponse(BaseModel):
    id: int
    ticket_id: int
    resolution_text: str
    resolution_status: str
    resolved_by: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
