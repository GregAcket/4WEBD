import uuid
from typing import List, Optional

from fastapi import APIRouter, Query

from database import SessionDep
from schemas.ticket import TicketBuy, TicketResponse
from service import ticket_service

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
    return ticket_service.list_tickets(session, user_id, event_id, offset, limit)


@router.get(
    "/{ticket_id}",
    response_model=TicketResponse,
    description="Get a ticket by ID",
)
def get_ticket(ticket_id: uuid.UUID, session: SessionDep):
    return ticket_service.get_ticket(session, ticket_id)


@router.post(
    "/buy",
    response_model=TicketResponse,
    status_code=201,
    description="Buy a ticket for an event",
)
def buy_ticket(body: TicketBuy, session: SessionDep):
    return ticket_service.buy_ticket(session, body)


@router.post(
    "/{ticket_id}/cancel",
    response_model=TicketResponse,
    description="Cancel a ticket",
)
def cancel_ticket(ticket_id: uuid.UUID, session: SessionDep):
    return ticket_service.cancel_ticket(session, ticket_id)


@router.post(
    "/{ticket_id}/use",
    response_model=TicketResponse,
    description="Mark a ticket as used (scan at entrance)",
)
def use_ticket(ticket_id: uuid.UUID, session: SessionDep):
    return ticket_service.use_ticket(session, ticket_id)
