"""Contract checks call the hosted model. They do not run with a plain `uv run pytest`:

    uv run pytest -m contract                               # the pinned version (assist.json)
    BOOKING_CONTRACT_MODEL=m-2026-11 uv run pytest -m contract  # a version you are thinking of moving to
"""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest

from booking.assist.standin import Faults, StandIn


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "contract: calls the hosted model; run on a schedule and before a model change")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if "contract" in (config.getoption("-m") or "") or os.environ.get("BOOKING_CONTRACT_MODEL"):
        return
    skip = pytest.mark.skip(reason="a contract check calls the hosted model: run it with uv run pytest -m contract")
    for item in items:
        if "contract" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(scope="session")
def hosted() -> Iterator[StandIn]:
    """The hosted model as its provider runs it today.

    In production a contract check calls the provider's address, with a key from the pipeline's
    secrets. In this course the provider is the stand-in, set up as the provider runs it now:
    its alias "latest" has moved on to the newest version, m-2026-11.
    """
    standin = StandIn(Faults(latency_ms=1, latest="m-2026-11")).start()
    yield standin
    standin.stop()
