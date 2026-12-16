
from pydantic import BaseModel, ConfigDict, Field
from decimal import Decimal
from typing import Optional


class ProductCreate(BaseModel):
    sku: str
    name: str
    description: Optional[str] = None
    price: Decimal = Field(gt=0)


class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    description: Optional[str]
    price: Decimal
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
