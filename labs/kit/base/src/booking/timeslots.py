"""Time arithmetic for bookings.

A slot is half-open: it includes its start and excludes its end, so a booking that
ends at 10:00 and one that starts at 10:00 do not overlap. Every booking starts and
ends on the same day, on the half-hour grid.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

GRID_MINUTES = 30
WEEKEND_DAYS = (4, 5)  # Friday and Saturday, with Monday as 0

# Days on which every venue is closed (a synthetic list for the 2026 and 2027 seasons).
HOLIDAYS = frozenset(
    {
        date(2026, 9, 23),
        date(2027, 2, 22),
        date(2027, 3, 9),
        date(2027, 3, 10),
        date(2027, 3, 11),
        date(2027, 5, 16),
        date(2027, 5, 17),
        date(2027, 5, 18),
        date(2027, 9, 23),
    }
)


@dataclass(frozen=True)
class Slot:
    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        if self.end <= self.start:
            raise ValueError("a slot must end after it starts")

    @property
    def minutes(self) -> int:
        return int((self.end - self.start).total_seconds() // 60)

    @property
    def day(self) -> date:
        return self.start.date()


def overlaps(a: Slot, b: Slot) -> bool:
    """True when the two half-open slots share at least one minute."""
    return a.start < b.end and b.start < a.end


def on_grid(moment: datetime) -> bool:
    """True when the moment falls on the half-hour grid."""
    return moment.minute % GRID_MINUTES == 0 and moment.second == 0 and moment.microsecond == 0


def same_day(slot: Slot) -> bool:
    return slot.start.date() == slot.end.date()


def is_weekend(day: date) -> bool:
    return day.weekday() in WEEKEND_DAYS


def is_holiday(day: date) -> bool:
    return day in HOLIDAYS


def within_hours(slot: Slot, opens: time, closes: time) -> bool:
    """True when the slot lies inside the opening hours of its day."""
    return same_day(slot) and slot.start.time() >= opens and slot.end.time() <= closes


def minutes_in_window(slot: Slot, window_start: time, window_end: time) -> int:
    """How many minutes of the slot fall inside a daily window such as the peak hours."""
    day = slot.start.date()
    start = max(slot.start, datetime.combine(day, window_start))
    end = min(slot.end, datetime.combine(day, window_end))
    if end <= start:
        return 0
    return int((end - start).total_seconds() // 60)


def free_slots(day: date, opens: time, closes: time, taken: list[Slot]) -> list[Slot]:
    """The gaps between the taken slots of one day, in order, inside the opening hours."""
    cursor = datetime.combine(day, opens)
    close = datetime.combine(day, closes)
    free: list[Slot] = []
    for slot in sorted(taken, key=lambda s: s.start):
        if slot.start > cursor:
            free.append(Slot(cursor, min(slot.start, close)))
        cursor = max(cursor, slot.end)
        if cursor >= close:
            break
    if cursor < close:
        free.append(Slot(cursor, close))
    return free


def grid_starts(slot: Slot, length_minutes: int) -> list[datetime]:
    """Every start on the grid at which a booking of the given length fits in the slot."""
    starts: list[datetime] = []
    moment = slot.start
    step = timedelta(minutes=GRID_MINUTES)
    length = timedelta(minutes=length_minutes)
    while moment + length <= slot.end:
        starts.append(moment)
        moment += step
    return starts
