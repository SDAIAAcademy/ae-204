from datetime import datetime, timedelta

import pytest

from mawqif import PermitError, Zone, fee, is_valid, issue, normalise_plate, overstay_minutes

START = datetime(2026, 11, 10, 18, 0)
END = datetime(2026, 11, 10, 21, 0)


def test_plate_is_normalised():
    assert normalise_plate("abc 1234") == "ABC1234"


def test_malformed_plate_is_refused():
    with pytest.raises(PermitError):
        normalise_plate("AB 12345")


def test_permit_has_a_margin():
    permit = issue("ABC 1234", "V-01", START, END)
    assert permit.valid_from == START - timedelta(minutes=30)
    assert permit.valid_until == END + timedelta(minutes=30)


def test_permit_is_for_one_venue():
    permit = issue("ABC 1234", "V-01", START, END)
    assert is_valid(permit, "V-01", START)
    assert not is_valid(permit, "V-02", START)


def test_permit_ends():
    permit = issue("ABC 1234", "V-01", START, END)
    assert not is_valid(permit, "V-01", END + timedelta(hours=2))


def test_two_hours_are_free():
    assert fee(90) == 0


def test_fee_per_started_hour():
    assert fee(200) == 1000


def test_fee_is_capped():
    assert fee(1000) == 3000


def test_accessible_parking_is_free():
    assert fee(600, Zone.ACCESSIBLE) == 0


def test_overstay():
    permit = issue("ABC 1234", "V-01", START, END)
    assert overstay_minutes(permit, END + timedelta(minutes=75)) == 45
    assert overstay_minutes(permit, END) == 0
