from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import create_db_and_tables
from routers import venue, zone, seat, event


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="Event API", lifespan=lifespan)

@app.get("/events/health")
def health():
    return {"status": "ok"}


app.include_router(venue.router, prefix="/events/venues", tags=["Venues"])
app.include_router(zone.router, prefix="/events/zones", tags=["Zones"])
app.include_router(seat.router, prefix="/events/seats", tags=["Seats"])
app.include_router(event.router, prefix="/events", tags=["Events"])
