import uuid
from typing import List, Optional

from fastapi import APIRouter, Query

from database import SessionDep
from schemas.seat import SeatCreate, SeatResponse, SeatUpdate
import service.seat_service as seat_service

router = APIRouter()


@router.get("", response_model=List[SeatResponse], description="List all seats with optional filter by zone")
def list_seats(
    session: SessionDep,
    zone_id: Optional[uuid.UUID] = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
):
    return seat_service.list_seats(session, zone_id, offset, limit)


@router.get("/{seat_id}", response_model=SeatResponse, description="Get a seat by ID")
def get_seat(seat_id: uuid.UUID, session: SessionDep):
    return seat_service.get_seat(session, seat_id)


@router.post("", response_model=SeatResponse, status_code=201, description="Create a new seat")
def create_seat(body: SeatCreate, session: SessionDep):
    return seat_service.create_seat(session, body)


@router.patch("/{seat_id}", response_model=SeatResponse, description="Update a seat by ID")
def update_seat(seat_id: uuid.UUID, body: SeatUpdate, session: SessionDep):
    return seat_service.update_seat(session, seat_id, body)


@router.delete("/{seat_id}", status_code=204, description="Delete a seat by ID")
def delete_seat(seat_id: uuid.UUID, session: SessionDep):
    seat_service.delete_seat(session, seat_id)
