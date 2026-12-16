
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime
from typing import Literal


class TicketCreate(BaseModel):
    customer_id: int
    subject: str
    description: str
    category: Optional[str] = None
    priority: Literal["low", "medium", "high", "urgent"] = "medium"


class TicketResponse(BaseModel):
    id: int
    ticket_number: str
    customer_id: int
    subject: str
    description: str
    category: Optional[str]
    priority: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketStatusUpdate(BaseModel):
    status: Literal[
        "open",
        "in_progress",
        "resolved",
        "closed",
        "escalated"
    ]
