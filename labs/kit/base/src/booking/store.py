"""Storage in SQLite. Every query is parameterised; nothing is built from user text."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime, time

from .models import Booking, Customer, CustomerKind, Status, Venue, VenueKind

SCHEMA = """
CREATE TABLE IF NOT EXISTS venues (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, name_ar TEXT NOT NULL, kind TEXT NOT NULL,
    district TEXT NOT NULL, capacity INTEGER NOT NULL, hourly_rate INTEGER NOT NULL,
    opens TEXT NOT NULL, closes TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS customers (
    id TEXT PRIMARY KEY, name TEXT NOT NULL, kind TEXT NOT NULL, phone TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS bookings (
    id TEXT PRIMARY KEY, venue_id TEXT NOT NULL REFERENCES venues(id),
    customer_id TEXT NOT NULL REFERENCES customers(id),
    start TEXT NOT NULL, end TEXT NOT NULL, attendees INTEGER NOT NULL,
    purpose TEXT NOT NULL, status TEXT NOT NULL, total INTEGER NOT NULL,
    deposit INTEGER NOT NULL, created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS bookings_by_venue_day ON bookings (venue_id, start);
CREATE TABLE IF NOT EXISTS audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, actor TEXT NOT NULL,
    action TEXT NOT NULL, booking_id TEXT NOT NULL, detail TEXT NOT NULL
);
"""


def _venue(row: sqlite3.Row) -> Venue:
    return Venue(
        id=row["id"],
        name=row["name"],
        name_ar=row["name_ar"],
        kind=VenueKind(row["kind"]),
        district=row["district"],
        capacity=row["capacity"],
        hourly_rate=row["hourly_rate"],
        opens=time.fromisoformat(row["opens"]),
        closes=time.fromisoformat(row["closes"]),
    )


def _customer(row: sqlite3.Row) -> Customer:
    return Customer(row["id"], row["name"], CustomerKind(row["kind"]), row["phone"])


def _booking(row: sqlite3.Row) -> Booking:
    return Booking(
        id=row["id"],
        venue_id=row["venue_id"],
        customer_id=row["customer_id"],
        start=datetime.fromisoformat(row["start"]),
        end=datetime.fromisoformat(row["end"]),
        attendees=row["attendees"],
        purpose=row["purpose"],
        status=Status(row["status"]),
        total=row["total"],
        deposit=row["deposit"],
        created_at=datetime.fromisoformat(row["created_at"]),
    )


class Store:
    """One SQLite database. Pass ":memory:" for tests."""

    def __init__(self, path: str = ":memory:") -> None:
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    # venues and customers -------------------------------------------------

    def add_venue(self, venue: Venue) -> None:
        self.db.execute(
            "INSERT INTO venues VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                venue.id,
                venue.name,
                venue.name_ar,
                venue.kind.value,
                venue.district,
                venue.capacity,
                venue.hourly_rate,
                venue.opens.isoformat(),
                venue.closes.isoformat(),
            ),
        )
        self.db.commit()

    def venue(self, venue_id: str) -> Venue | None:
        row = self.db.execute("SELECT * FROM venues WHERE id = ?", (venue_id,)).fetchone()
        return _venue(row) if row else None

    def venues(self, kind: VenueKind | None = None) -> list[Venue]:
        if kind is None:
            rows = self.db.execute("SELECT * FROM venues ORDER BY id").fetchall()
        else:
            rows = self.db.execute(
                "SELECT * FROM venues WHERE kind = ? ORDER BY id", (kind.value,)
            ).fetchall()
        return [_venue(row) for row in rows]

    def add_customer(self, customer: Customer) -> None:
        self.db.execute(
            "INSERT INTO customers VALUES (?, ?, ?, ?)",
            (customer.id, customer.name, customer.kind.value, customer.phone),
        )
        self.db.commit()

    def customer(self, customer_id: str) -> Customer | None:
        row = self.db.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
        return _customer(row) if row else None

    # bookings -------------------------------------------------------------

    def next_booking_id(self) -> str:
        count = self.db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
        return f"B-{count + 1:04d}"

    def add_booking(self, booking: Booking) -> None:
        self.db.execute(
            "INSERT INTO bookings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                booking.id,
                booking.venue_id,
                booking.customer_id,
                booking.start.isoformat(),
                booking.end.isoformat(),
                booking.attendees,
                booking.purpose,
                booking.status.value,
                booking.total,
                booking.deposit,
                booking.created_at.isoformat(),
            ),
        )
        self.db.commit()

    def booking(self, booking_id: str) -> Booking | None:
        row = self.db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
        return _booking(row) if row else None

    def bookings_on(self, venue_id: str, day: date) -> list[Booking]:
        """Every booking of the venue that starts on the day, cancelled ones included."""
        rows = self.db.execute(
            "SELECT * FROM bookings WHERE venue_id = ? AND substr(start, 1, 10) = ? ORDER BY start",
            (venue_id, day.isoformat()),
        ).fetchall()
        return [_booking(row) for row in rows]

    def bookings_in_month(self, year: int, month: int) -> list[Booking]:
        prefix = f"{year:04d}-{month:02d}"
        rows = self.db.execute(
            "SELECT * FROM bookings WHERE substr(start, 1, 7) = ? ORDER BY start, id", (prefix,)
        ).fetchall()
        return [_booking(row) for row in rows]

    def bookings_of(self, customer_id: str) -> list[Booking]:
        rows = self.db.execute(
            "SELECT * FROM bookings WHERE customer_id = ? ORDER BY start, id", (customer_id,)
        ).fetchall()
        return [_booking(row) for row in rows]

    def set_status(self, booking_id: str, status: Status) -> None:
        self.db.execute("UPDATE bookings SET status = ? WHERE id = ?", (status.value, booking_id))
        self.db.commit()

    # audit ----------------------------------------------------------------

    def add_audit(self, at: datetime, actor: str, action: str, booking_id: str, detail: str) -> None:
        self.db.execute(
            "INSERT INTO audit (at, actor, action, booking_id, detail) VALUES (?, ?, ?, ?, ?)",
            (at.isoformat(), actor, action, booking_id, detail),
        )
        self.db.commit()

    def audit_of(self, booking_id: str) -> list[tuple[str, str, str]]:
        rows = self.db.execute(
            "SELECT actor, action, detail FROM audit WHERE booking_id = ? ORDER BY id", (booking_id,)
        ).fetchall()
        return [(row["actor"], row["action"], row["detail"]) for row in rows]
