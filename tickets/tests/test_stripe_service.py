from unittest.mock import MagicMock, patch

import pytest

from service.stripe_service import StripeService


@pytest.fixture
def service():
    with patch("service.stripe_service.StripeClient"):
        yield StripeService()


# when creating a customer, the service should return the created customer object.
def test_create_customer_returns_customer(service):
    mock_customer = MagicMock()
    mock_customer.id = "cus_test123"
    service.stripe_client.v1.customers.create.return_value = mock_customer

    result = service.create_customer(
        name="Alizée Test",
        address={
            "line1": "1 rue de Paris",
            "city": "Paris",
            "postal_code": "75001",
            "country": "FR",
        },
        preferred_locales=["fr"],
    )

    assert result.id == "cus_test123"
    service.stripe_client.v1.customers.create.assert_called_once_with(
        params={
            "name": "Alizée Test",
            "address": {
                "line1": "1 rue de Paris",
                "city": "Paris",
                "postal_code": "75001",
                "country": "FR",
            },
            "preferred_locales": ["fr"],
        }
    )


# given a failed customer creation, the service should raise an exception with the error message from Stripe.
def test_create_customer_raises_on_stripe_error(service):
    service.stripe_client.v1.customers.create.side_effect = Exception("Stripe error")

    with pytest.raises(Exception, match="Stripe error"):
        service.create_customer(name="Test", address={}, preferred_locales=[])


# when creating a payment method, the service should return the created payment method object.
def test_create_payment_method_returns_payment_method(service):
    mock_pm = MagicMock()
    mock_pm.id = "pm_test123"
    service.stripe_client.v1.payment_methods.create.return_value = mock_pm

    result = service.create_payment_method(type="card", card_token="tok_visa")

    assert result.id == "pm_test123"
    service.stripe_client.v1.payment_methods.create.assert_called_once_with(
        params={"type": "card", "card": {"token": "tok_visa"}}
    )


# given a failed payment method creation, the service should raise an exception with the error message from Stripe.
def test_create_payment_method_raises_on_stripe_error(service):
    service.stripe_client.v1.payment_methods.create.side_effect = Exception(
        "Stripe error"
    )

    with pytest.raises(Exception, match="Stripe error"):
        service.create_payment_method(type="card", card_token="tok_visa")


# when creating a payment intent, the service should return the created payment intent object.
def test_create_payment_intent_returns_intent(service):
    mock_intent = MagicMock()
    mock_intent.id = "pi_test123"
    mock_intent.status = "succeeded"
    service.stripe_client.v1.payment_intents.create.return_value = mock_intent

    result = service.create_payment_intent(
        amount=49.99,
        customer_id="cus_test123",
        payment_method_id="pm_test123",
        receipt_email="test@example.com",
    )

    assert result.id == "pi_test123"
    assert result.status == "succeeded"


# when creating a payment intent, the service should convert the amount from euros to cents before calling the Stripe API.
def test_create_payment_intent_converts_amount_to_cents(service):
    service.stripe_client.v1.payment_intents.create.return_value = MagicMock()

    service.create_payment_intent(
        amount=49.99,
        customer_id="cus_test123",
        payment_method_id="pm_test123",
        receipt_email="test@example.com",
    )

    call_params = service.stripe_client.v1.payment_intents.create.call_args[1]["params"]
    assert call_params["amount"] == 4999


# given a failed payment intent creation, the service should raise an exception with the error message from Stripe.
def test_create_payment_intent_raises_on_stripe_error(service):
    service.stripe_client.v1.payment_intents.create.side_effect = Exception(
        "Card declined"
    )

    with pytest.raises(Exception, match="Card declined"):
        service.create_payment_intent(
            amount=49.99,
            customer_id="cus_test123",
            payment_method_id="pm_test123",
            receipt_email="test@example.com",
        )
