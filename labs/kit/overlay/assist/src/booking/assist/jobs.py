"""Booking requests accepted now and read by the model later (lab 3.1).

POST /v1/jobs answers 202 with a job id at once; a worker takes the jobs that are due, calls
the model and writes the draft. When the model is down, the job waits and is tried again.
"""

from __future__ import annotations

import sqlite3
import threading
from typing import Any, Protocol

from .client import ModelError, ModelRejected
from .extract import Extractor

MAX_ATTEMPTS = 5


class Queue(Protocol):
    def submit(self, text: str, customer: str | None, key: str | None = None) -> str: ...
    def due(self, now: float) -> list[dict[str, Any]]: ...
    def done(self, job_id: str, draft_id: int) -> None: ...
    def failed(self, job_id: str, now: float, error: str, retryable: bool) -> None: ...
    def get(self, job_id: str) -> dict[str, Any] | None: ...


class MemoryQueue:
    """Jobs in a dictionary in this process."""

    def __init__(self) -> None:
        self.jobs: dict[str, dict[str, Any]] = {}

    def submit(self, text: str, customer: str | None, key: str | None = None) -> str:
        job_id = f"J-{len(self.jobs) + 1:04d}"
        self.jobs[job_id] = {"id": job_id, "text": text, "customer": customer, "key": key, "status": "queued",
                             "attempts": 0, "next_at": 0.0, "error": None, "draft_id": None}
        return job_id

    def due(self, now: float) -> list[dict[str, Any]]:
        return [dict(j) for j in self.jobs.values() if j["status"] == "queued" and j["next_at"] <= now]

    def done(self, job_id: str, draft_id: int) -> None:
        self.jobs[job_id].update(status="done", draft_id=draft_id)

    def failed(self, job_id: str, now: float, error: str, retryable: bool) -> None:
        self.jobs[job_id].update(attempts=self.jobs[job_id]["attempts"] + 1, error=error, next_at=now)

    def get(self, job_id: str) -> dict[str, Any] | None:
        job = self.jobs.get(job_id)
        return dict(job) if job else None


TABLE = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    idem_key TEXT UNIQUE,
    text TEXT NOT NULL,
    customer TEXT,
    status TEXT NOT NULL,          -- queued, done or dead
    attempts INTEGER NOT NULL DEFAULT 0,
    next_at REAL NOT NULL DEFAULT 0,
    error TEXT,
    draft_id INTEGER
)
"""


class SqliteQueue:
    """Jobs in a table, so they survive a restart of the worker. Lab 3.1 writes the methods."""

    def __init__(self, path: str) -> None:
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.Lock()
        with self.lock:
            self.db.execute(TABLE)
            self.db.commit()

    def submit(self, text: str, customer: str | None, key: str | None = None) -> str:
        """Insert a queued job and return its id. The same key twice returns the first job's id."""
        raise NotImplementedError

    def due(self, now: float) -> list[dict[str, Any]]:
        """Queued jobs whose next_at has come."""
        raise NotImplementedError

    def done(self, job_id: str, draft_id: int) -> None:
        raise NotImplementedError

    def failed(self, job_id: str, now: float, error: str, retryable: bool) -> None:
        """One more attempt: wait 2, 4, 8, ... seconds; dead when not retryable or after MAX_ATTEMPTS."""
        raise NotImplementedError

    def get(self, job_id: str) -> dict[str, Any] | None:
        raise NotImplementedError


def make_queue(path: str) -> Queue:
    """The queue the service and the worker use. `path` is the database file."""
    return MemoryQueue()


class Worker:
    def __init__(self, queue: Queue, extractor: Extractor) -> None:
        self.queue = queue
        self.extractor = extractor

    def run_once(self, now: float) -> int:
        """Handle every job that is due at `now`; return how many were handled."""
        jobs = self.queue.due(now)
        for job in jobs:
            try:
                result = self.extractor.run(job["text"], job["customer"], request_id=job["id"])
                self.queue.done(job["id"], int(result["id"]))
            except ModelError as error:
                self.queue.failed(job["id"], now, str(error), retryable=not isinstance(error, ModelRejected))
        return len(jobs)
