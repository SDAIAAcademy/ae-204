"""Monthly reports for the unit: how much each venue was used and what it earned."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass

from .models import Status
from .store import Store


@dataclass(frozen=True)
class VenueUsage:
    venue_id: str
    name: str
    bookings: int
    hours: float
    revenue: int  # halalas, confirmed bookings only
    cancelled: int


def utilisation(store: Store, year: int, month: int) -> list[VenueUsage]:
    """One row per venue, venues without bookings included, ordered by venue id."""
    rows: dict[str, list[float]] = {venue.id: [0, 0.0, 0, 0] for venue in store.venues()}
    for booking in store.bookings_in_month(year, month):
        row = rows[booking.venue_id]
        if booking.status is Status.CANCELLED:
            row[3] += 1
            continue
        row[0] += 1
        row[1] += (booking.end - booking.start).total_seconds() / 3600
        if booking.status is Status.CONFIRMED:
            row[2] += booking.total
    names = {venue.id: venue.name for venue in store.venues()}
    return [
        VenueUsage(venue_id, names[venue_id], int(row[0]), row[1], int(row[2]), int(row[3]))
        for venue_id, row in sorted(rows.items())
    ]


def to_csv(usage: list[VenueUsage]) -> str:
    """The report as CSV text. It holds no personal data: venues and totals only."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["venue_id", "name", "bookings", "hours", "revenue_sar", "cancelled"])
    for row in usage:
        writer.writerow(
            [row.venue_id, row.name, row.bookings, f"{row.hours:.1f}", f"{row.revenue / 100:.2f}", row.cancelled]
        )
    return out.getvalue()
