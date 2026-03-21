import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

from models import EventStatus


class EventCreate(BaseModel):
    slug: str
    name: str
    description: Optional[str] = None
    location: str
    start_date: datetime
    end_date: datetime
    max_capacity: int
    created_by: uuid.UUID

    @field_validator("max_capacity")
    @classmethod
    def max_capacity_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("max_capacity must be greater than 0")
        return v

    @field_validator("end_date")
    @classmethod
    def end_after_start(cls, v: datetime, info: object) -> datetime:
        # info.data may not have start_date if validation failed earlier
        data = getattr(info, "data", {})
        start = data.get("start_date")
        if start and v <= start:
            raise ValueError("end_date must be after start_date")
        return v


class EventUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    max_capacity: Optional[int] = None
    status: Optional[EventStatus] = None


class EventResponse(BaseModel):
    id: uuid.UUID
    slug: str
    name: str
    description: Optional[str]
    location: str
    start_date: datetime
    end_date: datetime
    max_capacity: int
    tickets_sold: int
    available_seats: int
    status: EventStatus
    created_by: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def from_event(cls, event: object) -> "EventResponse":
        from models import Event

        assert isinstance(event, Event)
        return cls(
            **{
                k: getattr(event, k)  # itère sur les champs d'EventResponse
                for k in cls.model_fields
                if k != "available_seats" and hasattr(event, k)
            },
            available_seats=event.max_capacity - event.tickets_sold,
        )
