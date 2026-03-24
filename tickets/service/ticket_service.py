import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException
from sqlmodel import Session, select

from models import Seat, Ticket, TicketStatus, Zone
from schemas.ticket import TicketBuy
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


def buy_ticket(session: Session, body: TicketBuy) -> Ticket:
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

    try:
        # TODO: to be moved to the user service, and get customer_id from token
        customer = stripe_service.create_customer(
            name=body.customer_name,
            address=body.billing_address.model_dump(),
            preferred_locales=["fr"],
        )
        payment_method = stripe_service.create_payment_method(
            type="card",
            card_token=body.card_token,
        )
        payment_intent = stripe_service.create_payment_intent(
            amount=zone.price,
            customer_id=customer.id,
            payment_method_id=payment_method.id,
            receipt_email=body.customer_email,
        )
    except Exception as e:
        raise HTTPException(status_code=402, detail=f"Payment failed: {e}")

    ticket = Ticket(
        **body.model_dump(
            exclude={"customer_name", "customer_email", "card_token", "billing_address"}
        ),
        cost=zone.price,
        status=TicketStatus.PURCHASED,
        purchased_at=datetime.now(timezone.utc),
        payment_intent_id=payment_intent.id,
    )
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    return ticket


def cancel_ticket(session: Session, ticket_id: uuid.UUID) -> Ticket:
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.status == TicketStatus.CANCELLED:
        raise HTTPException(status_code=409, detail="Ticket is already cancelled")
    if ticket.status == TicketStatus.USED:
        raise HTTPException(status_code=409, detail="Cannot cancel a used ticket")

    try:
        payment_intent_id = ticket.payment_intent_id
        stripe_service.refund_payment(payment_intent_id)
    except Exception as e:
        raise HTTPException(status_code=402, detail=f"Refund failed: {e}")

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
