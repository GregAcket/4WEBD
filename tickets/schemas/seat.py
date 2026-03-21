import uuid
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

    model_config = {"from_attributes": True}