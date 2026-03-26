import uuid
from typing import List, Optional

from fastapi import HTTPException
from sqlmodel import select

from models import Venue
from schemas.venue import VenueCreate, VenueUpdate


def list_venues(session, offset: int, limit: int) -> List[Venue]:
    return session.exec(select(Venue).offset(offset).limit(limit)).all()


def get_venue(session, venue_id: uuid.UUID) -> Venue:
    venue = session.get(Venue, venue_id)
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")
    return venue


def create_venue(session, body: VenueCreate) -> Venue:
    venue = Venue(**body.model_dump())
    session.add(venue)
    session.commit()
    session.refresh(venue)
    return venue


def update_venue(session, venue_id: uuid.UUID, body: VenueUpdate) -> Venue:
    venue = get_venue(session, venue_id)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(venue, field, value)
    session.add(venue)
    session.commit()
    session.refresh(venue)
    return venue


def delete_venue(session, venue_id: uuid.UUID) -> None:
    venue = get_venue(session, venue_id)
    session.delete(venue)
    session.commit()
