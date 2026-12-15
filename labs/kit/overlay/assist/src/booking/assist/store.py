"""Where the booking assistant keeps what it produces: drafts, the review queue, jobs and comparisons.

One SQLite file (or ":memory:"), safe to use from several threads.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS drafts (
    id INTEGER PRIMARY KEY,
    request_id TEXT,
    customer TEXT,
    text TEXT NOT NULL,
    draft_json TEXT NOT NULL,
    model_version TEXT,
    prompt_version TEXT
);
CREATE TABLE IF NOT EXISTS review (
    id INTEGER PRIMARY KEY,
    request_id TEXT,
    customer TEXT,
    text TEXT NOT NULL,
    raw TEXT NOT NULL,
    errors TEXT NOT NULL,
    model_version TEXT,
    prompt_version TEXT
);
CREATE TABLE IF NOT EXISTS comparisons (
    id INTEGER PRIMARY KEY,
    text TEXT NOT NULL,
    lang TEXT,
    legacy_json TEXT NOT NULL,
    new_json TEXT NOT NULL,
    served TEXT NOT NULL
);
"""


class AssistStore:
    def __init__(self, path: str = ":memory:") -> None:
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.Lock()
        with self.lock:
            self.db.executescript(SCHEMA)

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        with self.lock:
            cursor = self.db.execute(sql, params)
            rows = cursor.fetchall()
            self.db.commit()
            return rows

    def save_draft(self, text: str, customer: str | None, draft: Any, *, request_id: str | None = None,
                   model_version: str | None = None, prompt_version: str | None = None) -> int:
        with self.lock:
            cursor = self.db.execute(
                "INSERT INTO drafts (request_id, customer, text, draft_json, model_version, prompt_version)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (request_id, customer, text, json.dumps(draft, ensure_ascii=False), model_version, prompt_version),
            )
            self.db.commit()
            return int(cursor.lastrowid or 0)

    def save_review(
        self, text: str, customer: str | None, raw: str, errors: list[str], *, request_id: str | None = None,
        model_version: str | None = None, prompt_version: str | None = None,
    ) -> int:
        with self.lock:
            cursor = self.db.execute(
                "INSERT INTO review (request_id, customer, text, raw, errors, model_version, prompt_version)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (request_id, customer, text, raw, json.dumps(errors, ensure_ascii=False), model_version,
                 prompt_version),
            )
            self.db.commit()
            return int(cursor.lastrowid or 0)

    def draft(self, draft_id: int) -> dict[str, Any] | None:
        rows = self.execute("SELECT * FROM drafts WHERE id = ?", (draft_id,))
        return dict(rows[0]) if rows else None

    def drafts(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self.execute("SELECT * FROM drafts ORDER BY id")]

    def reviews(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self.execute("SELECT * FROM review ORDER BY id")]
