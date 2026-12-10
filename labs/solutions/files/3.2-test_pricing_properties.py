"""Properties of the price of any booking, and the boundaries the example tests left out."""

from datetime import datetime, timedelta

from hypothesis import given, settings
from hypothesis import strategies as st

from hajz import seed
from hajz.models import CustomerKind
from hajz.pricing import pct, quote
from hajz.timeslots import Slot

HALL = seed.VENUES[0]  # SAR 400 an hour
venues = st.sampled_from(seed.VENUES)
kinds = st.sampled_from(list(CustomerKind))
attendees = st.integers(min_value=1, max_value=500)

# The same examples on every run, so a mutation score can be compared between runs.
settings.register_profile("lab", max_examples=60, deadline=None, derandomize=True)
settings.load_profile("lab")


@st.composite
def slots(draw: st.DrawFn) -> Slot:
    """Any slot of November 2026 on the half-hour grid, between 06:00 and 23:00."""
    day = draw(st.integers(min_value=2, max_value=28))
    start = draw(st.integers(min_value=12, max_value=44))  # half hours since midnight
    length = draw(st.integers(min_value=1, max_value=46 - start))
    begin = datetime(2026, 11, day) + timedelta(minutes=30 * start)
    return Slot(begin, begin + timedelta(minutes=30 * length))


def slot(day: int, start: float, end: float) -> Slot:
    midnight = datetime(2026, 11, day)
    return Slot(midnight + timedelta(hours=start), midnight + timedelta(hours=end))


@given(venues, kinds, slots(), attendees)
def test_no_price_is_negative_and_no_discount_exceeds_the_hire(venue, kind, when, people):
    price = quote(venue, kind, when, people)
    assert price.total >= 0
    assert 0 <= price.deposit <= price.total
    assert 0 <= price.discount <= price.base + price.weekend + price.peak


@given(venues, kinds, slots(), attendees)
def test_the_parts_add_up(venue, kind, when, people):
    price = quote(venue, kind, when, people)
    net = price.base + price.weekend + price.peak - price.discount + price.cleaning
    assert price.vat == pct(net, 1500)
    assert price.total == net + price.vat
    assert price.base == venue.hourly_rate * when.minutes // 60


@given(venues, slots(), attendees)
def test_a_government_body_pays_the_cleaning_fee_and_nothing_else(venue, when, people):
    price = quote(venue, CustomerKind.GOVERNMENT, when, people)
    assert price.total == price.cleaning + pct(price.cleaning, 1500)


@given(venues, slots(), attendees)
def test_a_charity_never_pays_more_than_a_company(venue, when, people):
    assert quote(venue, CustomerKind.CHARITY, when, people).total <= quote(venue, CustomerKind.COMPANY, when, people).total


# Boundaries: one example on each side.


def test_long_discount_starts_at_exactly_six_hours():
    assert quote(HALL, CustomerKind.COMPANY, slot(10, 9, 15), 50).discount == 24000
    assert quote(HALL, CustomerKind.COMPANY, slot(10, 9, 14.5), 50).discount == 0


def test_long_discount_applies_to_what_a_charity_pays():
    price = quote(HALL, CustomerKind.CHARITY, slot(10, 9, 16), 50)
    assert price.discount == 140000 + 14000  # half of the hire, then 10% of the other half


def test_peak_ends_at_22():
    assert quote(HALL, CustomerKind.COMPANY, slot(10, 21, 23), 50).peak == 8000  # one peak hour of two
    assert quote(HALL, CustomerKind.COMPANY, slot(10, 21.5, 23), 50).peak == 4000  # half an hour of peak


def test_cleaning_fee_starts_above_100_attendees():
    assert quote(HALL, CustomerKind.COMPANY, slot(10, 9, 12), 100).cleaning == 0
    assert quote(HALL, CustomerKind.COMPANY, slot(10, 9, 12), 101).cleaning == 15000


def test_peak_surcharge_reaches_the_total():
    price = quote(HALL, CustomerKind.COMPANY, slot(10, 15, 19), 50)
    assert price.total == pct(160000 + 16000, 11500)
