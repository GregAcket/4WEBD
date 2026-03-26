import json
import logging
import time
import uuid
from datetime import datetime, timezone

from database import engine
from sqlmodel import col, select

from models import Ticket, TicketStatus
from service.rabbitmq import connect_with_retry, publish
from service.stripe_service import StripeService
from sqlmodel import Session

logger = logging.getLogger(__name__)

PAYMENT_QUEUE = "payment.process"
REFUND_QUEUE = "payment.refund"
EVENT_CANCELLED_QUEUE = "event.cancelled"
NOTIFICATION_QUEUE = "ticket.notification"

stripe_service = StripeService()


def _process_message(body: bytes, channel, delivery_tag: int) -> None:
    job = json.loads(body)
    ticket_id = uuid.UUID(job["ticket_id"])

    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)
        if ticket is None or ticket.status != TicketStatus.PENDING_PAYMENT:
            channel.basic_nack(delivery_tag=delivery_tag, requeue=False)
            return

        success = False
        error_message = None

        try:
            payment_method = stripe_service.create_payment_method(
                type="card",
                card_token=job["card_token"],
            )
            payment_intent = stripe_service.create_payment_intent(
                amount=job["amount"],
                customer_id=job["stripe_customer_id"],
                payment_method_id=payment_method.id,
                receipt_email=job["customer_email"],
            )
            ticket.status = TicketStatus.PURCHASED
            ticket.purchased_at = datetime.now(timezone.utc)
            ticket.payment_intent_id = payment_intent.id
            success = True
        except Exception as e:
            logger.error("Payment failed for ticket %s: %s", ticket_id, e)
            ticket.status = TicketStatus.PAYMENT_FAILED
            error_message = str(e)

        session.add(ticket)
        session.commit()

    notification = {
        "Success": success,
        "BuyerName": job.get("customer_name") or job.get("customer_email", ""),
        "BuyerEmail": job["customer_email"],
        "OrderId": job["ticket_id"],
        "EventName": job.get("event_name") or job["ticket_id"],
        "EventDescription": job.get("event_description") or "",
        "EventDate": job.get("event_date") or datetime.now(timezone.utc).isoformat(),
        "Place": job.get("event_location") or "",
        "TicketType": f"{job.get('zone_name', '')} – {job.get('seat_label', '')}",
        "Quantity": 1,
        "UnitPrice": job["amount"],
        "TicketToken": job["ticket_id"],
        "ErrorMessage": error_message,
    }
    publish(NOTIFICATION_QUEUE, notification)
    channel.basic_ack(delivery_tag=delivery_tag)


def _process_refund(body: bytes, channel, delivery_tag: int) -> None:
    job = json.loads(body)
    ticket_id = uuid.UUID(job["ticket_id"])

    with Session(engine) as session:
        ticket = session.get(Ticket, ticket_id)
        if ticket is None or ticket.status != TicketStatus.CANCELLATION_PENDING:
            channel.basic_nack(delivery_tag=delivery_tag, requeue=False)
            return

        success = False
        error_message = None

        try:
            stripe_service.refund_payment(job["payment_intent_id"])
            ticket.status = TicketStatus.CANCELLED
            success = True
        except Exception as e:
            logger.error("Refund failed for ticket %s: %s", ticket_id, e)
            ticket.status = TicketStatus.PURCHASED
            error_message = str(e)

        session.add(ticket)
        session.commit()

    notification = {
        "Success": success,
        "BuyerName": job.get("customer_name") or "",
        "BuyerEmail": job.get("customer_email") or "",
        "OrderId": job["ticket_id"],
        "EventName": "",
        "EventDate": datetime.now(timezone.utc).isoformat(),
        "Place": "",
        "TicketType": "",
        "Quantity": 1,
        "UnitPrice": job.get("unit_price", 0),
        "TicketToken": job["ticket_id"],
        "ErrorMessage": error_message,
    }
    publish(NOTIFICATION_QUEUE, notification)
    channel.basic_ack(delivery_tag=delivery_tag)


def _start_worker(queue: str, handler) -> None:
    logger.info("Worker starting for queue %s...", queue)
    while True:
        try:
            connection = connect_with_retry()
            channel = connection.channel()
            channel.queue_declare(queue=queue, durable=True)
            channel.basic_qos(prefetch_count=1)

            def on_message(ch, method, properties, body, _handler=handler):
                try:
                    _handler(body, ch, method.delivery_tag)
                except Exception as e:
                    logger.error("Unhandled error on queue %s: %s", queue, e)
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

            channel.basic_consume(queue=queue, on_message_callback=on_message)
            logger.info("Worker consuming from %s", queue)
            channel.start_consuming()
        except Exception as e:
            logger.warning("Worker lost connection on queue %s: %s. Reconnecting in 5s...", queue, e)
            time.sleep(5)


def _process_event_cancelled(body: bytes, channel, delivery_tag: int) -> None:
    job = json.loads(body)
    event_id = uuid.UUID(job["event_id"])

    with Session(engine) as session:
        tickets = session.exec(
            select(Ticket).where(
                Ticket.event_id == event_id,
                col(Ticket.status).not_in([TicketStatus.CANCELLED, TicketStatus.CANCELLATION_PENDING]),
            )
        ).all()

        for ticket in tickets:
            if ticket.status == TicketStatus.PURCHASED and ticket.payment_intent_id:
                ticket.status = TicketStatus.CANCELLATION_PENDING
                session.add(ticket)
                session.flush()
                publish(
                    REFUND_QUEUE,
                    {
                        "ticket_id": str(ticket.id),
                        "payment_intent_id": ticket.payment_intent_id,
                        "customer_email": ticket.customer_email or "",
                        "unit_price": float(ticket.cost),
                    },
                )
            else:
                ticket.status = TicketStatus.CANCELLED
                session.add(ticket)

        session.commit()

    logger.info("Processed event.cancelled for event %s: %d tickets affected", event_id, len(tickets))
    channel.basic_ack(delivery_tag=delivery_tag)


def start_payment_worker() -> None:
    _start_worker(PAYMENT_QUEUE, _process_message)


def start_refund_worker() -> None:
    _start_worker(REFUND_QUEUE, _process_refund)


def start_event_worker() -> None:
    _start_worker(EVENT_CANCELLED_QUEUE, _process_event_cancelled)
