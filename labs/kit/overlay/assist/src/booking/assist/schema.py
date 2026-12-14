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

from typing import Any

VENUES = {f"V-{n:02d}" for n in range(1, 11)}
PURPOSES = {"meeting", "training", "sport", "event", "exhibition", "other"}
KEYS = ("venue_id", "date", "start_hour", "hours", "attendees", "purpose")


def check(draft: Any) -> list[str]:
    """Every problem with the draft; [] when it may be written. Lab 2.2 writes this function."""
    return []
