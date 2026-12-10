"""Mawqif: parking permits for the visitors of a venue.

A permit lets one car park at one venue for the hours of a booking, with a margin before and
after. Money is an integer number of halalas. Nothing here reads the clock: the caller passes it.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

MARGIN = timedelta(minutes=30)
FREE_MINUTES = 120
HOURLY_FEE = 500  # halalas for each started hour after the free period
DAILY_CAP = 3000
PLATE_LETTERS = 3
PLATE_DIGITS = 4


class Zone(str, Enum):
    VISITOR = "visitor"
    ACCESSIBLE = "accessible"
    STAFF = "staff"


@dataclass(frozen=True)
class Permit:
    plate: str
    venue_id: str
    zone: Zone
    valid_from: datetime
    valid_until: datetime


class PermitError(ValueError):
    """The request for a permit cannot be granted."""


def normalise_plate(plate: str) -> str:
    """Upper case without spaces: 'abc 1234' becomes 'ABC1234'. Raises PermitError when malformed."""
    compact = "".join(plate.split()).upper()
    letters, digits = compact[:PLATE_LETTERS], compact[PLATE_LETTERS:]
    if len(letters) != PLATE_LETTERS or not letters.isalpha() or len(digits) != PLATE_DIGITS or not digits.isdigit():
        raise PermitError("a plate is three letters and four digits")
    return compact


def issue(plate: str, venue_id: str, start: datetime, end: datetime, zone: Zone = Zone.VISITOR) -> Permit:
    """A permit for the hours of a booking, with half an hour before and after."""
    if end <= start:
        raise PermitError("the booking must end after it starts")
    return Permit(normalise_plate(plate), venue_id, zone, start - MARGIN, end + MARGIN)


def is_valid(permit: Permit, venue_id: str, now: datetime) -> bool:
    """True when the permit is for this venue and now is inside its hours."""
    return permit.venue_id == venue_id and permit.valid_from <= now <= permit.valid_until


def fee(minutes_parked: int, zone: Zone = Zone.VISITOR) -> int:
    """What a stay costs: two hours free, then a fee per started hour, capped for the day.

    Accessible and staff parking is free.
    """
    if minutes_parked < 0:
        raise PermitError("a stay cannot be negative")
    if zone is not Zone.VISITOR or minutes_parked <= FREE_MINUTES:
        return 0
    started_hours = -(-(minutes_parked - FREE_MINUTES) // 60)
    return min(started_hours * HOURLY_FEE, DAILY_CAP)


def overstay_minutes(permit: Permit, left_at: datetime) -> int:
    """How long the car stayed after the permit ended; 0 when it left in time."""
    if left_at <= permit.valid_until:
        return 0
    return int((left_at - permit.valid_until).total_seconds() // 60)
