import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

import httpx
from fastapi import HTTPException
from sqlmodel import Session, select

from models import Ticket, TicketStatus
from schemas.ticket import TicketBuy
from service.rabbitmq import publish
from service.stripe_service import StripeService

EVENT_SERVICE_URL = os.getenv("EVENT_SERVICE_URL", "http://event:8080")


def _get_event(event_id: uuid.UUID) -> dict:
    try:
        response = httpx.get(f"{EVENT_SERVICE_URL}/events/{event_id}", timeout=5.0)
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Event not found")
        response.raise_for_status()
        return response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Event service unavailable: {e}")


def _get_seat(seat_id: uuid.UUID) -> dict:
    try:
        response = httpx.get(f"{EVENT_SERVICE_URL}/events/seats/{seat_id}", timeout=5.0)
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Seat not found")
        response.raise_for_status()
        return response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Event service unavailable: {e}")


stripe_service = StripeService()


def list_tickets(
    session: Session,
    user_id: Optional[uuid.UUID],
    event_id: Optional[uuid.UUID],
    offset: int,
    limit: int,
) -> list[Ticket]:
    query = select(Ticket).offset(offset).limit(limit)
    if user_id:
        query = query.where(Ticket.user_id == user_id)
    if event_id:
        query = query.where(Ticket.event_id == event_id)
    return list(session.exec(query).all())


def get_ticket(session: Session, ticket_id: uuid.UUID) -> Ticket:
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


def buy_ticket(
    session: Session, body: TicketBuy, user_id: uuid.UUID, stripe_customer_id: str
) -> Ticket:
    event = _get_event(body.event_id)
    if event.get("status") == "cancelled":
        raise HTTPException(status_code=409, detail="Event is cancelled")

    if not body.seat_id:
        raise HTTPException(
            status_code=422,
            detail="A seat_id is required to determine the ticket price",
        )

    seat = _get_seat(body.seat_id)
    cost = Decimal(str(seat["price"]))

    conflict = session.exec(
        select(Ticket).where(
            Ticket.event_id == body.event_id,
            Ticket.seat_id == body.seat_id,
            Ticket.status != TicketStatus.CANCELLED,
        )
    ).first()
    if conflict:
        raise HTTPException(status_code=409, detail="Seat already taken")

    ticket = Ticket(
        event_id=body.event_id,
        user_id=user_id,
        seat_id=body.seat_id,
        cost=cost,
        status=TicketStatus.PENDING_PAYMENT,
        customer_email=body.customer_email,
    )
    session.add(ticket)
    session.commit()
    session.refresh(ticket)

    publish(
        "payment.process",
        {
            "ticket_id": str(ticket.id),
            "stripe_customer_id": stripe_customer_id,
            "customer_email": body.customer_email,
            "customer_name": body.customer_name or body.customer_email,
            "card_token": body.card_token,
            "amount": float(cost),
            "event_name": event.get("name") or str(body.event_id),
            "event_description": event.get("description") or "",
            "event_date": event.get("start_date")
            or datetime.now(timezone.utc).isoformat(),
            "event_location": event.get("location") or "",
            "seat_label": seat.get("label") or str(seat.get("id")),
            "zone_name": seat.get("zone", {}).get("name") or "",
        },
    )

    return ticket


def cancel_ticket(session: Session, ticket_id: uuid.UUID, user_id: uuid.UUID) -> Ticket:
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.user_id != user_id:
        raise HTTPException(
            status_code=403, detail="You can only cancel your own tickets"
        )
    if ticket.status in (TicketStatus.CANCELLED, TicketStatus.CANCELLATION_PENDING):
        raise HTTPException(status_code=409, detail="Ticket is already cancelled")
    if ticket.status == TicketStatus.USED:
        raise HTTPException(status_code=409, detail="Cannot cancel a used ticket")

    if ticket.status == TicketStatus.PURCHASED and ticket.payment_intent_id:
        ticket.status = TicketStatus.CANCELLATION_PENDING
        session.add(ticket)
        session.commit()
        session.refresh(ticket)
        publish(
            "payment.refund",
            {
                "ticket_id": str(ticket.id),
                "payment_intent_id": ticket.payment_intent_id,
                "customer_email": ticket.customer_email,
                "unit_price": float(ticket.cost),
            },
        )
    else:
        # PENDING_PAYMENT or PAYMENT_FAILED : no payment was made, cancel directly
        ticket.status = TicketStatus.CANCELLED
        session.add(ticket)
        session.commit()
        session.refresh(ticket)

    return ticket


def use_ticket(session: Session, ticket_id: uuid.UUID) -> Ticket:
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.status == TicketStatus.CANCELLED:
        raise HTTPException(status_code=409, detail="Ticket is cancelled")
    if ticket.status == TicketStatus.USED:
        raise HTTPException(status_code=409, detail="Ticket already used")

    ticket.status = TicketStatus.USED
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    return ticket
