from datetime import date, datetime

import pytest

from booking.errors import Conflict, NotFound, PolicyError
from booking.models import Status
from booking.validation import BookingRequest


def request(venue="V-05", customer="C-02", day=10, start=10, end=12, attendees=4) -> BookingRequest:
    return BookingRequest(venue, customer, datetime(2026, 11, day, start), datetime(2026, 11, day, end), attendees, "Padel")


def test_seed_loaded(service):
    assert len(service.venues()) == 10
    assert service.booking("B-0001").status is Status.CONFIRMED
    assert service.booking("B-0006").status is Status.CANCELLED


def test_create_stores_a_pending_booking(service):
    booking = service.create(request())
    assert booking.id == "B-0015"
    assert booking.status is Status.PENDING
    assert booking.total == 20700
    assert service.booking("B-0015") == booking


def test_create_unknown_venue(service):
    with pytest.raises(NotFound):
        service.create(request(venue="V-99"))


def test_create_refuses_overlap(service):
    with pytest.raises(Conflict):
        service.create(request(venue="V-07", customer="C-06", day=2, start=11, end=14, attendees=5))


def test_cancelled_booking_frees_its_slot(service):
    booking = service.create(request(venue="V-04", customer="C-02", day=3, start=20, end=22, attendees=10))
    assert booking.status is Status.PENDING


def test_create_applies_policy(service):
    with pytest.raises(PolicyError) as caught:
        service.create(request(attendees=20))
    assert caught.value.code == "over_capacity"


def test_availability_lists_gaps(service):
    free = service.availability("V-07", date(2026, 11, 2))
    assert [(s.start.hour, s.end.hour) for s in free] == [(8, 9), (12, 13), (16, 20)]


def test_availability_ignores_cancelled(service):
    free = service.availability("V-04", date(2026, 11, 3))
    assert [(s.start.hour, s.end.hour) for s in free] == [(6, 23)]


def test_confirm_then_cancel_refunds_deposit(service):
    booking = service.create(request())
    service.confirm(booking.id)
    cancelled, refund = service.cancel(booking.id)
    assert cancelled.status is Status.CANCELLED
    assert refund == booking.deposit


def test_cancel_pending_refunds_nothing(service):
    booking = service.create(request())
    _, refund = service.cancel(booking.id)
    assert refund == 0


def test_cancel_twice_is_refused(service):
    with pytest.raises(PolicyError) as caught:
        service.cancel("B-0006")
    assert caught.value.code == "already_cancelled"


def test_confirm_needs_pending(service):
    with pytest.raises(PolicyError) as caught:
        service.confirm("B-0001")
    assert caught.value.code == "not_pending"


def test_audit_trail(service, store):
    booking = service.create(request())
    service.confirm(booking.id)
    assert [action for _, action, _ in store.audit_of(booking.id)] == ["created", "confirmed"]


def test_bookings_of_customer(service):
    assert [b.id for b in service.bookings_of("C-02")] == ["B-0005", "B-0007"]
