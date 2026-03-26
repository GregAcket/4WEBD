import uuid
from typing import List, Optional

from fastapi import HTTPException
from sqlmodel import select

from models import Venue, Zone
from schemas.zone import ZoneCreate, ZoneUpdate


def list_zones(session, venue_id: Optional[uuid.UUID], offset: int, limit: int) -> List[Zone]:
    query = select(Zone).offset(offset).limit(limit)
    if venue_id:
        query = query.where(Zone.venue_id == venue_id)
    return session.exec(query).all()


def get_zone(session, zone_id: uuid.UUID) -> Zone:
    zone = session.get(Zone, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    return zone


def create_zone(session, body: ZoneCreate) -> Zone:
    venue = session.get(Venue, body.venue_id)
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")
    zone = Zone(**body.model_dump())
    session.add(zone)
    session.commit()
    session.refresh(zone)
    return zone


def update_zone(session, zone_id: uuid.UUID, body: ZoneUpdate) -> Zone:
    zone = get_zone(session, zone_id)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(zone, field, value)
    session.add(zone)
    session.commit()
    session.refresh(zone)
    return zone


def delete_zone(session, zone_id: uuid.UUID) -> None:
    zone = get_zone(session, zone_id)
    session.delete(zone)
    session.commit()
