import uuid
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select

from database import SessionDep
from models import Venue, Zone
from schemas.zone import ZoneCreate, ZoneResponse, ZoneUpdate

# Zone router: handles all CRUD operations for zones
router = APIRouter()


@router.get(
    "",
    response_model=List[ZoneResponse],
    description="List all zones with optional filter by venue",
)
def list_zones(
    session: SessionDep,
    venue_id: Optional[uuid.UUID] = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
):
    query = select(Zone).offset(offset).limit(limit)
    if venue_id:
        query = query.where(Zone.venue_id == venue_id)
    return session.exec(query).all()


@router.get("/{zone_id}", response_model=ZoneResponse, description="Get a zone by ID")
def get_zone(zone_id: uuid.UUID, session: SessionDep):
    zone = session.get(Zone, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    return zone


@router.post(
    "", response_model=ZoneResponse, status_code=201, description="Create a new zone"
)
def create_zone(body: ZoneCreate, session: SessionDep):
    venue = session.get(Venue, body.venue_id)
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")

    zone = Zone(**body.model_dump())
    session.add(zone)
    session.commit()
    session.refresh(zone)
    return zone


@router.patch(
    "/{zone_id}", response_model=ZoneResponse, description="Update a zone by ID"
)
def update_zone(zone_id: uuid.UUID, body: ZoneUpdate, session: SessionDep):
    zone = session.get(Zone, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(zone, field, value)

    session.add(zone)
    session.commit()
    session.refresh(zone)
    return zone


@router.delete("/{zone_id}", status_code=204, description="Delete a zone by ID")
def delete_zone(zone_id: uuid.UUID, session: SessionDep):
    zone = session.get(Zone, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")

    session.delete(zone)
    session.commit()