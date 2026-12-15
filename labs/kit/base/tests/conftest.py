from __future__ import annotations

from datetime import datetime

import pytest

from booking import seed
from booking.api import Api
from booking.service import BookingService
from booking.store import Store

STAFF_KEY = "test-staff-key"


@pytest.fixture
def store() -> Store:
    """A fresh in-memory database with the synthetic data."""
    store = Store(":memory:")
    seed.load(store)
    return store


@pytest.fixture
def now() -> datetime:
    return seed.TODAY


@pytest.fixture
def service(store: Store, now: datetime) -> BookingService:
    return BookingService(store, clock=lambda: now)


@pytest.fixture
def api(service: BookingService) -> Api:
    return Api(service, staff_key=STAFF_KEY)


def booking_payload(**changes: object) -> dict[str, object]:
    """A valid request for the padel court on Tuesday 10 November 2026."""
    payload: dict[str, object] = {
        "venue_id": "V-05",
        "customer_id": "C-02",
        "start": "2026-11-10T10:00",
        "end": "2026-11-10T12:00",
        "attendees": 4,
        "purpose": "Padel",
        "lang": "en",
    }
    payload.update(changes)
    return payload
