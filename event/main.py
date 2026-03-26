import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Annotated, List, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from sqlmodel import select

from database import SessionDep, create_db_and_tables
from models import Event, EventStatus
from routers import venue, zone, seat
from schemas.event import EventCreate, EventResponse, EventUpdate
from service.rabbitmq import publish


def get_current_user_id(x_user_id: Annotated[Optional[str], Header()] = None) -> uuid.UUID:
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Missing X-User-Id header")
    try:
        return uuid.UUID(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id header")


def get_current_user_role(x_user_role: Annotated[Optional[str], Header()] = None) -> str:
    if not x_user_role:
        raise HTTPException(status_code=401, detail="Missing X-User-Role header")
    return x_user_role


def require_operator_or_admin(role: Annotated[str, Depends(get_current_user_role)]) -> str:
    if role not in ("Operator", "Admin"):
        raise HTTPException(status_code=403, detail="Operator or Admin role required")
    return role


CurrentUserDep = Annotated[uuid.UUID, Depends(get_current_user_id)]
OperatorOrAdminDep = Annotated[str, Depends(require_operator_or_admin)]


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="Event API", lifespan=lifespan)

app.include_router(venue.router, prefix="/venues", tags=["Venues"])
app.include_router(zone.router, prefix="/zones", tags=["Zones"])
app.include_router(seat.router, prefix="/seats", tags=["Seats"])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/events", response_model=List[EventResponse])
def list_events(
    session: SessionDep,
    status: Optional[EventStatus] = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
):
    query = select(Event).where(Event.deleted_at == None).offset(offset).limit(limit)  # noqa: E711
    if status:
        query = query.where(Event.status == status)
    events = session.exec(query).all()
    return [EventResponse.from_event(e) for e in events]


@app.get("/events/{event_id}", response_model=EventResponse)
def get_event(event_id: uuid.UUID, session: SessionDep):
    event = session.get(Event, event_id)
    if not event or event.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Event not found")
    return EventResponse.from_event(event)


@app.post(
    "/events",
    response_model=EventResponse,
    status_code=201,
    description="Create a new event",
)
def create_event(body: EventCreate, session: SessionDep, user_id: CurrentUserDep, role: OperatorOrAdminDep):
    existing = session.exec(select(Event).where(Event.slug == body.slug)).first()
    if existing:
        raise HTTPException(
            status_code=409, detail="An event with this slug already exists"
        )

    event = Event(**body.model_dump(), created_by=user_id)
    session.add(event)
    session.commit()
    session.refresh(event)
    return EventResponse.from_event(event)


@app.patch("/events/{event_id}", response_model=EventResponse)
def update_event(event_id: uuid.UUID, body: EventUpdate, session: SessionDep, user_id: CurrentUserDep, role: OperatorOrAdminDep):
    event = session.get(Event, event_id)
    if not event or event.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Event not found")
    if role != "Admin" and event.created_by != user_id:
        raise HTTPException(status_code=403, detail="You can only update your own events")

    updates = body.model_dump(exclude_unset=True)

    if "max_capacity" in updates and updates["max_capacity"] < event.tickets_sold:
        raise HTTPException(
            status_code=422,
            detail=f"max_capacity cannot be less than tickets already sold ({event.tickets_sold})",
        )

    was_cancelled = event.status != EventStatus.CANCELLED and updates.get("status") == EventStatus.CANCELLED

    for field, value in updates.items():
        setattr(event, field, value)

    event.updated_at = datetime.now(timezone.utc)
    session.add(event)
    session.commit()
    session.refresh(event)

    if was_cancelled:
        publish("event.cancelled", {"event_id": str(event.id)})

    return EventResponse.from_event(event)


@app.delete("/events/{event_id}", status_code=204)
def delete_event(event_id: uuid.UUID, session: SessionDep, user_id: CurrentUserDep, role: OperatorOrAdminDep):
    event = session.get(Event, event_id)
    if not event or event.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Event not found")
    if role != "Admin" and event.created_by != user_id:
        raise HTTPException(status_code=403, detail="You can only delete your own events")

    event.deleted_at = datetime.now(timezone.utc)
    event.updated_at = datetime.now(timezone.utc)
    session.add(event)
    session.commit()
