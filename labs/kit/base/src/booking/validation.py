"""Turn a JSON payload into a typed request, or say exactly what is wrong with it."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime

from .errors import ValidationError

PHONE = re.compile(r"^05\d{8}$")
LANGUAGES = ("ar", "en")
MAX_PURPOSE = 200


@dataclass(frozen=True)
class BookingRequest:
    venue_id: str
    customer_id: str
    start: datetime
    end: datetime
    attendees: int
    purpose: str
    lang: str = "ar"


def _text(payload: dict[str, object], key: str, problems: list[str]) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value.strip():
        problems.append(f"{key}: a non-empty text is required")
        return ""
    return value.strip()


def _moment(payload: dict[str, object], key: str, problems: list[str]) -> datetime | None:
    value = payload.get(key)
    if not isinstance(value, str):
        problems.append(f"{key}: an ISO date and time is required")
        return None
    try:
        moment = datetime.fromisoformat(value)
    except ValueError:
        problems.append(f"{key}: not an ISO date and time")
        return None
    if moment.tzinfo is not None:
        problems.append(f"{key}: send local time without an offset")
        return None
    return moment


def parse_booking_request(payload: object) -> BookingRequest:
    """Validate the shape of a booking request. Booking rules are checked later, in policy."""
    if not isinstance(payload, dict):
        raise ValidationError(["body: a JSON object is required"])
    problems: list[str] = []
    venue_id = _text(payload, "venue_id", problems)
    customer_id = _text(payload, "customer_id", problems)
    start = _moment(payload, "start", problems)
    end = _moment(payload, "end", problems)
    attendees = payload.get("attendees")
    if isinstance(attendees, bool) or not isinstance(attendees, int):
        problems.append("attendees: a whole number is required")
        attendees = 0
    purpose = payload.get("purpose", "")
    if not isinstance(purpose, str) or len(purpose) > MAX_PURPOSE:
        problems.append(f"purpose: text of at most {MAX_PURPOSE} characters")
        purpose = ""
    lang = payload.get("lang", "ar")
    if lang not in LANGUAGES:
        problems.append("lang: ar or en")
        lang = "ar"
    if start is not None and end is not None and end <= start:
        problems.append("end: must be after start")
    if problems or start is None or end is None:
        raise ValidationError(problems)
    return BookingRequest(venue_id, customer_id, start, end, attendees, purpose.strip(), str(lang))


def valid_phone(phone: str) -> bool:
    """Saudi mobile numbers in the local format: 05 and eight more digits."""
    return bool(PHONE.match(phone))
