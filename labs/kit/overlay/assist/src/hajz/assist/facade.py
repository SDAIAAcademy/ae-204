"""The facade in front of request parsing (lab 4.3): callers keep one address while the work
behind it moves from the legacy parser to the model path.

`ROUTING` gives, per language, the share of requests the new path serves (0.0 to 1.0).
With `SHADOW` on, the path that does not serve runs too, and both outputs are kept.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from . import legacy
from .extract import Extractor, content_of, messages_for
from .store import AssistStore

ROUTING = {"en": 0.0, "ar": 0.0}
SHADOW = False


def language(text: str) -> str:
    return "ar" if re.search("[\u0600-\u06ff]", text) else "en"


def slice_of(text: str) -> int:
    """0 to 99, fixed for a request text: the slice of traffic it belongs to."""
    return int(hashlib.sha256(("slice:" + text).encode("utf-8")).hexdigest()[:8], 16) % 100


class Facade:
    def __init__(self, extractor: Extractor, store: AssistStore) -> None:
        self.extractor = extractor
        self.store = store

    def new_path(self, text: str) -> dict[str, Any]:
        reply = self.extractor.client.chat(messages_for(text))
        try:
            parsed: dict[str, Any] = json.loads(content_of(reply))
            return parsed
        except json.JSONDecodeError:
            return {"unparsed": content_of(reply)}

    def handle(self, text: str, customer: str | None = None) -> dict[str, Any]:
        lang = language(text)
        served = "new" if slice_of(text) < ROUTING[lang] * 100 else "legacy"
        booking = self.new_path(text) if served == "new" else legacy.parse(text)
        return {"served": served, "booking": booking}
