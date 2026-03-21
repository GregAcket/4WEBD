from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import create_db_and_tables
from routers import venue


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="Ticket API", lifespan=lifespan)

app.include_router(venue.router, prefix="/venues", tags=["Venues"])


@app.get("/health")
def health():
    return {"status": "ok"}
