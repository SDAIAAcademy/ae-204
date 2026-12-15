"""Settings of the booking assistant, from assist.json (lab 3.4).

    model_url    where the model is
    model        the model version to call ("latest" follows the provider)
    timeout_s    the longest wait for one model call, in seconds
    model_key    the key for the model
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path


def config_path() -> Path:
    return Path(os.environ.get("BOOKING_ASSIST_CONFIG", "assist.json"))


@dataclass(frozen=True)
class Settings:
    model_url: str
    model: str
    timeout_s: float
    model_key: str = ""


def load(path: Path | None = None) -> Settings:
    data = json.loads((path or config_path()).read_text(encoding="utf-8"))
    model_key = str(data.get("model_key", ""))
    return Settings(str(data["model_url"]), str(data["model"]), float(data["timeout_s"]), model_key)


_settings: Settings | None = None


def current() -> Settings:
    """The settings, read once, the first time they are asked for."""
    global _settings
    if _settings is None:
        _settings = load()
    return _settings


def forget() -> None:
    """Drop what was read (tests and the measuring tool use it between runs)."""
    global _settings
    _settings = None
