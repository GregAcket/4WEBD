import uuid
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select

from database import SessionDep
from models import Seat, Zone
from schemas.seat import SeatCreate, SeatResponse, SeatUpdate

router = APIRouter()


def _to_seat_response(seat: Seat, session) -> SeatResponse:
    zone = session.get(Zone, seat.zone_id)
    if not zone:
        raise HTTPException(status_code=500, detail="Zone not found for seat")
    return SeatResponse(
        id=seat.id,
        zone_id=seat.zone_id,
        label=seat.label,
        price=zone.price,
        zone_name=zone.name,
    )


@router.get("", response_model=List[SeatResponse], description="List all seats with optional filter by zone")
def list_seats(
    session: SessionDep,
    zone_id: Optional[uuid.UUID] = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
):
    query = select(Seat).offset(offset).limit(limit)
    if zone_id:
        query = query.where(Seat.zone_id == zone_id)
    seats = session.exec(query).all()
    return [_to_seat_response(s, session) for s in seats]


@router.get("/{seat_id}", response_model=SeatResponse, description="Get a seat by ID")
def get_seat(seat_id: uuid.UUID, session: SessionDep):
    seat = session.get(Seat, seat_id)
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")
    return _to_seat_response(seat, session)


@router.post("", response_model=SeatResponse, status_code=201, description="Create a new seat")
def create_seat(body: SeatCreate, session: SessionDep):
    zone = session.get(Zone, body.zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")

    seat = Seat(**body.model_dump())
    session.add(seat)
    session.commit()
    session.refresh(seat)
    return _to_seat_response(seat, session)


@router.patch("/{seat_id}", response_model=SeatResponse, description="Update a seat by ID")
def update_seat(seat_id: uuid.UUID, body: SeatUpdate, session: SessionDep):
    seat = session.get(Seat, seat_id)
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(seat, field, value)

    session.add(seat)
    session.commit()
    session.refresh(seat)
    return _to_seat_response(seat, session)


@router.delete("/{seat_id}", status_code=204, description="Delete a seat by ID")
def delete_seat(seat_id: uuid.UUID, session: SessionDep):
    seat = session.get(Seat, seat_id)
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")

    session.delete(seat)
    session.commit()
