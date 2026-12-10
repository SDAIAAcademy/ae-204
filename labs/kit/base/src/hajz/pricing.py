"""What a booking costs.

All amounts are integer halalas. Percentages are basis points (2500 is 25%) and are
rounded half up to the halala. The order of the calculation is fixed by the tariff
decision of the unit (docs/tariff.md):

    base, then weekend and peak surcharges, then the customer discount,
    then the cleaning fee, then VAT, then the deposit
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import time

from .models import CustomerKind, Venue, VenueKind
from .timeslots import Slot, is_weekend, minutes_in_window

WEEKEND_BP = 2500
PEAK_BP = 2000
PEAK_START = time(17, 0)
PEAK_END = time(22, 0)
CHARITY_DISCOUNT_BP = 5000
GOVERNMENT_DISCOUNT_BP = 10000
VAT_BP = 1500
CLEANING_FEE = 15000
CLEANING_ABOVE_ATTENDEES = 100
DEPOSIT_BP = 2000
MIN_DEPOSIT = 10000


@dataclass(frozen=True)
class Quote:
    base: int
    weekend: int
    peak: int
    discount: int
    cleaning: int
    vat: int
    total: int
    deposit: int


def pct(amount: int, basis_points: int) -> int:
    """A share of an amount, rounded half up to the halala."""
    return (amount * basis_points + 5000) // 10000


def customer_discount(kind: CustomerKind, subtotal: int) -> int:
    """Charities pay half of the hire, government bodies none of it."""
    if kind is CustomerKind.CHARITY:
        return pct(subtotal, CHARITY_DISCOUNT_BP)
    if kind is CustomerKind.GOVERNMENT:
        return pct(subtotal, GOVERNMENT_DISCOUNT_BP)
    return 0


def cleaning_fee(venue: Venue, attendees: int) -> int:
    """Large events in halls and exhibition spaces pay a fixed cleaning fee."""
    large_space = venue.kind in (VenueKind.HALL, VenueKind.EXHIBITION)
    if large_space and attendees > CLEANING_ABOVE_ATTENDEES:
        return CLEANING_FEE
    return 0


def deposit_for(total: int) -> int:
    """A fifth of the total, at least the minimum, never more than the total."""
    return min(total, max(MIN_DEPOSIT, pct(total, DEPOSIT_BP)))


def quote(venue: Venue, customer_kind: CustomerKind, slot: Slot, attendees: int) -> Quote:
    """Price one booking. Nothing here reads the clock or the database."""
    base = venue.hourly_rate * slot.minutes // 60
    weekend = pct(base, WEEKEND_BP) if is_weekend(slot.day) else 0
    peak_minutes = minutes_in_window(slot, PEAK_START, PEAK_END)
    peak = pct(venue.hourly_rate * peak_minutes // 60, PEAK_BP)
    subtotal = base + weekend + peak
    discount = customer_discount(customer_kind, subtotal)
    cleaning = cleaning_fee(venue, attendees)
    net = subtotal - discount + cleaning
    vat = pct(net, VAT_BP)
    total = net + vat
    return Quote(
        base=base,
        weekend=weekend,
        peak=peak,
        discount=discount,
        cleaning=cleaning,
        vat=vat,
        total=total,
        deposit=deposit_for(total),
    )
