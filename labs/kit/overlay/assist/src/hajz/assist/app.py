"""How the parts of Hajz Assist are put together, in one place."""

from __future__ import annotations

from . import jobs, settings
from .client import ModelClient
from .extract import Extractor
from .service import Assist
from .store import AssistStore


def build(db: str = ":memory:", jobs_db: str = ":memory:") -> Assist:
    s = settings.current()
    client = ModelClient(s.model_url, key=s.model_key, model=s.model, timeout_s=s.timeout_s)
    store = AssistStore(db)
    return Assist(Extractor(client, store), jobs.make_queue(jobs_db), settings.current, store)
