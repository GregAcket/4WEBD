import uuid
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import UniqueConstraint
from sqlmodel import SQLModel, Field


class EventStatus(str, PyEnum):
    DRAFT = "draft"
    PUBLISHED = "published"
    CANCELLED = "cancelled"
    SOLD_OUT = "sold_out"
    COMPLETED = "completed"


class Venue(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    name: str = Field(max_length=100)
    total_capacity: int = Field(gt=0)

    def __repr__(self) -> str:
        return f"<Venue id={self.id} name={self.name} total_capacity={self.total_capacity}>"


class Zone(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    venue_id: uuid.UUID = Field(foreign_key="venue.id", index=True)
    name: str = Field(max_length=100)
    price_category: str = Field(max_length=50)
    price: Decimal = Field(max_digits=10, decimal_places=2, gt=0)

    def __repr__(self) -> str:
        return f"<Zone id={self.id} venue_id={self.venue_id} name={self.name} price_category={self.price_category}>"


class Seat(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("zone_id", "label", name="uq_seat_zone_label"),)

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    zone_id: uuid.UUID = Field(foreign_key="zone.id", index=True)
    label: str = Field(max_length=10)

    def __repr__(self) -> str:
        return f"<Seat id={self.id} zone_id={self.zone_id} label={self.label}>"


class Event(SQLModel, table=True):
    __tablename__ = "events"  # type: ignore[assignment]

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    slug: str = Field(max_length=255, unique=True, index=True)
    name: str = Field(max_length=255)
    description: Optional[str] = Field(default=None)
    venue_id: uuid.UUID = Field(
        foreign_key="venue.id", index=True
    )  # FK réelle — Venue est dans le même service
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
