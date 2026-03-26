"""
Seed script — populates the database with sample data.
Usage: python seed.py
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal

from sqlmodel import select

from database import create_db_and_tables, get_session
from models import Event, EventStatus, Seat, Venue, Zone


STADE_DE_FRANCE_ID = uuid.UUID("24dcfe61-d577-42aa-9ae4-059a74165cba")
ZENITH_PARIS_ID = uuid.UUID("d1b2c3e4-f567-8901-2345-6789abcdef01")

STADE_CARRE_OR_ID = uuid.UUID("aaaaaaaa-0000-0000-0000-000000000001")
STADE_CAT_A_ID = uuid.UUID("aaaaaaaa-0000-0000-0000-000000000002")
STADE_CAT_B_ID = uuid.UUID("aaaaaaaa-0000-0000-0000-000000000003")
STADE_CAT_C_ID = uuid.UUID("aaaaaaaa-0000-0000-0000-000000000004")
ZENITH_CARRE_OR_ID = uuid.UUID("bbbbbbbb-0000-0000-0000-000000000001")
ZENITH_CAT_A_ID = uuid.UUID("bbbbbbbb-0000-0000-0000-000000000002")
ZENITH_CAT_B_ID = uuid.UUID("bbbbbbbb-0000-0000-0000-000000000003")

SYSTEM_USER_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")

VENUES = [
    Venue(id=STADE_DE_FRANCE_ID, name="Stade de France", total_capacity=80000),
    Venue(id=ZENITH_PARIS_ID,    name="Zénith Paris",    total_capacity=6300),
    Venue(name="Olympia",    total_capacity=2000),
    Venue(name="Accor Arena", total_capacity=20300),
]

ZONES = [
    Zone(id=STADE_CARRE_OR_ID,  name="Carré Or",    venue_id=STADE_DE_FRANCE_ID, price_category="premium", price=Decimal("249.99")),
    Zone(id=STADE_CAT_A_ID,     name="Catégorie A", venue_id=STADE_DE_FRANCE_ID, price_category="A",       price=Decimal("149.99")),
    Zone(id=STADE_CAT_B_ID,     name="Catégorie B", venue_id=STADE_DE_FRANCE_ID, price_category="B",       price=Decimal("99.99")),
    Zone(id=STADE_CAT_C_ID,     name="Catégorie C", venue_id=STADE_DE_FRANCE_ID, price_category="C",       price=Decimal("49.99")),
    Zone(id=ZENITH_CARRE_OR_ID, name="Carré Or",    venue_id=ZENITH_PARIS_ID,    price_category="premium", price=Decimal("129.99")),
    Zone(id=ZENITH_CAT_A_ID,    name="Catégorie A", venue_id=ZENITH_PARIS_ID,    price_category="A",       price=Decimal("79.99")),
    Zone(id=ZENITH_CAT_B_ID,    name="Catégorie B", venue_id=ZENITH_PARIS_ID,    price_category="B",       price=Decimal("49.99")),
]

SEATS = [
    Seat(zone_id=STADE_CARRE_OR_ID,  label="A1"),
    Seat(zone_id=STADE_CARRE_OR_ID,  label="A2"),
    Seat(zone_id=STADE_CAT_A_ID,     label="B1"),
    Seat(zone_id=STADE_CAT_A_ID,     label="B2"),
    Seat(zone_id=STADE_CAT_B_ID,     label="C1"),
    Seat(zone_id=STADE_CAT_B_ID,     label="C2"),
    Seat(zone_id=STADE_CAT_C_ID,     label="D1"),
    Seat(zone_id=STADE_CAT_C_ID,     label="D2"),
    Seat(zone_id=ZENITH_CARRE_OR_ID, label="A1"),
    Seat(zone_id=ZENITH_CARRE_OR_ID, label="A2"),
]

EVENTS = [
    Event(
        id=uuid.UUID("11111111-0000-0000-0000-000000000001"),
        slug="concert-stade-de-france-2026",
        name="Grand Concert Stade de France",
        description="Une soirée exceptionnelle au Stade de France avec les plus grands artistes.",
        venue_id=STADE_DE_FRANCE_ID,
        start_date=datetime(2026, 7, 15, 20, 0, tzinfo=timezone.utc),
        end_date=datetime(2026, 7, 15, 23, 30, tzinfo=timezone.utc),
        max_capacity=80000,
        status=EventStatus.PUBLISHED,
        created_by=SYSTEM_USER_ID,
    ),
    Event(
        id=uuid.UUID("11111111-0000-0000-0000-000000000002"),
        slug="festival-zenith-paris-2026",
        name="Festival Zénith Paris",
        description="Un festival incontournable au Zénith de Paris.",
        venue_id=ZENITH_PARIS_ID,
        start_date=datetime(2026, 9, 5, 19, 0, tzinfo=timezone.utc),
        end_date=datetime(2026, 9, 5, 23, 0, tzinfo=timezone.utc),
        max_capacity=6300,
        status=EventStatus.PUBLISHED,
        created_by=SYSTEM_USER_ID,
    ),
]


def seed():
    create_db_and_tables()

    with next(get_session()) as session:
        if session.exec(select(Venue)).all():
            print("Database already seeded, skipping.")
            return

        for venue in VENUES:
            session.add(venue)
        session.commit()

        for zone in ZONES:
            session.add(zone)
        session.commit()

        for seat in SEATS:
            session.add(seat)
        session.commit()

        for event in EVENTS:
            session.add(event)
        session.commit()

    print(f"Seeded {len(VENUES)} venues, {len(ZONES)} zones, {len(SEATS)} seats, {len(EVENTS)} events.")


if __name__ == "__main__":
    seed()
