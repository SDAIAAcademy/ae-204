"""The facade in front of request parsing (lab 4.3): callers keep one address while the work
behind it moves from the legacy parser to the model path.

`ROUTING` gives, per language, the share of requests the new path serves (0.0 to 1.0).
With `SHADOW` on, the path that does not serve runs too, and both outputs are kept with the
input in the table comparisons, so the two paths can be compared on real requests.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import Any

from . import legacy
from .client import ModelError
from .extract import Extractor, content_of, messages_for
from .store import AssistStore

ROUTING = {"en": 0.1, "ar": 0.0}
SHADOW = True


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
        old = legacy.parse(text)
        if served == "legacy" and not SHADOW:
            return {"served": served, "booking": old}
        try:
            new = self.new_path(text)
        except ModelError as error:  # the shadow must never break the answer the caller gets
            if served == "new":
                raise
            new = {"error": str(error)}
        self.store.execute(
            "INSERT INTO comparisons (text, lang, legacy_json, new_json, served) VALUES (?, ?, ?, ?, ?)",
            (text, lang, json.dumps(old, ensure_ascii=False), json.dumps(new, ensure_ascii=False), served),
        )
        return {"served": served, "booking": new if served == "new" else old}
