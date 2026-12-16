
from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import datetime
from typing import Optional


class CustomerCreate(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None


class CustomerResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
