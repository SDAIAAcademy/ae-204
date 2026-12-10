"""The booking service: the one place where the rules, the prices and the storage meet."""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, datetime

from . import audit, policy, pricing
from .errors import Conflict, NotFound, PolicyError
from .models import Booking, Customer, Status, Venue, VenueKind
from .pricing import Quote
from .store import Store
from .timeslots import Slot, free_slots, is_holiday, overlaps
from .validation import BookingRequest


class BookingService:
    """Every change to a booking goes through here, so every change is checked and audited."""

    def __init__(self, store: Store, clock: Callable[[], datetime] = datetime.now) -> None:
        self.store = store
        self.clock = clock

    # reading ---------------------------------------------------------------

    def venues(self, kind: VenueKind | None = None) -> list[Venue]:
        return self.store.venues(kind)

    def venue(self, venue_id: str) -> Venue:
        venue = self.store.venue(venue_id)
        if venue is None:
            raise NotFound(f"no venue {venue_id}")
        return venue

    def customer(self, customer_id: str) -> Customer:
        customer = self.store.customer(customer_id)
        if customer is None:
            raise NotFound(f"no customer {customer_id}")
        return customer

    def booking(self, booking_id: str) -> Booking:
        booking = self.store.booking(booking_id)
        if booking is None:
            raise NotFound(f"no booking {booking_id}")
        return booking

    def bookings_of(self, customer_id: str) -> list[Booking]:
        self.customer(customer_id)
        return self.store.bookings_of(customer_id)

    def _taken(self, venue_id: str, day: date) -> list[Slot]:
        """The slots of the day that an active booking holds."""
        return [Slot(b.start, b.end) for b in self.store.bookings_on(venue_id, day) if b.active]

    def availability(self, venue_id: str, day: date) -> list[Slot]:
        """The free slots of a venue on one day. A holiday has none."""
        venue = self.venue(venue_id)
        if is_holiday(day):
            return []
        return free_slots(day, venue.opens, venue.closes, self._taken(venue_id, day))

    def quote(self, request: BookingRequest) -> Quote:
        venue = self.venue(request.venue_id)
        customer = self.customer(request.customer_id)
        return pricing.quote(venue, customer.kind, Slot(request.start, request.end), request.attendees)

    # writing ---------------------------------------------------------------

    def create(self, request: BookingRequest, actor: str = "customer") -> Booking:
        """Check the rules, check the slot, price the booking and store it as pending."""
        venue = self.venue(request.venue_id)
        customer = self.customer(request.customer_id)
        slot = Slot(request.start, request.end)
        now = self.clock()
        policy.check_booking(venue, slot, request.attendees, now)
        for taken in self._taken(venue.id, slot.day):
            if overlaps(slot, taken):
                raise Conflict(f"{venue.id} is taken from {taken.start:%H:%M} to {taken.end:%H:%M}")
        price = pricing.quote(venue, customer.kind, slot, request.attendees)
        booking = Booking(
            id=self.store.next_booking_id(),
            venue_id=venue.id,
            customer_id=customer.id,
            start=slot.start,
            end=slot.end,
            attendees=request.attendees,
            purpose=request.purpose,
            status=Status.PENDING,
            total=price.total,
            deposit=price.deposit,
            created_at=now,
        )
        self.store.add_booking(booking)
        audit.record(self.store, now, actor, "created", booking.id)
        return booking

    def confirm(self, booking_id: str, actor: str = "staff") -> Booking:
        """Mark the deposit as paid. Only a pending booking can be confirmed."""
        booking = self.booking(booking_id)
        if booking.status is not Status.PENDING:
            raise PolicyError(f"booking {booking_id} is {booking.status.value}", code="not_pending")
        self.store.set_status(booking_id, Status.CONFIRMED)
        audit.record(self.store, self.clock(), actor, "confirmed", booking_id)
        return booking.with_status(Status.CONFIRMED)

    def cancel(self, booking_id: str, actor: str = "customer") -> tuple[Booking, int]:
        """Cancel a booking and return it with the refund in halalas.

        A pending booking paid no deposit, so it refunds nothing.
        """
        booking = self.booking(booking_id)
        if booking.status is Status.CANCELLED:
            raise PolicyError(f"booking {booking_id} is already cancelled", code="already_cancelled")
        now = self.clock()
        if booking.start <= now:
            raise PolicyError("a booking that has started cannot be cancelled", code="started")
        refund = 0
        if booking.status is Status.CONFIRMED:
            customer = self.customer(booking.customer_id)
            refund = policy.refund_for(booking, customer.kind, now)
        self.store.set_status(booking_id, Status.CANCELLED)
        audit.record(self.store, now, actor, "cancelled", booking_id, f"refund {refund}")
        return booking.with_status(Status.CANCELLED), refund
