import uuid
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select

from database import SessionDep
from models import Seat, Zone
from schemas.seat import SeatCreate, SeatResponse, SeatUpdate

# Seat router: handles all CRUD operations for seats
router = APIRouter()


@router.get(
    "",
    response_model=List[SeatResponse],
    description="List all seats with optional filter by zone",
)
def list_seats(
    session: SessionDep,
    zone_id: Optional[uuid.UUID] = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
):
    query = select(Seat).offset(offset).limit(limit)
    if zone_id:
        query = query.where(Seat.zone_id == zone_id)
    return session.exec(query).all()


@router.get("/{seat_id}", response_model=SeatResponse, description="Get a seat by ID")
def get_seat(seat_id: uuid.UUID, session: SessionDep):
    seat = session.get(Seat, seat_id)
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")
    return seat


@router.post(
    "", response_model=SeatResponse, status_code=201, description="Create a new seat"
)
def create_seat(body: SeatCreate, session: SessionDep):
    zone = session.get(Zone, body.zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")

    seat = Seat(**body.model_dump())
    session.add(seat)
    session.commit()
    session.refresh(seat)
    return seat


@router.patch(
    "/{seat_id}", response_model=SeatResponse, description="Update a seat by ID"
)
def update_seat(seat_id: uuid.UUID, body: SeatUpdate, session: SessionDep):
    seat = session.get(Seat, seat_id)
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(seat, field, value)

    session.add(seat)
    session.commit()
    session.refresh(seat)
    return seat


@router.delete("/{seat_id}", status_code=204, description="Delete a seat by ID")
def delete_seat(seat_id: uuid.UUID, session: SessionDep):
    seat = session.get(Seat, seat_id)
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")

    session.delete(seat)
    session.commit()