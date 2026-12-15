"""Who did what to a booking. Kept apart from the booking itself, so it cannot be edited with it."""

from __future__ import annotations

from datetime import datetime

from .store import Store

ACTIONS = ("created", "confirmed", "cancelled")


def record(store: Store, at: datetime, actor: str, action: str, booking_id: str, detail: str = "") -> None:
    if action not in ACTIONS:
        raise ValueError(f"unknown audit action: {action}")
    store.add_audit(at, actor, action, booking_id, detail)


def history(store: Store, booking_id: str) -> list[str]:
    """One line per event, oldest first."""
    lines = []
    for actor, action, detail in store.audit_of(booking_id):
        lines.append(f"{action} by {actor}" + (f" ({detail})" if detail else ""))
    return lines
