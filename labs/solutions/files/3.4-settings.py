"""Settings of the booking assistant, from assist.json (lab 3.4).

    model_url    where the model is
    model        the model version to call
    timeout_s    the longest wait for one model call, in seconds

The file is read again whenever it changes, so an operator can change a timeout without a
restart. Secrets are not settings: the key comes from the secret store (secret_store.py).
"""

from __future__ import annotations

import json
import os
import threading
from dataclasses import dataclass
from pathlib import Path


def config_path() -> Path:
    return Path(os.environ.get("BOOKING_ASSIST_CONFIG", "assist.json"))


@dataclass(frozen=True)
class Settings:
    model_url: str
    model: str
    timeout_s: float


def load(path: Path | None = None) -> Settings:
    data = json.loads((path or config_path()).read_text(encoding="utf-8"))
    return Settings(str(data["model_url"]), str(data["model"]), float(data["timeout_s"]))


_lock = threading.Lock()
_settings: Settings | None = None
_seen: tuple[str, float] | None = None


def current() -> Settings:
    """The settings as the file says now: read again when the file's modification time changes."""
    global _settings, _seen
    path = config_path()
    stamp = (str(path), path.stat().st_mtime)
    with _lock:
        if _settings is None or stamp != _seen:
            _settings, _seen = load(path), stamp
        return _settings


def forget() -> None:
    """Drop what was read (tests and the measuring tool use it between runs)."""
    global _settings, _seen
    with _lock:
        _settings, _seen = None, None
