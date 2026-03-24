import uuid
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from service.ticket_service import cancel_ticket


def make_ticket(**kwargs):
    ticket = MagicMock()
    ticket.id = uuid.uuid4()
    ticket.event_id = uuid.uuid4()
    ticket.user_id = uuid.uuid4()
    ticket.cost = 50.0
    ticket.status = "purchased"
    ticket.payment_intent_id = "pi_test123"
    for key, value in kwargs.items():
        setattr(ticket, key, value)
    return ticket


@pytest.fixture
def session():
    return MagicMock()


# happy path: cancelling a purchased ticket triggers a refund and sets status to CANCELLED.
def test_cancel_ticket_happy_path(session):
    ticket = make_ticket()
    session.get.return_value = ticket

    with patch("service.ticket_service.stripe_service") as mock_stripe:
        mock_stripe.refund_payment.return_value = MagicMock()
        result = cancel_ticket(session, ticket.id)

    mock_stripe.refund_payment.assert_called_once_with("pi_test123")
    assert result.status == "cancelled"
    session.add.assert_called_once_with(ticket)
    session.commit.assert_called_once()


# when the ticket has no payment_intent_id, the refund call fails and a 402 is raised.
def test_cancel_ticket_no_payment_intent_id(session):
    ticket = make_ticket(payment_intent_id=None)
    session.get.return_value = ticket

    with patch("service.ticket_service.stripe_service") as mock_stripe:
        mock_stripe.refund_payment.side_effect = Exception("No payment intent")
        with pytest.raises(HTTPException) as exc_info:
            cancel_ticket(session, ticket.id)

    assert exc_info.value.status_code == 402
    assert "Refund failed" in exc_info.value.detail


# when the ticket is already cancelled, cancel_ticket raises a 409.
def test_cancel_ticket_already_cancelled(session):
    ticket = make_ticket(status="cancelled")
    session.get.return_value = ticket

    with pytest.raises(HTTPException) as exc_info:
        cancel_ticket(session, ticket.id)

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Ticket is already cancelled"


# when the ticket has already been used, cancel_ticket raises a 409.
def test_cancel_ticket_already_used(session):
    ticket = make_ticket(status="used")
    session.get.return_value = ticket

    with pytest.raises(HTTPException) as exc_info:
        cancel_ticket(session, ticket.id)

    assert exc_info.value.status_code == 409
    assert exc_info.value.detail == "Cannot cancel a used ticket"
