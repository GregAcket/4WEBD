from decimal import Decimal
from enum import Enum as PyEnum
from typing import Optional
import uuid
from datetime import datetime, timezone

from sqlalchemy import UniqueConstraint
from sqlmodel import SQLModel, Field


class TicketStatus(str, PyEnum):
    RESERVED = "reserved"
    PENDING_PAYMENT = "pending_payment"
    PURCHASED = "purchased"
    PAYMENT_FAILED = "payment_failed"
    CANCELLATION_PENDING = "cancellation_pending"
    CANCELLED = "cancelled"
    USED = "used"


# venue = salle de concert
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


class Ticket(SQLModel, table=True):
    __table_args__ = (
        UniqueConstraint("event_id", "seat_id", name="uq_ticket_event_seat"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, index=True)
    event_id: uuid.UUID = Field(index=True)
    user_id: uuid.UUID = Field(index=True)
    seat_id: Optional[uuid.UUID] = Field(
        default=None, foreign_key="seat.id", index=True
    )
    cost: Decimal = Field(max_digits=10, decimal_places=2, gt=0)
    status: TicketStatus = Field(default=TicketStatus.RESERVED, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    purchased_at: Optional[datetime] = Field(default=None)
    payment_intent_id: Optional[str] = Field(default=None, index=True)
    customer_name: Optional[str] = Field(default=None)
    customer_email: Optional[str] = Field(default=None)

    def __repr__(self) -> str:
        return f"<Ticket id={self.id} event_id={self.event_id} user_id={self.user_id} status={self.status}>"
