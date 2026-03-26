import uuid
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class SeatCreate(BaseModel):
    zone_id: uuid.UUID
    label: str


class SeatUpdate(BaseModel):
    label: Optional[str] = None


class SeatResponse(BaseModel):
    id: uuid.UUID
    zone_id: uuid.UUID
    label: str
    # Zone info embedded — consumed by the tickets service to get price
    price: Decimal
    zone_name: str

    model_config = {"from_attributes": True}
