import pytest

from booking.errors import ValidationError
from booking.validation import parse_booking_request, valid_phone
from conftest import booking_payload


def test_valid_request():
    request = parse_booking_request(booking_payload())
    assert request.venue_id == "V-05"
    assert request.start.hour == 10
    assert request.lang == "en"


def test_body_must_be_an_object():
    with pytest.raises(ValidationError):
        parse_booking_request(["V-05"])


def test_every_problem_is_listed():
    with pytest.raises(ValidationError) as caught:
        parse_booking_request({"venue_id": "", "start": "2026-11-10T10:00", "end": "2026-11-10T09:00"})
    assert len(caught.value.fields) == 4


def test_offsets_are_refused():
    with pytest.raises(ValidationError) as caught:
        parse_booking_request(booking_payload(start="2026-11-10T10:00+03:00"))
    assert "start" in caught.value.fields[0]


def test_true_is_not_a_number_of_attendees():
    with pytest.raises(ValidationError):
        parse_booking_request(booking_payload(attendees=True))


def test_phone_format():
    assert valid_phone("0500000101")
    assert not valid_phone("500000101")
