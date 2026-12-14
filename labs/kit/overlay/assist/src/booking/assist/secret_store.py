"""Secrets from the store the platform mounts: one file per secret in a folder outside the
repository, named by BOOKING_SECRETS_DIR. A rotation replaces the file; nothing is restarted."""

from __future__ import annotations

import os
from pathlib import Path


class SecretStore:
    def __init__(self, folder: str | None = None) -> None:
        self.folder = Path(folder or os.environ.get("BOOKING_SECRETS_DIR", ".secrets"))

    def get(self, name: str) -> str:
        """The current value of a secret, read now."""
        return (self.folder / name).read_text(encoding="utf-8").strip()
