import uuid
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class ZoneCreate(BaseModel):
    venue_id: uuid.UUID
    name: str
    price_category: str
    price: Decimal


class ZoneUpdate(BaseModel):
    name: Optional[str] = None
    price_category: Optional[str] = None
    price: Optional[Decimal] = None


class ZoneResponse(BaseModel):
    id: uuid.UUID
    venue_id: uuid.UUID
    name: str
    price_category: str
    price: Decimal

    model_config = {"from_attributes": True}
