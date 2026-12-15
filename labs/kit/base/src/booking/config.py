"""Settings come from the environment. A local .env file is read first when it exists."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    database: str
    staff_key: str
    port: int


def read_env_file(path: Path) -> dict[str, str]:
    """KEY=value lines; blank lines and lines starting with # are skipped."""
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip('"')
    return values


def load(env_file: Path | None = None) -> Settings:
    """The environment wins over the file, so a deployment never depends on a file."""
    values = read_env_file(env_file or Path(".env"))
    values.update({k: v for k, v in os.environ.items() if k.startswith("BOOKING_")})
    return Settings(
        database=values.get("BOOKING_DB", "booking.sqlite"),
        staff_key=values.get("BOOKING_STAFF_KEY", ""),
        port=int(values.get("BOOKING_PORT", "8080")),
    )
