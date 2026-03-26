import uuid
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from models import TicketStatus
from service.ticket_service import cancel_ticket


def make_ticket(**kwargs):
    ticket = MagicMock()
    ticket.id = uuid.uuid4()
    ticket.event_id = uuid.uuid4()
    ticket.user_id = uuid.uuid4()
    ticket.cost = 50.0
    ticket.status = TicketStatus.PURCHASED
    ticket.payment_intent_id = "pi_test123"
    ticket.customer_email = "test@example.com"
    for key, value in kwargs.items():
        setattr(ticket, key, value)
    return ticket


@pytest.fixture
def session():
    return MagicMock()


# happy path: cancelling a purchased ticket with a payment_intent_id publishes a refund
# event and sets status to CANCELLATION_PENDING.
def test_cancel_ticket_purchased_triggers_refund(session):
    ticket = make_ticket()
    session.get.return_value = ticket

    with patch("service.ticket_service.publish") as mock_publish:
        result = cancel_ticket(session, ticket.id, ticket.user_id)

    assert result.status == TicketStatus.CANCELLATION_PENDING
    mock_publish.assert_called_once_with(
        "payment.refund",
        {
            "ticket_id": str(ticket.id),
            "payment_intent_id": "pi_test123",
            "customer_email": ticket.customer_email,
            "unit_price": 50.0,
        },
    )
    session.add.assert_called_with(ticket)
    session.commit.assert_called()


# a purchased ticket without payment_intent_id skips the refund and is cancelled directly.
def test_cancel_ticket_purchased_no_payment_intent(session):
    ticket = make_ticket(payment_intent_id=None)
    session.get.return_value = ticket

    with patch("service.ticket_service.publish") as mock_publish:
        result = cancel_ticket(session, ticket.id, ticket.user_id)

    assert result.status == TicketStatus.CANCELLED
    mock_publish.assert_not_called()


# a ticket in PENDING_PAYMENT state is cancelled directly without a refund.
def test_cancel_ticket_pending_payment_cancels_directly(session):
    ticket = make_ticket(status=TicketStatus.PENDING_PAYMENT, payment_intent_id=None)
    session.get.return_value = ticket

    with patch("service.ticket_service.publish") as mock_publish:
        result = cancel_ticket(session, ticket.id, ticket.user_id)

    assert result.status == TicketStatus.CANCELLED
    mock_publish.assert_not_called()


# a ticket in PAYMENT_FAILED state is cancelled directly without a refund.
def test_cancel_ticket_payment_failed_cancels_directly(session):
    ticket = make_ticket(status=TicketStatus.PAYMENT_FAILED, payment_intent_id=None)
    session.get.return_value = ticket

    with patch("service.ticket_service.publish") as mock_publish:
        result = cancel_ticket(session, ticket.id, ticket.user_id)

    assert result.status == TicketStatus.CANCELLED
    mock_publish.assert_not_called()


# when the ticket does not exist, cancel_ticket raises a 404.
def test_cancel_ticket_not_found(session):
    session.get.return_value = None

    with pytest.raises(HTTPException) as exc_info:
        cancel_ticket(session, uuid.uuid4(), uuid.uuid4())

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == "Ticket not found"


# when the ticket belongs to a different user, cancel_ticket raises a 403.
def test_cancel_ticket_wrong_user(session):
    ticket = make_ticket()
    session.get.return_value = ticket

    with pytest.raises(HTTPException) as exc_info:
        cancel_ticket(session, ticket.id, uuid.uuid4())

    assert exc_info.value.status_code == 403
    assert exc_info.value.detail == "You can only cancel your own tickets"


# when the ticket is already cancelled, cancel_ticket raises a 409.
def test_cancel_ticket_already_cancelled(session):
    ticket = make_ticket(status=TicketStatus.CANCELLED)
    session.get.return_value = ticket

    with pytest.raises(HTTPException) as exc_info:
        cancel_ticket(session, ticket.id, ticket.user_id)

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Ticket is already cancelled"


# when a cancellation is already pending, cancel_ticket raises a 409.
def test_cancel_ticket_cancellation_pending(session):
    ticket = make_ticket(status=TicketStatus.CANCELLATION_PENDING)
    session.get.return_value = ticket

    with pytest.raises(HTTPException) as exc_info:
        cancel_ticket(session, ticket.id, ticket.user_id)

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Ticket is already cancelled"


# when the ticket has already been used, cancel_ticket raises a 409.
def test_cancel_ticket_already_used(session):
    ticket = make_ticket(status=TicketStatus.USED)
    session.get.return_value = ticket

    with pytest.raises(HTTPException) as exc_info:
        cancel_ticket(session, ticket.id, ticket.user_id)

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Cannot cancel a used ticket"
