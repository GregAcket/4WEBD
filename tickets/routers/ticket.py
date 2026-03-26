import uuid
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query

from database import SessionDep
from schemas.ticket import TicketBuy, TicketResponse
from service import ticket_service

router = APIRouter()


def get_current_user_id(x_user_id: Annotated[Optional[str], Header()] = None) -> uuid.UUID:
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Missing X-User-Id header")
    try:
        return uuid.UUID(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id header")


def get_stripe_customer_id(x_stripe_customer_id: Annotated[Optional[str], Header()] = None) -> str:
    if not x_stripe_customer_id:
        raise HTTPException(status_code=401, detail="Missing X-Stripe-Customer-Id header")
    return x_stripe_customer_id


CurrentUserDep = Annotated[uuid.UUID, Depends(get_current_user_id)]
StripeCustomerDep = Annotated[str, Depends(get_stripe_customer_id)]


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
def buy_ticket(body: TicketBuy, session: SessionDep, user_id: CurrentUserDep, stripe_customer_id: StripeCustomerDep):
    return ticket_service.buy_ticket(session, body, user_id, stripe_customer_id)


def get_current_user_role(x_user_role: Annotated[Optional[str], Header()] = None) -> str:
    if not x_user_role:
        raise HTTPException(status_code=401, detail="Missing X-User-Role header")
    return x_user_role


def require_operator_or_admin(role: Annotated[str, Depends(get_current_user_role)]) -> str:
    if role not in ("Operator", "Admin"):
        raise HTTPException(status_code=403, detail="Operator or Admin role required")
    return role


OperatorOrAdminDep = Annotated[str, Depends(require_operator_or_admin)]


@router.post(
    "/{ticket_id}/cancel",
    response_model=TicketResponse,
    description="Cancel a ticket",
)
def cancel_ticket(ticket_id: uuid.UUID, session: SessionDep, user_id: CurrentUserDep):
    return ticket_service.cancel_ticket(session, ticket_id, user_id)


@router.post(
    "/{ticket_id}/use",
    response_model=TicketResponse,
    description="Mark a ticket as used (scan at entrance)",
)
def use_ticket(ticket_id: uuid.UUID, session: SessionDep, _role: OperatorOrAdminDep):
    return ticket_service.use_ticket(session, ticket_id)
