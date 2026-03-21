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

VENUES = [
    Venue(name="Stade de France", total_capacity=80000, id=STADE_DE_FRANCE_ID),
    Venue(name="Zénith Paris", total_capacity=6300, id=ZENITH_PARIS_ID),
    Venue(name="Olympia", total_capacity=2000),
    Venue(name="Accor Arena", total_capacity=20300),
]

ZONES = [
    Zone(name="Carré Or", venue_id=STADE_DE_FRANCE_ID, price_category="premium"),
    Zone(name="Catégorie A", venue_id=STADE_DE_FRANCE_ID, price_category="A"),
    Zone(name="Catégorie B", venue_id=STADE_DE_FRANCE_ID, price_category="B"),
    Zone(name="Catégorie C", venue_id=STADE_DE_FRANCE_ID, price_category="C"),
    Zone(name="Carré Or", venue_id=ZENITH_PARIS_ID, price_category="premium"),
    Zone(name="Catégorie A", venue_id=ZENITH_PARIS_ID, price_category="A"),
    Zone(name="Catégorie B", venue_id=ZENITH_PARIS_ID, price_category="B"),
]

SEAT = [
    Seat(zone_id=ZONES[0].id, label="A1"),
    Seat(zone_id=ZONES[0].id, label="A2"),
    Seat(zone_id=ZONES[1].id, label="B1"),
    Seat(zone_id=ZONES[1].id, label="B2"),
    Seat(zone_id=ZONES[2].id, label="C1"),
    Seat(zone_id=ZONES[2].id, label="C2"),
    Seat(zone_id=ZONES[3].id, label="D1"),
    Seat(zone_id=ZONES[3].id, label="D2"),
    Seat(zone_id=ZONES[4].id, label="A1"),
    Seat(zone_id=ZONES[4].id, label="A2"),
]


def seed():
    create_db_and_tables()
    session = next(get_session())

    existing = session.exec(select(Venue)).all()
    if existing:
        print(f"Database already has {len(existing)} venue(s), skipping seed.")
        return

    for venue in VENUES:
        session.add(venue)
    session.commit()

    for zone in ZONES:
        session.add(zone)
    session.commit()

    for seat in SEAT:
        session.add(seat)
    session.commit()

    print(f"Seeded {len(VENUES)} venues:")
    for venue in VENUES:
        print(f"  - {venue.name} (capacity: {venue.total_capacity})")

    print(f"Seeded {len(ZONES)} zones:")
    for zone in ZONES:
        print(f"  - {zone.name} (price category: {zone.price_category})")

    print(f"Seeded {len(SEAT)} seats:")
    for seat in SEAT:
        print(
            f"  - {seat.label} (zone: {next((z.name for z in ZONES if z.id == seat.zone_id), 'Unknown')})"
        )


if __name__ == "__main__":
    seed()
