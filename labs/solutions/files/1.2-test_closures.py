"""Acceptance tests of specs/closures.md, written before the feature exists."""

from conftest import STAFF_KEY, booking_payload

CLOSURE = {"first_day": "2026-11-15", "last_day": "2026-11-17", "reason": "Floor repair"}
STAFF = {"X-Api-Key": STAFF_KEY}


def close(api, body=CLOSURE, headers=STAFF):
    return api.handle("POST", "/venues/V-05/closures", body, headers=headers)


def book(api, day: str, venue: str = "V-05"):
    return api.handle("POST", "/bookings", booking_payload(venue_id=venue, start=f"{day}T10:00", end=f"{day}T12:00"))


def test_staff_close_a_venue(api):
    status, answer = close(api)
    assert status == 201
    assert answer == {"venue_id": "V-05", **CLOSURE}


def test_ac1_a_closed_day_takes_no_booking(api):
    close(api)
    status, answer = book(api, "2026-11-16")
    assert (status, answer["error"]) == (422, "venue_closed")


def test_ac1_the_first_and_the_last_day_are_closed(api):
    close(api)
    assert book(api, "2026-11-15")[0] == 422
    assert book(api, "2026-11-17")[0] == 422


def test_ac2_a_closed_day_shows_no_free_slot(api):
    close(api)
    status, answer = api.handle("GET", "/venues/V-05/availability", query={"date": "2026-11-15"})
    assert (status, answer["free"]) == (200, [])


def test_ac3_the_days_around_the_closure_are_open(api):
    close(api)
    assert book(api, "2026-11-14")[0] == 201
    assert book(api, "2026-11-18")[0] == 201


def test_ac3_another_venue_is_open(api):
    close(api)
    assert book(api, "2026-11-16", venue="V-04")[0] == 201


def test_ac4_only_staff_close_a_venue(api):
    status, answer = close(api, headers={})
    assert (status, answer["error"]) == (403, "forbidden")
    assert book(api, "2026-11-16")[0] == 201


def test_a_closure_that_ends_before_it_starts_is_invalid(api):
    status, answer = close(api, body={**CLOSURE, "last_day": "2026-11-14"})
    assert (status, answer["error"]) == (400, "invalid")
