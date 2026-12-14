"""When to try a failed call again, how long to wait first, and how many retries we can afford (lab 2.4).

Three layers can retry the same failure: the portal that calls the booking assistant, its own handler,
and the model client. `POLICIES` says what each layer does.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")


@dataclass
class Policy:
    attempts: int = 1  # attempts in total, the first one included
    base_s: float = 0.1  # the first wait
    cap_s: float = 2.0  # the longest wait
    jitter: bool = False  # spread the waits at random

    def delay(self, attempt: int, rng: random.Random) -> float:
        """Seconds to wait before attempt number `attempt` (2 for the first retry)."""
        return self.base_s


def retryable(error: Exception) -> bool:
    """May the same call succeed if it is sent again?"""
    return True


class RetryBudget:
    """Retries allowed as a share of the requests seen so far; `ratio` None means no limit."""

    def __init__(self, ratio: float | None = None, minimum: int = 2) -> None:
        self.ratio, self.minimum = ratio, minimum
        self.requests = 0
        self.retries = 0

    def request(self) -> None:
        self.requests += 1

    def can_retry(self) -> bool:
        if self.ratio is None:
            return True
        return self.retries < max(self.minimum, self.ratio * self.requests)

    def spend(self) -> None:
        self.retries += 1


POLICIES = {
    "portal": Policy(attempts=4),
    "assist": Policy(attempts=4),
    "client": Policy(attempts=4),
}
BUDGET_RATIO: float | None = None  # the client layer's retry budget


def call(fn: Callable[[], T], policy: Policy, *, sleep: Callable[[float], None], rng: random.Random,
         budget: RetryBudget | None = None) -> T:
    """Call `fn`, retrying as the policy says. The last error is raised when no retry is left."""
    if budget is not None:
        budget.request()
    attempt = 1
    while True:
        try:
            return fn()
        except Exception as error:
            if attempt >= policy.attempts or not retryable(error):
                raise
            if budget is not None:
                if not budget.can_retry():
                    raise
                budget.spend()
            attempt += 1
            sleep(policy.delay(attempt, rng))
