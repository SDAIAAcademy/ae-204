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
    Venue("V-01", "Al-Rawdah Community Hall", "قاعة الروضة المجتمعية", VenueKind.HALL, "Al-Rawdah", 300, 40000, time(8), time(23)),
    Venue("V-02", "Al-Nakheel Hall", "قاعة النخيل", VenueKind.HALL, "Al-Nakheel", 180, 28000, time(8), time(23)),
    Venue("V-03", "Al-Salam Small Hall", "قاعة السلام الصغرى", VenueKind.HALL, "Al-Salam", 80, 15000, time(8), time(22)),
    Venue("V-04", "Al-Rawdah Football Court", "ملعب الروضة لكرة القدم", VenueKind.COURT, "Al-Rawdah", 30, 12000, time(6), time(23)),
    Venue("V-05", "Al-Nakheel Padel Court", "ملعب النخيل للبادل", VenueKind.COURT, "Al-Nakheel", 8, 9000, time(6), time(23)),
    Venue("V-06", "Al-Salam Basketball Court", "ملعب السلام لكرة السلة", VenueKind.COURT, "Al-Salam", 24, 8000, time(6), time(22)),
    Venue("V-07", "Meeting Room Najd", "غرفة اجتماعات نجد", VenueKind.MEETING_ROOM, "Al-Rawdah", 12, 6000, time(8), time(20)),
    Venue("V-08", "Meeting Room Hijaz", "غرفة اجتماعات الحجاز", VenueKind.MEETING_ROOM, "Al-Nakheel", 20, 8000, time(8), time(20)),
    Venue("V-09", "Training Room Asir", "قاعة تدريب عسير", VenueKind.MEETING_ROOM, "Al-Salam", 35, 11000, time(8), time(21)),
    Venue("V-10", "Al-Waha Exhibition Space", "ساحة الواحة للمعارض", VenueKind.EXHIBITION, "Al-Waha", 500, 55000, time(9), time(23)),
]

CUSTOMERS = [
    Customer("C-01", "Customer C-01", CustomerKind.INDIVIDUAL, "0500000101"),
    Customer("C-02", "Customer C-02", CustomerKind.INDIVIDUAL, "0500000102"),
    Customer("C-03", "Rawasi Events Company", CustomerKind.COMPANY, "0500000103"),
    Customer("C-04", "Ataa Charity Association", CustomerKind.CHARITY, "0500000104"),
    Customer("C-05", "Al-Salam District Council", CustomerKind.GOVERNMENT, "0500000105"),
    Customer("C-06", "Bina Training Centre", CustomerKind.COMPANY, "0500000106"),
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
