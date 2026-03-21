"""
Seed script — populates the database with sample data.
Usage: python seed.py
"""

import uuid

from sqlmodel import select

from database import create_db_and_tables, get_session
from models import Seat, Venue, Zone


STADE_DE_FRANCE_ID = uuid.UUID("24dcfe61-d577-42aa-9ae4-059a74165cba")
ZENITH_PARIS_ID = uuid.UUID("d1b2c3e4-f567-8901-2345-6789abcdef01")

STADE_CARRE_OR_ID = uuid.UUID("aaaaaaaa-0000-0000-0000-000000000001")
STADE_CAT_A_ID = uuid.UUID("aaaaaaaa-0000-0000-0000-000000000002")
STADE_CAT_B_ID = uuid.UUID("aaaaaaaa-0000-0000-0000-000000000003")
STADE_CAT_C_ID = uuid.UUID("aaaaaaaa-0000-0000-0000-000000000004")
ZENITH_CARRE_OR_ID = uuid.UUID("bbbbbbbb-0000-0000-0000-000000000001")
ZENITH_CAT_A_ID = uuid.UUID("bbbbbbbb-0000-0000-0000-000000000002")
ZENITH_CAT_B_ID = uuid.UUID("bbbbbbbb-0000-0000-0000-000000000003")


VENUES = [
    Venue(name="Stade de France", total_capacity=80000, id=STADE_DE_FRANCE_ID),
    Venue(name="Zénith Paris", total_capacity=6300, id=ZENITH_PARIS_ID),
    Venue(name="Olympia", total_capacity=2000),
    Venue(name="Accor Arena", total_capacity=20300),
]

ZONES = [
    Zone(
        id=STADE_CARRE_OR_ID,
        name="Carré Or",
        venue_id=STADE_DE_FRANCE_ID,
        price_category="premium",
    ),
    Zone(
        id=STADE_CAT_A_ID,
        name="Catégorie A",
        venue_id=STADE_DE_FRANCE_ID,
        price_category="A",
    ),
    Zone(
        id=STADE_CAT_B_ID,
        name="Catégorie B",
        venue_id=STADE_DE_FRANCE_ID,
        price_category="B",
    ),
    Zone(
        id=STADE_CAT_C_ID,
        name="Catégorie C",
        venue_id=STADE_DE_FRANCE_ID,
        price_category="C",
    ),
    Zone(
        id=ZENITH_CARRE_OR_ID,
        name="Carré Or",
        venue_id=ZENITH_PARIS_ID,
        price_category="premium",
    ),
    Zone(
        id=ZENITH_CAT_A_ID,
        name="Catégorie A",
        venue_id=ZENITH_PARIS_ID,
        price_category="A",
    ),
    Zone(
        id=ZENITH_CAT_B_ID,
        name="Catégorie B",
        venue_id=ZENITH_PARIS_ID,
        price_category="B",
    ),
]

SEATS = [
    Seat(zone_id=STADE_CARRE_OR_ID, label="A1"),
    Seat(zone_id=STADE_CARRE_OR_ID, label="A2"),
    Seat(zone_id=STADE_CAT_A_ID, label="B1"),
    Seat(zone_id=STADE_CAT_A_ID, label="B2"),
    Seat(zone_id=STADE_CAT_B_ID, label="C1"),
    Seat(zone_id=STADE_CAT_B_ID, label="C2"),
    Seat(zone_id=STADE_CAT_C_ID, label="D1"),
    Seat(zone_id=STADE_CAT_C_ID, label="D2"),
    Seat(zone_id=ZENITH_CARRE_OR_ID, label="A1"),
    Seat(zone_id=ZENITH_CARRE_OR_ID, label="A2"),
]


def seed():
    create_db_and_tables()

    with next(get_session()) as session:
        existing_venues = session.exec(select(Venue)).all()
        if existing_venues:
            print(
                f"Database already has {len(existing_venues)} venue(s), skipping seed."
            )
        else:
            for venue in VENUES:
                session.add(venue)
            session.commit()

        existing_zones = session.exec(select(Zone)).all()
        if existing_zones:
            print(f"Database already has {len(existing_zones)} zone(s), skipping seed.")
            return
        else:
            for zone in ZONES:
                session.add(zone)
            session.commit()

        existing_seats = session.exec(select(Seat)).all()
        if existing_seats:
            print(f"Database already has {len(existing_seats)} seat(s), skipping seed.")
            return
        else:
            for seat in SEATS:
                session.add(seat)
            session.commit()

    print(f"Seeded {len(VENUES)} venues, {len(ZONES)} zones, {len(SEATS)} seats.")


if __name__ == "__main__":
    seed()
