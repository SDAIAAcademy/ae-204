"""Ticket 0412: an hour and a half must cost an hour and a half."""

from datetime import datetime

from hajz import seed
from hajz.models import CustomerKind
from hajz.pricing import quote
from hajz.timeslots import Slot

PADEL = seed.VENUES[4]  # V-05, SAR 90 an hour


def test_ninety_minutes_cost_ninety_minutes():
    morning = Slot(datetime(2026, 11, 10, 10, 0), datetime(2026, 11, 10, 11, 30))
    assert quote(PADEL, CustomerKind.INDIVIDUAL, morning, 4).base == 13500
