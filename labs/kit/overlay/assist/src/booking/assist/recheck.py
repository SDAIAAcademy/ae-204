"""The nightly re-check (lab 3.2): ask the model again about every stored request, with the
current prompt, and keep the answers for the staff's morning list.

The provider allows 20 requests per second and offers a batch endpoint of up to 50 texts per
request. Nobody waits for this job: it must finish, not be fast.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from .client import ModelClient, ModelError
from .extract import content_of, messages_for

WORKERS = 8


def make_client(url: str, key: str | None = None) -> ModelClient:
    return ModelClient(url, key=key, timeout_s=10.0)


def one(client: ModelClient, text: str) -> str | None:
    try:
        return content_of(client.chat(messages_for(text)))
    except ModelError:
        return None


def recheck(client: ModelClient, texts: list[str]) -> list[str | None]:
    """One answer per text, in order; None where the call failed."""
    with ThreadPoolExecutor(WORKERS) as pool:
        return list(pool.map(lambda text: one(client, text), texts))
