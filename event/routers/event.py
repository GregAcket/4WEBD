import uuid
from typing import List, Optional

from fastapi import APIRouter, Query

from database import SessionDep
from dependencies import CurrentUserDep, OperatorOrAdminDep
from models import EventStatus
from schemas.event import EventCreate, EventResponse, EventUpdate
import service.event_service as event_service

router = APIRouter()


@router.get("/events", response_model=List[EventResponse])
def list_events(
    session: SessionDep,
    status: Optional[EventStatus] = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
):
    return event_service.list_events(session, status, offset, limit)


@router.get("/events/{event_id}", response_model=EventResponse)
def get_event(event_id: uuid.UUID, session: SessionDep):
    return event_service.get_event(session, event_id)


@router.post("/events", response_model=EventResponse, status_code=201, description="Create a new event")
def create_event(
    body: EventCreate,
    session: SessionDep,
    user_id: CurrentUserDep,
    role: OperatorOrAdminDep,
):
    return event_service.create_event(session, body, user_id)  # role checked by OperatorOrAdminDep


@router.patch("/events/{event_id}", response_model=EventResponse)
def update_event(
    event_id: uuid.UUID,
    body: EventUpdate,
    session: SessionDep,
    user_id: CurrentUserDep,
    role: OperatorOrAdminDep,
):
    return event_service.update_event(session, event_id, body, user_id, role)


@router.delete("/events/{event_id}", status_code=204)
def delete_event(
    event_id: uuid.UUID,
    session: SessionDep,
    user_id: CurrentUserDep,
    role: OperatorOrAdminDep,
):
    event_service.delete_event(session, event_id, user_id, role)
