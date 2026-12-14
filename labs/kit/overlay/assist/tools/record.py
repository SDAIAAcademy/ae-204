"""Record the stub replies again from the hosted model, for the version assist.json pins (lab 4.1).

    uv run python tools/record.py

It asks the hosted model the requests already in tests/assist/recordings.json and writes the new
replies there, with the version that answered. In this course the hosted model is the stand-in,
set up as the provider runs it today.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from booking.assist import settings  # noqa: E402
from booking.assist.client import ModelClient  # noqa: E402
from booking.assist.extract import messages_for  # noqa: E402
from booking.assist.standin import Faults, StandIn  # noqa: E402

FILE = ROOT / "tests" / "assist" / "recordings.json"
hosted = StandIn(Faults(latency_ms=1, latest="m-2026-11")).start()
pinned = settings.load(ROOT / "assist.json").model
client = ModelClient(hosted.url, model=pinned)
texts = list(json.loads(FILE.read_text(encoding="utf-8"))["replies"])
replies = {text: client.chat(messages_for(text)) for text in texts}
hosted.stop()
answered_by = {reply["model"] for reply in replies.values()}
FILE.write_text(json.dumps({"model": answered_by.pop(), "requested": pinned, "replies": replies}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"recorded {len(replies)} replies of the model {pinned!r} into {FILE.relative_to(ROOT)}")
