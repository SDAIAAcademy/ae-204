"""The legacy request parser: rules written for the English web form, years before the booking assistant.

It is part of the booking-service monolith and every caller depends on its output today. Lab 4.3 moves
traffic from it to the model path, slice by slice, behind a facade.
"""

from __future__ import annotations

import re
from typing import Any

WORDS = {
    "meeting": "meeting", "training": "training", "football": "sport", "family": "event", "exhibition": "exhibition",
}


def parse(text: str) -> dict[str, Any]:
    def number(pattern: str) -> int | None:
        found = re.search(pattern, text)
        return int(found.group(1)) if found else None

    venue = re.search(r"\bV-\d\d\b", text)
    day = re.search(r"\b\d{4}-\d{2}-\d{2}\b", text)
    purpose = next((code for word, code in WORDS.items() if word in text.lower()), "other")
    return {
        "venue_id": venue.group(0) if venue else None,
        "date": day.group(0) if day else None,
        "start_hour": number(r"(\d{1,2}):00"),
        "hours": number(r"for (\d+) hours"),
        "attendees": number(r"(\d+) people"),
        "purpose": purpose,
    }
