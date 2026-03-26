import uuid
from typing import List, Optional

from fastapi import HTTPException
from sqlmodel import select

from models import Seat, Zone
from schemas.seat import SeatCreate, SeatResponse, SeatUpdate


def _to_response(seat: Seat, session) -> SeatResponse:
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


def list_seats(session, zone_id: Optional[uuid.UUID], offset: int, limit: int) -> List[SeatResponse]:
    query = select(Seat).offset(offset).limit(limit)
    if zone_id:
        query = query.where(Seat.zone_id == zone_id)
    return [_to_response(s, session) for s in session.exec(query).all()]


def get_seat(session, seat_id: uuid.UUID) -> SeatResponse:
    seat = session.get(Seat, seat_id)
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")
    return _to_response(seat, session)


def create_seat(session, body: SeatCreate) -> SeatResponse:
    zone = session.get(Zone, body.zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    seat = Seat(**body.model_dump())
    session.add(seat)
    session.commit()
    session.refresh(seat)
    return _to_response(seat, session)


def update_seat(session, seat_id: uuid.UUID, body: SeatUpdate) -> SeatResponse:
    seat = session.get(Seat, seat_id)
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(seat, field, value)
    session.add(seat)
    session.commit()
    session.refresh(seat)
    return _to_response(seat, session)


def delete_seat(session, seat_id: uuid.UUID) -> None:
    seat = session.get(Seat, seat_id)
    if not seat:
        raise HTTPException(status_code=404, detail="Seat not found")
    session.delete(seat)
    session.commit()
