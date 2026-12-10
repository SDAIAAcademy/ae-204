"""Errors the service raises. The API turns each one into a JSON answer."""

from __future__ import annotations


class HajzError(Exception):
    """Base class. `status` is the HTTP status, `code` a short machine name."""

    status = 400
    code = "bad_request"

    def __init__(self, message: str, *, code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code

    def as_dict(self) -> dict[str, object]:
        return {"error": self.code, "message": self.message}


class NotFound(HajzError):
    status = 404
    code = "not_found"


class Conflict(HajzError):
    """The slot overlaps a booking that is still active."""

    status = 409
    code = "slot_taken"


class PolicyError(HajzError):
    """The request is well formed but a booking rule refuses it."""

    status = 422
    code = "policy"


class Forbidden(HajzError):
    status = 403
    code = "forbidden"


class ValidationError(HajzError):
    """The payload is malformed. `fields` lists every problem found."""

    status = 400
    code = "invalid"

    def __init__(self, fields: list[str]) -> None:
        super().__init__("invalid request: " + "; ".join(fields))
        self.fields = fields

    def as_dict(self) -> dict[str, object]:
        return {"error": self.code, "message": self.message, "fields": self.fields}
