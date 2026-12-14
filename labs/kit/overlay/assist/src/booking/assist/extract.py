"""From a request in people's words to a draft booking in the database.

The model reads the request; this module asks it, reads the answer and writes the draft.
"""

from __future__ import annotations

import json
from typing import Any

from .cache import DictCache, NoCache, key_for, make_cache
from .client import ModelClient
from .store import AssistStore

PROMPT_VERSION = "p-3"
INSTRUCTIONS = (
    "Read the booking request. Answer with one JSON object and nothing else, with the keys "
    "venue_id, date (YYYY-MM-DD), start_hour, hours, attendees and purpose "
    "(meeting, training, sport, event, exhibition or other)."
)


def messages_for(text: str) -> list[dict[str, str]]:
    return [{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": text}]


def content_of(reply: dict[str, Any]) -> str:
    return str(reply["choices"][0]["message"]["content"])


class Extractor:
    def __init__(self, client: ModelClient, store: AssistStore, cache: NoCache | DictCache | None = None) -> None:
        self.client = client
        self.store = store
        self.cache = cache if cache is not None else make_cache()

    def run(self, text: str, customer: str | None = None, *, request_id: str | None = None,
            timeout_s: float | None = None, headers: dict[str, str] | None = None) -> dict[str, Any]:
        """Ask the model, write the draft, return what was written."""
        key = key_for(text, self.client.model, PROMPT_VERSION)
        reply = self.cache.get(key)
        if reply is None:
            reply = self.client.chat(messages_for(text), timeout_s=timeout_s, headers=headers)
            self.cache.put(key, reply)
        draft = json.loads(content_of(reply))
        draft_id = self.store.save_draft(text, customer, draft)
        return {"id": draft_id, "status": "draft", "booking": draft}
