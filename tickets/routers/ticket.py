import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select

from database import SessionDep
from models import Seat, Ticket, TicketStatus
from schemas.ticket import TicketBuy, TicketResponse

# Ticket router: handles buying, cancelling and validating tickets
router = APIRouter()


@router.get(
    "",
    response_model=List[TicketResponse],
    description="List tickets, optionally filtered by user or event",
)
def list_tickets(
    session: SessionDep,
    user_id: Optional[uuid.UUID] = None,
    event_id: Optional[uuid.UUID] = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
):
    query = select(Ticket).offset(offset).limit(limit)
    if user_id:
        query = query.where(Ticket.user_id == user_id)
    if event_id:
        query = query.where(Ticket.event_id == event_id)
    return session.exec(query).all()


@router.get(
    "/{ticket_id}",
    response_model=TicketResponse,
    description="Get a ticket by ID",
)
def get_ticket(ticket_id: uuid.UUID, session: SessionDep):
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


# TODO: implement payment here
@router.post(
    "/buy",
    response_model=TicketResponse,
    status_code=201,
    description="Buy a ticket for an event",
)
def buy_ticket(body: TicketBuy, session: SessionDep):
    # Vérifier que le siège est libre (si numéroté)
    if body.seat_id:
        seat = session.get(Seat, body.seat_id)
        if not seat:
            raise HTTPException(status_code=404, detail="Seat not found")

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
        **body.model_dump(),
        status=TicketStatus.PURCHASED,
        purchased_at=datetime.now(timezone.utc),
    )
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    return ticket


@router.post(
    "/{ticket_id}/cancel",
    response_model=TicketResponse,
    description="Cancel a ticket",
)
def cancel_ticket(ticket_id: uuid.UUID, session: SessionDep):
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.status == TicketStatus.CANCELLED:
        raise HTTPException(status_code=409, detail="Ticket is already cancelled")
    if ticket.status == TicketStatus.USED:
        raise HTTPException(status_code=409, detail="Cannot cancel a used ticket")

    ticket.status = TicketStatus.CANCELLED
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    return ticket


@router.post(
    "/{ticket_id}/use",
    response_model=TicketResponse,
    description="Mark a ticket as used (scan at entrance)",
)
def use_ticket(ticket_id: uuid.UUID, session: SessionDep):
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
