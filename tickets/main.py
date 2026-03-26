import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import create_db_and_tables
from routers import ticket
from service.payment_worker import start_event_worker, start_payment_worker, start_refund_worker


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    threading.Thread(target=start_payment_worker, daemon=True, name="payment-worker").start()
    threading.Thread(target=start_refund_worker, daemon=True, name="refund-worker").start()
    threading.Thread(target=start_event_worker, daemon=True, name="event-worker").start()
    yield


app = FastAPI(title="Ticket API", lifespan=lifespan)

app.include_router(ticket.router, prefix="/tickets", tags=["Tickets"])


@app.get("/health")
def health():
    return {"status": "ok"}
