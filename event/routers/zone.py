import uuid
from typing import List, Optional

from fastapi import APIRouter, Query

from database import SessionDep
from schemas.zone import ZoneCreate, ZoneResponse, ZoneUpdate
import service.zone_service as zone_service

router = APIRouter()


@router.get("", response_model=List[ZoneResponse], description="List all zones with optional filter by venue")
def list_zones(
    session: SessionDep,
    venue_id: Optional[uuid.UUID] = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
):
    return zone_service.list_zones(session, venue_id, offset, limit)


@router.get("/{zone_id}", response_model=ZoneResponse, description="Get a zone by ID")
def get_zone(zone_id: uuid.UUID, session: SessionDep):
    return zone_service.get_zone(session, zone_id)


@router.post("", response_model=ZoneResponse, status_code=201, description="Create a new zone")
def create_zone(body: ZoneCreate, session: SessionDep):
    return zone_service.create_zone(session, body)


@router.patch("/{zone_id}", response_model=ZoneResponse, description="Update a zone by ID")
def update_zone(zone_id: uuid.UUID, body: ZoneUpdate, session: SessionDep):
    return zone_service.update_zone(session, zone_id, body)


@router.delete("/{zone_id}", status_code=204, description="Delete a zone by ID")
def delete_zone(zone_id: uuid.UUID, session: SessionDep):
    zone_service.delete_zone(session, zone_id)
