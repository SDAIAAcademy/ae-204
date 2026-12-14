"""The nightly re-check (lab 3.2): ask the model again about every stored request, with the
current prompt, and keep the answers for the staff's morning list.

The provider allows 20 requests per second and offers a batch endpoint of up to 50 texts per
request. Nobody waits for this job: it must finish, not be fast. So it sends batches of 50, one
after the other, over one kept-alive connection, and never more than 10 requests per second.
"""

from __future__ import annotations

import time

from .client import ModelClient, ModelError
from .extract import content_of, messages_for

BATCH = 50
PER_SECOND = 10  # half the provider's limit: the daytime service shares the same key


def make_client(url: str, key: str | None = None) -> ModelClient:
    return ModelClient(url, key=key, timeout_s=10.0, keep_alive=True)


def one(client: ModelClient, text: str) -> str | None:
    try:
        return content_of(client.chat(messages_for(text)))
    except ModelError:
        return None


def recheck(client: ModelClient, texts: list[str]) -> list[str | None]:
    """One answer per text, in order; None where the call failed."""
    answers: list[str | None] = []
    for start in range(0, len(texts), BATCH):
        began = time.monotonic()
        chunk = texts[start : start + BATCH]
        try:
            answers += [str(a) for a in client.batch(chunk)["outputs"]]
        except ModelError:
            answers += [None] * len(chunk)
        time.sleep(max(0.0, 1 / PER_SECOND - (time.monotonic() - began)))
    return answers
