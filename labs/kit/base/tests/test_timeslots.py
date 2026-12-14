from datetime import date, datetime, time

import pytest

from booking.timeslots import (
    Slot,
    free_slots,
    grid_starts,
    is_holiday,
    is_weekend,
    minutes_in_window,
    on_grid,
    overlaps,
    within_hours,
)


def slot(start_hour: float, end_hour: float, day: int = 10) -> Slot:
    def at(hour: float) -> datetime:
        return datetime(2026, 11, day, int(hour), int(round((hour % 1) * 60)))

    return Slot(at(start_hour), at(end_hour))


def test_slot_must_end_after_start():
    with pytest.raises(ValueError):
        slot(10, 10)


def test_minutes():
    assert slot(9, 11.5).minutes == 150


def test_overlap_inside():
    assert overlaps(slot(9, 12), slot(10, 11))


def test_overlap_partial():
    assert overlaps(slot(9, 11), slot(10, 12))


def test_no_overlap_apart():
    assert not overlaps(slot(9, 10), slot(11, 12))


def test_on_grid():
    assert on_grid(datetime(2026, 11, 10, 9, 30))
    assert not on_grid(datetime(2026, 11, 10, 9, 15))


def test_weekend_is_friday_and_saturday():
    assert is_weekend(date(2026, 11, 6))
    assert is_weekend(date(2026, 11, 7))
    assert not is_weekend(date(2026, 11, 5))
    assert not is_weekend(date(2026, 11, 8))


def test_holiday():
    assert is_holiday(date(2027, 2, 22))
    assert not is_holiday(date(2026, 11, 10))


def test_within_hours():
    assert within_hours(slot(8, 10), time(8), time(22))
    assert not within_hours(slot(7, 9), time(8), time(22))
    assert not within_hours(slot(21, 22.5), time(8), time(22))


def test_minutes_in_window():
    assert minutes_in_window(slot(15, 19), time(17), time(22)) == 120
    assert minutes_in_window(slot(9, 12), time(17), time(22)) == 0
    assert minutes_in_window(slot(18, 23), time(17), time(22)) == 240


def test_free_slots_between_bookings():
    free = free_slots(date(2026, 11, 10), time(8), time(20), [slot(13, 16), slot(9, 12)])
    assert [(s.start.hour, s.end.hour) for s in free] == [(8, 9), (12, 13), (16, 20)]


def test_free_slots_empty_day():
    free = free_slots(date(2026, 11, 10), time(8), time(20), [])
    assert [(s.start.hour, s.end.hour) for s in free] == [(8, 20)]


def test_grid_starts():
    starts = grid_starts(slot(9, 11), 90)
    assert [s.strftime("%H:%M") for s in starts] == ["09:00", "09:30"]
