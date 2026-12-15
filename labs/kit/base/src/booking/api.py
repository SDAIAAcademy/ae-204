"""The HTTP surface of the booking service, kept free of any web framework.

`Api.handle` takes a method, a path, a parsed JSON body, headers and a query, and
returns a status and a JSON-ready dict. `server.py` wraps it in a real HTTP server;
the tests call it directly.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import date
from typing import Any

from . import auth, notices, reports
from .errors import BookingError, NotFound, ValidationError
from .models import Booking, Venue, VenueKind, sar
from .pricing import Quote
from .service import BookingService
from .timeslots import Slot
from .validation import parse_booking_request

Answer = tuple[int, dict[str, Any]]
Handler = Callable[..., Answer]


def venue_json(venue: Venue) -> dict[str, Any]:
    return {
        "id": venue.id,
        "name": venue.name,
        "name_ar": venue.name_ar,
        "kind": venue.kind.value,
        "district": venue.district,
        "capacity": venue.capacity,
        "hourly_rate_sar": sar(venue.hourly_rate),
        "opens": venue.opens.strftime("%H:%M"),
        "closes": venue.closes.strftime("%H:%M"),
    }


def booking_json(booking: Booking) -> dict[str, Any]:
    return {
        "id": booking.id,
        "venue_id": booking.venue_id,
        "customer_id": booking.customer_id,
        "start": booking.start.isoformat(timespec="minutes"),
        "end": booking.end.isoformat(timespec="minutes"),
        "attendees": booking.attendees,
        "purpose": booking.purpose,
        "status": booking.status.value,
        "total_sar": sar(booking.total),
        "deposit_sar": sar(booking.deposit),
    }


def quote_json(quote: Quote) -> dict[str, Any]:
    return {name + "_sar": sar(value) for name, value in vars(quote).items()}


def slot_json(slot: Slot) -> dict[str, str]:
    return {"start": slot.start.strftime("%H:%M"), "end": slot.end.strftime("%H:%M")}


class Api:
    def __init__(self, service: BookingService, staff_key: str = "") -> None:
        self.service = service
        self.staff_key = staff_key
        self.routes: list[tuple[str, re.Pattern[str], Handler]] = [
            ("GET", re.compile(r"^/health$"), self.health),
            ("GET", re.compile(r"^/venues$"), self.list_venues),
            ("GET", re.compile(r"^/venues/(?P<venue_id>[\w-]+)$"), self.get_venue),
            ("GET", re.compile(r"^/venues/(?P<venue_id>[\w-]+)/availability$"), self.availability),
            ("POST", re.compile(r"^/quotes$"), self.make_quote),
            ("POST", re.compile(r"^/bookings$"), self.create_booking),
            ("GET", re.compile(r"^/bookings/(?P<booking_id>[\w-]+)$"), self.get_booking),
            ("POST", re.compile(r"^/bookings/(?P<booking_id>[\w-]+)/confirm$"), self.confirm_booking),
            ("POST", re.compile(r"^/bookings/(?P<booking_id>[\w-]+)/cancel$"), self.cancel_booking),
            ("GET", re.compile(r"^/reports/utilisation$"), self.utilisation),
        ]

    def handle(
        self,
        method: str,
        path: str,
        body: object = None,
        headers: dict[str, str] | None = None,
        query: dict[str, str] | None = None,
    ) -> Answer:
        """Find the route, call it, and turn any BookingError into its JSON answer."""
        for route_method, pattern, handler in self.routes:
            match = pattern.match(path)
            if match and route_method == method:
                try:
                    return handler(body=body, headers=headers or {}, query=query or {}, **match.groupdict())
                except BookingError as error:
                    return error.status, error.as_dict()
        return 404, NotFound(f"no route {method} {path}").as_dict()

    # handlers --------------------------------------------------------------

    def health(self, **_: Any) -> Answer:
        return 200, {"status": "ok"}

    def list_venues(self, query: dict[str, str], **_: Any) -> Answer:
        kind = query.get("kind")
        if kind is not None and kind not in [k.value for k in VenueKind]:
            raise ValidationError([f"kind: one of {', '.join(k.value for k in VenueKind)}"])
        venues = self.service.venues(VenueKind(kind) if kind else None)
        return 200, {"venues": [venue_json(v) for v in venues]}

    def get_venue(self, venue_id: str, **_: Any) -> Answer:
        return 200, venue_json(self.service.venue(venue_id))

    def availability(self, venue_id: str, query: dict[str, str], **_: Any) -> Answer:
        try:
            day = date.fromisoformat(query.get("date", ""))
        except ValueError:
            raise ValidationError(["date: an ISO date is required, such as 2026-11-08"]) from None
        slots = self.service.availability(venue_id, day)
        return 200, {"venue_id": venue_id, "date": day.isoformat(), "free": [slot_json(s) for s in slots]}

    def make_quote(self, body: object, **_: Any) -> Answer:
        return 200, quote_json(self.service.quote(parse_booking_request(body)))

    def create_booking(self, body: object, **_: Any) -> Answer:
        request = parse_booking_request(body)
        booking = self.service.create(request)
        venue = self.service.venue(booking.venue_id)
        customer = self.service.customer(booking.customer_id)
        answer = booking_json(booking)
        answer["notice"] = notices.confirmation(booking, venue, customer, request.lang)
        return 201, answer

    def get_booking(self, booking_id: str, **_: Any) -> Answer:
        return 200, booking_json(self.service.booking(booking_id))

    def confirm_booking(self, booking_id: str, headers: dict[str, str], **_: Any) -> Answer:
        auth.require_staff(headers, self.staff_key)
        return 200, booking_json(self.service.confirm(booking_id))

    def cancel_booking(self, booking_id: str, body: object, **_: Any) -> Answer:
        lang = body.get("lang", "ar") if isinstance(body, dict) else "ar"
        booking, refund = self.service.cancel(booking_id)
        answer = booking_json(booking)
        answer["refund_sar"] = sar(refund)
        answer["notice"] = notices.cancellation(booking, refund, str(lang))
        return 200, answer

    def utilisation(self, headers: dict[str, str], query: dict[str, str], **_: Any) -> Answer:
        auth.require_staff(headers, self.staff_key)
        match = re.match(r"^(\d{4})-(\d{2})$", query.get("month", ""))
        if not match or not 1 <= int(match.group(2)) <= 12:
            raise ValidationError(["month: required as YYYY-MM"])
        usage = reports.utilisation(self.service.store, int(match.group(1)), int(match.group(2)))
        return 200, {"month": match.group(0), "csv": reports.to_csv(usage)}
