from datetime import datetime, timedelta

import pytest

from booking import seed
from booking.errors import PolicyError
from booking.models import Booking, CustomerKind, Status
from booking.policy import check_booking, refund_for
from booking.timeslots import Slot

NOW = seed.TODAY
HALL = seed.VENUES[0]
COURT = seed.VENUES[4]
ROOM = seed.VENUES[6]


def refused(venue, start: datetime, end: datetime, attendees: int = 4) -> str:
    with pytest.raises(PolicyError) as caught:
        check_booking(venue, Slot(start, end), attendees, NOW)
    return caught.value.code


def test_valid_booking_passes():
    check_booking(COURT, Slot(datetime(2026, 11, 10, 10), datetime(2026, 11, 10, 12)), 4, NOW)


def test_off_grid():
    assert refused(COURT, datetime(2026, 11, 10, 10, 15), datetime(2026, 11, 10, 12)) == "off_grid"


def test_outside_hours():
    assert refused(ROOM, datetime(2026, 11, 10, 19), datetime(2026, 11, 10, 21)) == "outside_hours"


def test_too_short():
    assert refused(COURT, datetime(2026, 11, 10, 10), datetime(2026, 11, 10, 10, 30)) == "too_short"


def test_too_long_for_a_court():
    assert refused(COURT, datetime(2026, 11, 10, 10), datetime(2026, 11, 10, 15)) == "too_long"


def test_hall_needs_a_day_of_notice():
    assert refused(HALL, datetime(2026, 11, 1, 18), datetime(2026, 11, 1, 20), 50) == "too_soon"


def test_court_needs_two_hours_of_notice():
    assert refused(COURT, datetime(2026, 11, 1, 10), datetime(2026, 11, 1, 11)) == "too_soon"


def test_too_far_ahead():
    assert refused(COURT, datetime(2027, 3, 1, 10), datetime(2027, 3, 1, 11)) == "too_far"


def test_holiday():
    assert refused(COURT, datetime(2026, 9, 23, 10), datetime(2026, 9, 23, 11)) == "holiday"


def test_over_capacity():
    assert refused(COURT, datetime(2026, 11, 10, 10), datetime(2026, 11, 10, 12), 9) == "over_capacity"


def booking(start: datetime, deposit: int = 20000) -> Booking:
    return Booking("B-9999", "V-01", "C-01", start, start + timedelta(hours=2), 50, "", Status.CONFIRMED, 100000, deposit, NOW)


def test_full_refund_with_long_notice():
    assert refund_for(booking(NOW + timedelta(days=5)), CustomerKind.INDIVIDUAL, NOW) == 20000


def test_half_refund_between_one_and_three_days():
    assert refund_for(booking(NOW + timedelta(hours=48)), CustomerKind.INDIVIDUAL, NOW) == 10000


def test_no_refund_inside_a_day():
    assert refund_for(booking(NOW + timedelta(hours=5)), CustomerKind.INDIVIDUAL, NOW) == 0


def test_government_always_refunded():
    assert refund_for(booking(NOW + timedelta(hours=5)), CustomerKind.GOVERNMENT, NOW) == 20000
