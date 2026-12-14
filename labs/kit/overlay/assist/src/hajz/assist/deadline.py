"""One deadline for a whole request, carried from hop to hop (lab 2.3).

The caller says how many milliseconds it will wait, in the header X-Deadline-Ms. Each hop
turns that into a point in time on its own clock, takes its timeouts from the time left, and
passes the time left on to the next hop in the same header.
"""

from __future__ import annotations

import math
import time

HEADER = "X-Deadline-Ms"


class DeadlineExceeded(Exception):
    """The caller's time ran out; whatever is left to do is no longer useful."""


class Deadline:
    def __init__(self, at: float | None) -> None:
        self.at = at  # time.monotonic() value; None: no deadline

    @classmethod
    def from_header(cls, value: str | None, now: float | None = None) -> Deadline:
        if value is None or not value.strip():
            return cls(None)
        start = time.monotonic() if now is None else now
        return cls(start + max(0.0, float(value)) / 1000)

    def left(self) -> float:
        """Seconds left; infinity when there is no deadline."""
        return math.inf if self.at is None else self.at - time.monotonic()

    def expired(self) -> bool:
        return self.left() <= 0

    def header(self) -> dict[str, str]:
        """The header to send to the next hop, with the time left now."""
        if self.at is None:
            return {}
        return {HEADER: str(max(0, int(self.left() * 1000)))}
