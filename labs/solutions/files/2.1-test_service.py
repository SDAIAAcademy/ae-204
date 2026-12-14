"""The contract of POST /v1/booking-requests, tested on stubs: no model, no network."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

from booking.assist.client import ModelTimeout, ModelUnavailable
from booking.assist.extract import Extractor
from booking.assist.jobs import MemoryQueue
from booking.assist.service import BookingAssistant
from booking.assist.store import AssistStore

GOOD = {"venue_id": "V-07", "date": "2026-11-03", "start_hour": 10, "hours": 2, "attendees": 9, "purpose": "meeting"}


class Model:
    """A stub model: answers GOOD, or raises the error it was given."""

    def __init__(self, error: Exception | None = None) -> None:
        self.model, self.error = "m-2026-09", error

    def chat(self, messages: list[dict[str, str]], **_: Any) -> dict[str, Any]:
        if self.error:
            raise self.error
        return {"model": self.model, "choices": [{"message": {"content": json.dumps(GOOD)}}]}


def assist(error: Exception | None = None) -> BookingAssistant:
    store = AssistStore()
    return BookingAssistant(Extractor(Model(error), store), MemoryQueue(), lambda: SimpleNamespace(timeout_s=1.0), store)  # type: ignore[arg-type]


def post(service: BookingAssistant, body: bytes | dict[str, Any], **headers: str) -> tuple[int, dict[str, str], dict[str, Any]]:
    data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
    return service.handle("POST", "/v1/booking-requests", data, headers)


def test_a_valid_request_is_created_with_its_ids() -> None:
    status, headers, body = post(assist(), {"text": "Book V-07 on 2026-11-03 at 10:00 for 2 hours, 9 people, meeting."})
    assert status == 201
    assert body["request_id"] == headers["X-Request-Id"]
    assert body["model_version"] == "m-2026-09" and body["prompt_version"]


def test_a_body_that_is_not_json_is_the_callers_error() -> None:
    status, _, body = post(assist(), b'{"text": ')
    assert status == 400 and body["error"] == "invalid_json" and "Traceback" not in json.dumps(body)


def test_a_missing_or_long_text_is_unprocessable() -> None:
    assert post(assist(), {"customer": "C-0412"})[0] == 422
    assert post(assist(), {"text": "x" * 2001})[0] == 422


def test_the_model_down_is_503_with_retry_after() -> None:
    status, headers, body = post(assist(ModelUnavailable("down", 503, 2)), {"text": "Book V-07"}, **{"X-Request-Id": "req-1"})
    assert status == 503 and headers["Retry-After"] == "2" and body["request_id"] == "req-1"


def test_the_model_too_slow_is_504() -> None:
    assert post(assist(ModelTimeout("slow")), {"text": "Book V-07"})[0] == 504
