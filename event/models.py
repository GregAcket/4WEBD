import uuid
from datetime import datetime, timezone
from enum import Enum as PyEnum
from typing import Optional

from sqlmodel import SQLModel, Field


class EventStatus(str, PyEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    CANCELLED = "cancelled"
    SOLD_OUT = "sold_out"
    COMPLETED = "completed"


class Event(SQLModel, table=True):
    __tablename__ = "events"  # type: ignore[assignment]

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    slug: str = Field(max_length=255, unique=True, index=True)
    name: str = Field(max_length=255)
    description: Optional[str] = Field(default=None)
    location: str = Field(max_length=512)
    start_date: datetime
    end_date: datetime
    max_capacity: int = Field(gt=0)
    tickets_sold: int = Field(default=0, ge=0)
    status: EventStatus = Field(default=EventStatus.DRAFT, index=True)
    created_by: uuid.UUID = Field(index=True)  # User ID from the authentication service
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    deleted_at: Optional[datetime] = Field(default=None)

    def __repr__(self) -> str:
        return f"<Event id={self.id} name={self.name!r} status={self.status}>"
