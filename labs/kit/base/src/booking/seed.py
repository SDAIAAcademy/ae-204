"""Synthetic data for development and tests: venues, customers and a first week of bookings.

Nothing here is real. Individual customers carry coded labels, not names, and phone numbers are not assigned.
The data is fixed, so every run and every test sees the same rows. "Today" for the seed
is Sunday 1 November 2026.
"""

from __future__ import annotations

from datetime import datetime, time

from .models import Customer, CustomerKind, Venue, VenueKind
from .service import BookingService
from .store import Store
from .validation import BookingRequest

TODAY = datetime(2026, 11, 1, 9, 0)

VENUES = [
    Venue("V-01", "Large Community Hall", "القاعة المجتمعية الكبرى", VenueKind.HALL, "District D-01", 300, 40000, time(8), time(23)),
    Venue("V-02", "Medium Hall", "القاعة المتوسطة", VenueKind.HALL, "District D-02", 180, 28000, time(8), time(23)),
    Venue("V-03", "Small Hall", "القاعة الصغرى", VenueKind.HALL, "District D-03", 80, 15000, time(8), time(22)),
    Venue("V-04", "Football Court", "ملعب كرة القدم", VenueKind.COURT, "District D-01", 30, 12000, time(6), time(23)),
    Venue("V-05", "Padel Court", "ملعب البادل", VenueKind.COURT, "District D-02", 8, 9000, time(6), time(23)),
    Venue("V-06", "Basketball Court", "ملعب كرة السلة", VenueKind.COURT, "District D-03", 24, 8000, time(6), time(22)),
    Venue("V-07", "Meeting Room 1", "غرفة الاجتماعات 1", VenueKind.MEETING_ROOM, "District D-01", 12, 6000, time(8), time(20)),
    Venue("V-08", "Meeting Room 2", "غرفة الاجتماعات 2", VenueKind.MEETING_ROOM, "District D-02", 20, 8000, time(8), time(20)),
    Venue("V-09", "Training Room", "قاعة التدريب", VenueKind.MEETING_ROOM, "District D-03", 35, 11000, time(8), time(21)),
    Venue("V-10", "Exhibition Space", "ساحة المعارض", VenueKind.EXHIBITION, "District D-04", 500, 55000, time(9), time(23)),
]

CUSTOMERS = [
    Customer("C-01", "Customer C-01", CustomerKind.INDIVIDUAL, "0500000101"),
    Customer("C-02", "Customer C-02", CustomerKind.INDIVIDUAL, "0500000102"),
    Customer("C-03", "Events Company C-03", CustomerKind.COMPANY, "0500000103"),
    Customer("C-04", "Charity Association C-04", CustomerKind.CHARITY, "0500000104"),
    Customer("C-05", "District Council D-03", CustomerKind.GOVERNMENT, "0500000105"),
    Customer("C-06", "Training Centre C-06", CustomerKind.COMPANY, "0500000106"),
]

# venue, customer, day of November 2026, start hour, end hour, attendees, purpose
BOOKINGS = [
    ("V-01", "C-03", 5, 18, 22, 220, "Product launch"),
    ("V-01", "C-04", 6, 16, 21, 150, "Charity dinner"),
    ("V-02", "C-01", 6, 19, 23, 120, "Family gathering"),
    ("V-03", "C-05", 3, 9, 12, 60, "Council meeting"),
    ("V-04", "C-02", 2, 20, 22, 14, "Football"),
    ("V-04", "C-01", 3, 20, 22, 14, "Football"),
    ("V-05", "C-02", 4, 18, 19, 4, "Padel"),
    ("V-07", "C-06", 2, 9, 12, 10, "Interviews"),
    ("V-07", "C-06", 2, 13, 16, 10, "Interviews"),
    ("V-08", "C-03", 4, 10, 12, 16, "Planning"),
    ("V-09", "C-06", 8, 9, 17, 30, "Course day"),
    ("V-09", "C-06", 9, 9, 17, 30, "Course day"),
    ("V-10", "C-03", 12, 10, 22, 400, "Trade exhibition"),
    ("V-10", "C-04", 14, 16, 22, 90, "Handicraft market"),
]

CONFIRMED = ("B-0001", "B-0002", "B-0004", "B-0008", "B-0011", "B-0013")
CANCELLED = ("B-0006",)


def load(store: Store) -> None:
    """Fill an empty store with the venues, the customers and the bookings above."""
    for venue in VENUES:
        store.add_venue(venue)
    for customer in CUSTOMERS:
        store.add_customer(customer)
    service = BookingService(store, clock=lambda: TODAY)
    for venue_id, customer_id, day, start, end, attendees, purpose in BOOKINGS:
        service.create(
            BookingRequest(
                venue_id,
                customer_id,
                datetime(2026, 11, day, start),
                datetime(2026, 11, day, end),
                attendees,
                purpose,
            ),
            actor="seed",
        )
    for booking_id in CONFIRMED:
        service.confirm(booking_id, actor="seed")
    for booking_id in CANCELLED:
        service.cancel(booking_id, actor="seed")
