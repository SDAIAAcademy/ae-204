"""Staff routes need the staff key in the X-Api-Key header. The key comes from the environment."""

from __future__ import annotations

import hmac

from .errors import Forbidden

HEADER = "x-api-key"


def is_staff(headers: dict[str, str] | None, staff_key: str) -> bool:
    """Compare in constant time. An empty configured key never matches."""
    if not staff_key or not headers:
        return False
    sent = {name.lower(): value for name, value in headers.items()}.get(HEADER, "")
    return hmac.compare_digest(sent.encode(), staff_key.encode())


def require_staff(headers: dict[str, str] | None, staff_key: str) -> None:
    if not is_staff(headers, staff_key):
        raise Forbidden("this route is for staff")
