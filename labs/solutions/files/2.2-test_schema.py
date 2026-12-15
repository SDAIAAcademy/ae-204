"""schema.check: what may be written to the drafts table, and what may not."""

from __future__ import annotations

from typing import Any

from booking.assist.schema import check

GOOD: dict[str, Any] = {"venue_id": "V-07", "date": "2026-11-03", "start_hour": 10, "hours": 2, "attendees": 9, "purpose": "meeting"}


def test_a_good_draft_has_no_problems() -> None:
    assert check(GOOD) == []


def test_a_date_written_day_first_is_refused() -> None:
    assert check({**GOOD, "date": "03/11/2026"})


def test_attendees_as_words_are_refused() -> None:
    assert check({**GOOD, "attendees": "about 9"})


def test_a_missing_venue_is_refused() -> None:
    assert check({**GOOD, "venue_id": None})


def test_a_key_nobody_asked_for_is_refused() -> None:
    assert check({**GOOD, "price": 0})


def test_true_is_not_a_number_of_hours() -> None:
    assert check({**GOOD, "hours": True})
