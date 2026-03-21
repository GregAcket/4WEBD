import uuid
from typing import List

from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select

from database import SessionDep
from models import Venue
from schemas.venue import VenueCreate, VenueResponse, VenueUpdate

# Venue router: handles all CRUD operations for venues
router = APIRouter()


@router.get(
    "",
    response_model=List[VenueResponse],
    description="List all venues with pagination",
)
def list_venues(
    session: SessionDep,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, le=100),
):
    return session.exec(select(Venue).offset(offset).limit(limit)).all()


@router.get(
    "/{venue_id}", response_model=VenueResponse, description="Get a venue by ID"
)
def get_venue(venue_id: uuid.UUID, session: SessionDep):
    venue = session.get(Venue, venue_id)
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")
    return venue


@router.post(
    "", response_model=VenueResponse, status_code=201, description="Create a new venue"
)
def create_venue(body: VenueCreate, session: SessionDep):
    venue = Venue(**body.model_dump())
    session.add(venue)
    session.commit()
    session.refresh(venue)
    return venue


@router.patch(
    "/{venue_id}", response_model=VenueResponse, description="Update a venue by ID"
)
def update_venue(venue_id: uuid.UUID, body: VenueUpdate, session: SessionDep):
    venue = session.get(Venue, venue_id)
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(venue, field, value)

    session.add(venue)
    session.commit()
    session.refresh(venue)
    return venue


@router.delete("/{venue_id}", status_code=204, description="Delete a venue by ID")
def delete_venue(venue_id: uuid.UUID, session: SessionDep):
    venue = session.get(Venue, venue_id)
    if not venue:
        raise HTTPException(status_code=404, detail="Venue not found")

    session.delete(venue)
    session.commit()
