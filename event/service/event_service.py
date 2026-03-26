import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import HTTPException
from sqlmodel import select

from models import Event, EventStatus
from schemas.event import EventCreate, EventResponse, EventUpdate
from service.rabbitmq import publish


def list_events(
    session, status: Optional[EventStatus], offset: int, limit: int
) -> List[EventResponse]:
    query = select(Event).where(Event.deleted_at == None).offset(offset).limit(limit)  # noqa: E711
    if status:
        query = query.where(Event.status == status)
    return [EventResponse.from_event(e) for e in session.exec(query).all()]


def get_event(session, event_id: uuid.UUID) -> EventResponse:
    event = session.get(Event, event_id)
    if not event or event.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Event not found")
    return EventResponse.from_event(event)


def create_event(
    session, body: EventCreate, user_id: uuid.UUID
) -> EventResponse:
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


def update_event(
    session, event_id: uuid.UUID, body: EventUpdate, user_id: uuid.UUID, role: str
) -> EventResponse:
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

    was_cancelled = (
        event.status != EventStatus.CANCELLED
        and updates.get("status") == EventStatus.CANCELLED
    )

    for field, value in updates.items():
        setattr(event, field, value)

    event.updated_at = datetime.now(timezone.utc)
    session.add(event)
    session.commit()
    session.refresh(event)

    if was_cancelled:
        publish("event.cancelled", {"event_id": str(event.id)})

    return EventResponse.from_event(event)


def delete_event(session, event_id: uuid.UUID, user_id: uuid.UUID, role: str) -> None:
    event = session.get(Event, event_id)
    if not event or event.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Event not found")
    if role != "Admin" and event.created_by != user_id:
        raise HTTPException(status_code=403, detail="You can only delete your own events")

    event.deleted_at = datetime.now(timezone.utc)
    event.updated_at = datetime.now(timezone.utc)
    session.add(event)
    session.commit()
