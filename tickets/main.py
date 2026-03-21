from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import create_db_and_tables
from routers import seat, ticket, venue, zone


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="Ticket API", lifespan=lifespan)

app.include_router(venue.router, prefix="/venues", tags=["Venues"])
app.include_router(zone.router, prefix="/zones", tags=["Zones"])
app.include_router(seat.router, prefix="/seats", tags=["Seats"])
app.include_router(ticket.router, prefix="/tickets", tags=["Tickets"])


@app.get("/health")
def health():
    return {"status": "ok"}
