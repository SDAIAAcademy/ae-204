"""The booking rules of the unit: when a booking is allowed and what a cancellation refunds."""

from __future__ import annotations

from datetime import datetime, timedelta

from .errors import PolicyError
from .models import Booking, CustomerKind, Venue, VenueKind
from .timeslots import Slot, is_holiday, on_grid, same_day, within_hours

MAX_AHEAD = timedelta(days=90)
MIN_LEAD = {
    VenueKind.HALL: timedelta(hours=24),
    VenueKind.EXHIBITION: timedelta(hours=24),
    VenueKind.COURT: timedelta(hours=2),
    VenueKind.MEETING_ROOM: timedelta(hours=2),
}
MAX_HOURS = {
    VenueKind.HALL: 12,
    VenueKind.EXHIBITION: 12,
    VenueKind.COURT: 4,
    VenueKind.MEETING_ROOM: 8,
}
MIN_MINUTES = 60
FULL_REFUND_NOTICE = timedelta(hours=72)
HALF_REFUND_NOTICE = timedelta(hours=24)


def check_booking(venue: Venue, slot: Slot, attendees: int, now: datetime) -> None:
    """Raise PolicyError with a specific code when a rule refuses the booking."""
    if not (on_grid(slot.start) and on_grid(slot.end)):
        raise PolicyError("bookings start and end on the half hour", code="off_grid")
    if not same_day(slot):
        raise PolicyError("a booking starts and ends on the same day", code="spans_days")
    if is_holiday(slot.day):
        raise PolicyError("venues are closed on public holidays", code="holiday")
    if not within_hours(slot, venue.opens, venue.closes):
        raise PolicyError("the venue is closed at that time", code="outside_hours")
    if slot.minutes < MIN_MINUTES:
        raise PolicyError("a booking lasts at least one hour", code="too_short")
    if slot.minutes > MAX_HOURS[venue.kind] * 60:
        raise PolicyError("the booking is longer than this venue allows", code="too_long")
    lead = slot.start - now
    if lead < MIN_LEAD[venue.kind]:
        raise PolicyError("the booking starts too soon", code="too_soon")
    if lead > MAX_AHEAD:
        raise PolicyError("bookings open 90 days ahead", code="too_far")
    if attendees < 1:
        raise PolicyError("a booking needs at least one attendee", code="no_attendees")
    if attendees > venue.capacity:
        raise PolicyError("more attendees than the venue holds", code="over_capacity")


def refund_for(booking: Booking, customer_kind: CustomerKind, now: datetime) -> int:
    """How much of the deposit a cancellation returns, in halalas.

    Government bodies always get the deposit back. Everyone else gets all of it with
    72 hours of notice or more, half of it with 24 hours or more, and nothing after that.
    """
    if customer_kind is CustomerKind.GOVERNMENT:
        return booking.deposit
    notice = booking.start - now
    if notice >= FULL_REFUND_NOTICE:
        return booking.deposit
    if notice >= HALF_REFUND_NOTICE:
        return booking.deposit // 2
    return 0
