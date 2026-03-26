import uuid
from typing import List

from fastapi import APIRouter, Query

from database import SessionDep
from schemas.venue import VenueCreate, VenueResponse, VenueUpdate
import service.venue_service as venue_service

router = APIRouter()


@router.get("", response_model=List[VenueResponse], description="List all venues")
def list_venues(
    session: SessionDep,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
):
    return venue_service.list_venues(session, offset, limit)


@router.get("/{venue_id}", response_model=VenueResponse, description="Get a venue by ID")
def get_venue(venue_id: uuid.UUID, session: SessionDep):
    return venue_service.get_venue(session, venue_id)


@router.post("", response_model=VenueResponse, status_code=201, description="Create a new venue")
def create_venue(body: VenueCreate, session: SessionDep):
    return venue_service.create_venue(session, body)


@router.patch("/{venue_id}", response_model=VenueResponse, description="Update a venue by ID")
def update_venue(venue_id: uuid.UUID, body: VenueUpdate, session: SessionDep):
    return venue_service.update_venue(session, venue_id, body)


@router.delete("/{venue_id}", status_code=204, description="Delete a venue by ID")
def delete_venue(venue_id: uuid.UUID, session: SessionDep):
    venue_service.delete_venue(session, venue_id)
