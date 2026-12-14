"""From a request in people's words to a draft booking in the database.

The model reads the request; this module asks it, checks the answer against the schema, asks
once more with the problems when the answer does not fit, and writes either a draft or an
entry in the review queue. Every row records the request id and the model and prompt versions.
"""

from __future__ import annotations

import json
from typing import Any

from .cache import DictCache, NoCache, key_for, make_cache
from .client import ModelClient
from .schema import check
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


def parse(content: str) -> tuple[Any, list[str]]:
    try:
        draft = json.loads(content)
    except json.JSONDecodeError:
        return None, ["the answer is not valid JSON"]
    return draft, check(draft)


class Extractor:
    def __init__(self, client: ModelClient, store: AssistStore, cache: NoCache | DictCache | None = None) -> None:
        self.client = client
        self.store = store
        self.cache = cache if cache is not None else make_cache()

    def run(self, text: str, customer: str | None = None, *, request_id: str | None = None,
            timeout_s: float | None = None, headers: dict[str, str] | None = None) -> dict[str, Any]:
        """Ask the model, check the answer, repair it once, then write a draft or a review entry."""
        messages = messages_for(text)
        key = key_for(text, self.client.model, PROMPT_VERSION)
        reply = self.cache.get(key)
        if reply is None:
            reply = self.client.chat(messages, timeout_s=timeout_s, headers=headers)
            self.cache.put(key, reply)
        content = content_of(reply)
        draft, problems = parse(content)
        if problems:
            again = "Validation errors: " + "; ".join(problems) + ". Answer again with one JSON object."
            repair = [*messages, {"role": "assistant", "content": content}, {"role": "user", "content": again}]
            reply = self.client.chat(repair, timeout_s=timeout_s, headers=headers)
            content = content_of(reply)
            draft, problems = parse(content)
        model_version = str(reply.get("model"))
        versions = {"request_id": request_id, "model_version": model_version, "prompt_version": PROMPT_VERSION}
        if problems:
            review_id = self.store.save_review(text, customer, content, problems, **versions)
            return {"id": review_id, "status": "review", "problems": problems, **versions}
        draft_id = self.store.save_draft(text, customer, draft, **versions)
        return {"id": draft_id, "status": "draft", "booking": draft, **versions}
