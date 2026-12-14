"""Contract check: does the hosted model still answer the way our code expects?

It calls the hosted model, so it does not run on every push. It runs on a schedule, and before
any change of model version: BOOKING_CONTRACT_MODEL=<version> uv run pytest tests/contract
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pytest

from booking.assist import settings
from booking.assist.client import ModelClient
from booking.assist.extract import content_of, messages_for
from booking.assist.schema import KEYS
from booking.assist.standin import StandIn

pytestmark = pytest.mark.contract
ROOT = Path(__file__).resolve().parents[2]
MODEL = os.environ.get("BOOKING_CONTRACT_MODEL") or settings.load(ROOT / "assist.json").model
CASES = list(json.loads((ROOT / "tests" / "assist" / "recordings.json").read_text(encoding="utf-8"))["replies"])


@pytest.mark.parametrize("text", CASES)
def test_the_hosted_model_keeps_the_contract(hosted: StandIn, text: str) -> None:
    reply = ModelClient(hosted.url, model=MODEL).chat(messages_for(text))
    assert MODEL != "latest", "pin a model version: 'latest' changes when the provider decides"
    assert reply["model"] == MODEL, f"asked for {MODEL}, answered by {reply['model']}"
    assert reply["choices"][0]["finish_reason"] == "stop"
    draft = json.loads(content_of(reply))  # bare JSON: no code fence, no prose around it
    assert set(draft) == set(KEYS)
    assert re.fullmatch(r"V-\d\d", draft["venue_id"])
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", draft["date"])
    for key in ("start_hour", "hours", "attendees"):
        assert type(draft[key]) is int, f"{key} is {type(draft[key]).__name__}, not a whole number"
