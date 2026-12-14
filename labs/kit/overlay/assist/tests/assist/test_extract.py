"""Tests of the extractor on recorded replies: they run on every change, in well under a second."""

from __future__ import annotations

from typing import Any

from booking.assist.extract import PROMPT_VERSION, Extractor


def test_a_recorded_request_becomes_a_draft(stub: Any, stub_extractor: Extractor) -> None:
    text = next(iter(stub.replies))
    out = stub_extractor.run(text, "C-0412", request_id="req-test-0001")
    assert out["status"] in ("draft", "review")
    assert len(stub_extractor.store.drafts()) + len(stub_extractor.store.reviews()) == 1


def test_every_recorded_request_is_answered(stub: Any, stub_extractor: Extractor) -> None:
    for n, text in enumerate(stub.replies):
        assert stub_extractor.run(text, "C-0412", request_id=f"req-test-{n:04d}")["status"] in ("draft", "review")


def test_the_prompt_has_a_version() -> None:
    assert PROMPT_VERSION
