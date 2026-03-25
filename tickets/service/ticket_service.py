import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException
from sqlmodel import Session, select

from models import Seat, Ticket, TicketStatus, Zone
from schemas.ticket import TicketBuy
from service.rabbitmq import publish
from service.stripe_service import StripeService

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


def buy_ticket(session: Session, body: TicketBuy, user_id: uuid.UUID) -> Ticket:
    if not body.seat_id:
        raise HTTPException(
            status_code=422,
            detail="A seat_id is required to determine the ticket price",
        )

    seat = session.get(Seat, body.seat_id)
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")

    zone = session.get(Zone, seat.zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")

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
        cost=zone.price,
        status=TicketStatus.PENDING_PAYMENT,
        customer_name=body.customer_name,
        customer_email=body.customer_email,
    )
    session.add(ticket)
    session.commit()
    session.refresh(ticket)

    publish(
        "payment.process",
        {
            "ticket_id": str(ticket.id),
            "customer_name": body.customer_name,
            "customer_email": body.customer_email,
            "card_token": body.card_token,
            "billing_address": body.billing_address.model_dump(),
            "amount": float(zone.price),
            "event_name": body.event_name or str(body.event_id),
            "event_date": body.event_date.isoformat()
            if body.event_date
            else datetime.now(timezone.utc).isoformat(),
            "seat_label": seat.label,
            "zone_name": zone.name,
        },
    )

    return ticket


def cancel_ticket(session: Session, ticket_id: uuid.UUID) -> Ticket:
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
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
                "customer_name": ticket.customer_name,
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
