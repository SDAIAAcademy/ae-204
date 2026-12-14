"""Fixtures of the booking-assistant tests: a stub model that answers from recorded replies."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from booking.assist.extract import Extractor
from booking.assist.store import AssistStore

RECORDINGS = Path(__file__).with_name("recordings.json")


class StubClient:
    """Answers from replies recorded once: fast, no network, and only as true as the day they were recorded."""

    def __init__(self, path: Path = RECORDINGS) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        self.model = str(data["model"])
        self.replies: dict[str, dict[str, Any]] = data["replies"]

    def chat(self, messages: list[dict[str, str]], *, timeout_s: float | None = None, headers: dict[str, str] | None = None) -> dict[str, Any]:
        return self.replies[messages[-1]["content"]]


@pytest.fixture
def stub() -> StubClient:
    return StubClient()


@pytest.fixture
def stub_extractor(stub: StubClient) -> Extractor:
    return Extractor(stub, AssistStore())  # type: ignore[arg-type]

