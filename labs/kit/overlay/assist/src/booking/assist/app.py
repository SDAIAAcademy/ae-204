"""How the parts of the booking assistant are put together, in one place."""

from __future__ import annotations

from . import jobs, settings
from .client import ModelClient
from .extract import Extractor
from .service import BookingAssistant
from .store import AssistStore


def build(db: str = ":memory:", jobs_db: str = ":memory:") -> BookingAssistant:
    s = settings.current()
    client = ModelClient(s.model_url, key=s.model_key, model=s.model, timeout_s=s.timeout_s)
    store = AssistStore(db)
    return BookingAssistant(Extractor(client, store), jobs.make_queue(jobs_db), settings.current, store)
