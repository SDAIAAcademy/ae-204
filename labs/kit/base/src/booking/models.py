"""The data the service works with. Money is always an integer number of halalas."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, time
from enum import Enum


class VenueKind(str, Enum):
    HALL = "hall"
    COURT = "court"
    MEETING_ROOM = "meeting_room"
    EXHIBITION = "exhibition"


class CustomerKind(str, Enum):
    INDIVIDUAL = "individual"
    COMPANY = "company"
    CHARITY = "charity"
    GOVERNMENT = "government"


class Status(str, Enum):
    PENDING = "pending"  # created, deposit not paid yet
    CONFIRMED = "confirmed"  # deposit paid
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class Venue:
    id: str
    name: str
    name_ar: str
    kind: VenueKind
    district: str
    capacity: int
    hourly_rate: int  # halalas per hour
    opens: time
    closes: time


@dataclass(frozen=True)
class Customer:
    id: str
    name: str
    kind: CustomerKind
    phone: str  # synthetic numbers only


@dataclass(frozen=True)
class Booking:
    id: str
    venue_id: str
    customer_id: str
    start: datetime
    end: datetime
    attendees: int
    purpose: str
    status: Status
    total: int  # halalas, VAT included
    deposit: int  # halalas
    created_at: datetime

    def with_status(self, status: Status) -> "Booking":
        return replace(self, status=status)

    @property
    def active(self) -> bool:
        """A cancelled booking no longer holds its slot."""
        return self.status is not Status.CANCELLED


def sar(halalas: int) -> str:
    """Format halalas as riyals with two decimals: 12550 gives 125.50."""
    sign = "-" if halalas < 0 else ""
    whole, part = divmod(abs(halalas), 100)
    return f"{sign}{whole}.{part:02d}"
