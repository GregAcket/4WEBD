import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel

from models import TicketStatus


class TicketBuy(BaseModel):
    event_id: uuid.UUID
    seat_id: Optional[uuid.UUID] = None
    customer_email: str
    card_token: str
    event_name: Optional[str] = None
    event_date: Optional[datetime] = None


class TicketResponse(BaseModel):
    id: uuid.UUID
    event_id: uuid.UUID
    user_id: uuid.UUID
    seat_id: Optional[uuid.UUID]
    cost: Decimal
    status: TicketStatus
    created_at: datetime
    purchased_at: Optional[datetime]
    payment_intent_id: Optional[str]

    model_config = {"from_attributes": True}
