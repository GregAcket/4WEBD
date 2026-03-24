import os
from dotenv import load_dotenv
from stripe import StripeClient

load_dotenv()


class StripeService:
    def __init__(self):
        self.stripe_client = StripeClient(os.getenv("STRIPE_SECRET_KEY", ""))

    def create_customer(self, name, address, preferred_locales):
        try:
            customer = self.stripe_client.v1.customers.create(
                params={
                    "name": name,
                    "address": address,
                    "preferred_locales": preferred_locales,
                }
            )
            return customer
        except Exception as e:
            raise e

    def create_payment_method(self, type, card_token):
        try:
            payment_method = self.stripe_client.v1.payment_methods.create(
                params={
                    "type": type,
                    "card": {"token": card_token},
                }
            )
            return payment_method
        except Exception as e:
            raise e

    def create_payment_intent(
        self, amount, customer_id, payment_method_id, receipt_email
    ):
        try:
            payment_intent = self.stripe_client.v1.payment_intents.create(
                params={
                    "customer": customer_id,
                    "amount": int(amount * 100),
                    "currency": "eur",
                    "payment_method": payment_method_id,
                    "confirm": True,
                    "automatic_payment_methods": {
                        "enabled": True,
                        "allow_redirects": "never",
                    },
                    "description": "Test payment",
                    "receipt_email": receipt_email,
                }
            )
            return payment_intent
        except Exception as e:
            raise e

    def refund_payment(self, payment_intent_id):
        try:
            refund = self.stripe_client.v1.refunds.create(
                params={"payment_intent": payment_intent_id}
            )
            return refund
        except Exception as e:
            raise e
