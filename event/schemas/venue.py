import uuid
from typing import Optional

from pydantic import BaseModel, field_validator


class VenueCreate(BaseModel):
    name: str
    total_capacity: int

    @field_validator("total_capacity")
    @classmethod
    def capacity_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("total_capacity must be greater than 0")
        return v


class VenueUpdate(BaseModel):
    name: Optional[str] = None
    total_capacity: Optional[int] = None

    @field_validator("total_capacity")
    @classmethod
    def capacity_positive(cls, v: Optional[int]) -> Optional[int]:
        if v is not None and v <= 0:
            raise ValueError("total_capacity must be greater than 0")
        return v


class VenueResponse(BaseModel):
    id: uuid.UUID
    name: str
    total_capacity: int

    model_config = {"from_attributes": True}
