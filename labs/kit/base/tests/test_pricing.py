from datetime import datetime

from booking import seed
from booking.models import CustomerKind
from booking.pricing import cleaning_fee, customer_discount, deposit_for, pct, quote
from booking.timeslots import Slot

HALL = seed.VENUES[0]  # SAR 400 an hour, 300 people
ROOM = seed.VENUES[6]  # SAR 60 an hour, 12 people


def slot(day: int, start: int, end: int) -> Slot:
    return Slot(datetime(2026, 11, day, start), datetime(2026, 11, day, end))


def test_pct_rounds_half_up():
    assert pct(10000, 1500) == 1500
    assert pct(333, 1500) == 50  # 49.95 rounds up
    assert pct(3, 5000) == 2  # 1.5 rounds up


def test_weekday_morning_has_no_surcharge():
    price = quote(HALL, CustomerKind.COMPANY, slot(10, 9, 12), 50)
    assert (price.base, price.weekend, price.peak) == (120000, 0, 0)
    assert price.vat == 18000
    assert price.total == 138000


def test_weekend_surcharge():
    price = quote(HALL, CustomerKind.COMPANY, slot(6, 9, 12), 50)  # Friday
    assert price.weekend == 30000
    assert price.total == 172500


def test_peak_surcharge_only_on_peak_hours():
    price = quote(HALL, CustomerKind.COMPANY, slot(10, 15, 19), 50)
    assert price.base == 160000
    assert price.peak == 16000  # two of the four hours are after 17:00


def test_charity_pays_half():
    price = quote(HALL, CustomerKind.CHARITY, slot(10, 9, 12), 50)
    assert price.discount == 60000
    assert price.total == 69000


def test_government_pays_no_hire_but_pays_cleaning():
    price = quote(HALL, CustomerKind.GOVERNMENT, slot(10, 9, 12), 150)
    assert price.discount == 120000
    assert price.cleaning == 15000
    assert price.total == 17250


def test_cleaning_fee_only_for_large_events_in_large_spaces():
    assert cleaning_fee(HALL, 150) == 15000
    assert cleaning_fee(HALL, 80) == 0
    assert cleaning_fee(ROOM, 150) == 0


def test_customer_discount_for_others_is_zero():
    assert customer_discount(CustomerKind.INDIVIDUAL, 50000) == 0
    assert customer_discount(CustomerKind.COMPANY, 50000) == 0


def test_deposit_is_a_fifth_with_a_minimum():
    assert deposit_for(138000) == 27600
    assert deposit_for(20000) == 10000


def test_deposit_never_exceeds_total():
    assert deposit_for(6900) == 6900
    assert deposit_for(0) == 0
