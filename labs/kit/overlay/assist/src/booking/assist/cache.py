"""Answers the model already gave, kept so the same request is not paid for twice (lab 3.3)."""

from __future__ import annotations

from typing import Any


class NoCache:
    """Keeps nothing."""

    def get(self, key: str) -> Any | None:
        return None

    def put(self, key: str, value: Any) -> None:
        return None


class DictCache:
    """Keeps up to `max_items` answers in memory; the oldest goes first."""

    def __init__(self, max_items: int = 10_000) -> None:
        self.items: dict[str, Any] = {}
        self.max_items = max_items

    def get(self, key: str) -> Any | None:
        return self.items.get(key)

    def put(self, key: str, value: Any) -> None:
        if len(self.items) >= self.max_items:
            self.items.pop(next(iter(self.items)))
        self.items[key] = value


def key_for(text: str, model: str, prompt_version: str) -> str:
    """The cache key of one model call."""
    return text


def make_cache() -> NoCache | DictCache:
    return NoCache()
