"""The shape of a draft booking, as the database and the staff app need it (lab 2.2).

A draft is one JSON object with exactly these six keys:

    venue_id     text, one of the ten venue ids, V-01 to V-10
    date         text, a real date written YYYY-MM-DD
    start_hour   whole number, 0 to 23
    hours        whole number, 1 to 12
    attendees    whole number, 1 or more
    purpose      one of: meeting, training, sport, event, exhibition, other

`check` returns the list of problems, one short sentence each; an empty list means the draft
may be written. Nothing else in the code decides what a valid draft is.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Any

VENUES = {f"V-{n:02d}" for n in range(1, 11)}
PURPOSES = {"meeting", "training", "sport", "event", "exhibition", "other"}
KEYS = ("venue_id", "date", "start_hour", "hours", "attendees", "purpose")


def whole(value: Any, low: int, high: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and low <= value <= high


def check(draft: Any) -> list[str]:
    """Every problem with the draft; [] when it may be written."""
    if not isinstance(draft, dict):
        return ["the answer is not a JSON object"]
    problems = []
    missing, extra = set(KEYS) - set(draft), set(draft) - set(KEYS)
    if missing:
        problems.append("missing keys: " + ", ".join(sorted(missing)))
    if extra:
        problems.append("keys nobody asked for: " + ", ".join(sorted(extra)))
    if draft.get("venue_id") not in VENUES:
        problems.append("venue_id must be one of V-01 to V-10")
    day = draft.get("date")
    try:
        if not (isinstance(day, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", day)):
            raise ValueError
        date.fromisoformat(day)
    except ValueError:
        problems.append("date must be a real date written YYYY-MM-DD")
    if not whole(draft.get("start_hour"), 0, 23):
        problems.append("start_hour must be a whole number from 0 to 23")
    if not whole(draft.get("hours"), 1, 12):
        problems.append("hours must be a whole number from 1 to 12")
    if not whole(draft.get("attendees"), 1, 10**6):
        problems.append("attendees must be a whole number, 1 or more")
    if draft.get("purpose") not in PURPOSES:
        problems.append("purpose must be one of " + ", ".join(sorted(PURPOSES)))
    return problems
