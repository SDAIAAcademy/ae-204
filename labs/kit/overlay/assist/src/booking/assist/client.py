"""The client the booking assistant uses to call the hosted model.

AE-203 built the caller's side of one model call. This module is that client, kept small:
one request, one answer, and errors sorted by what the caller can do about them.
"""

from __future__ import annotations

import http.client
import json
import logging
import socket
import threading
from collections.abc import Callable
from typing import Any
from urllib.parse import urlsplit

log = logging.getLogger("booking.assist")


class ModelError(Exception):
    """A call to the model that did not give an answer. `status` is the model's HTTP status, 0 for none."""

    def __init__(self, message: str, status: int = 0, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after


class ModelUnavailable(ModelError):
    """The model is down, overloaded, failing or limiting us (429, 500, 502, 503), or the connection failed."""


class ModelTimeout(ModelError):
    """No answer in the time we gave it."""


class ModelRejected(ModelError):
    """The model refused our request (400, 401, 404, ...): sending it again will not help."""


Key = str | Callable[[], str] | None


class ModelClient:
    def __init__(
        self,
        base_url: str,
        *,
        key: Key = None,
        model: str = "m-2026-09",
        timeout_s: float = 5.0,
        keep_alive: bool = False,
    ) -> None:
        parts = urlsplit(base_url)
        self.host, self.port = parts.hostname or "127.0.0.1", parts.port or 80
        self.key, self.model, self.timeout_s, self.keep_alive = key, model, timeout_s, keep_alive
        self.local = threading.local()

    def chat(
        self, messages: list[dict[str, str]], *, timeout_s: float | None = None, headers: dict[str, str] | None = None
    ) -> dict[str, Any]:
        """One chat completion. Returns the whole JSON answer."""
        return self.post("/v1/chat/completions", {"model": self.model, "messages": messages}, timeout_s, headers)

    def batch(self, texts: list[str], *, timeout_s: float | None = None) -> dict[str, Any]:
        """One call to the batch endpoint: up to 50 texts, one answer each, in order."""
        return self.post("/v1/batch", {"model": self.model, "inputs": texts}, timeout_s, None)

    def connection(self, timeout: float) -> http.client.HTTPConnection:
        if not self.keep_alive:
            return http.client.HTTPConnection(self.host, self.port, timeout=timeout)
        conn: http.client.HTTPConnection | None = getattr(self.local, "conn", None)
        if conn is None:
            conn = http.client.HTTPConnection(self.host, self.port, timeout=timeout)
            self.local.conn = conn
        conn.timeout = timeout
        if conn.sock is not None:
            conn.sock.settimeout(timeout)
        return conn

    def post(
        self, path: str, payload: dict[str, Any], timeout_s: float | None, headers: dict[str, str] | None
    ) -> dict[str, Any]:
        timeout = self.timeout_s if timeout_s is None else timeout_s
        if timeout <= 0:
            raise ModelTimeout("no time left for the call")
        key = self.key() if callable(self.key) else self.key
        sent = {"Content-Type": "application/json", **(headers or {})}
        if key:
            sent["Authorization"] = f"Bearer {key}"
        log.info("model call %s headers=%s", path, sent)
        conn = self.connection(timeout)
        try:
            conn.request("POST", path, json.dumps(payload, ensure_ascii=False).encode("utf-8"), sent)
            response = conn.getresponse()
            body = response.read()
            status, retry_after = response.status, response.getheader("Retry-After")
        except (TimeoutError, socket.timeout) as exc:
            conn.close()
            self.local.conn = None
            raise ModelTimeout(f"no answer from the model in {timeout:.2f} s") from exc
        except (ConnectionError, http.client.HTTPException, OSError) as exc:
            conn.close()
            self.local.conn = None
            raise ModelUnavailable(f"cannot reach the model: {exc}") from exc
        finally:
            if not self.keep_alive:
                conn.close()
        if status == 200:
            answer: dict[str, Any] = json.loads(body)
            return answer
        wait = float(retry_after) if retry_after else None
        if status in (429, 500, 502, 503):
            raise ModelUnavailable(f"model answered {status}", status, wait)
        if status == 504:
            raise ModelTimeout("the model stopped at our deadline", status)
        raise ModelRejected(f"model answered {status} for key {key}: {body[:200]!r}", status)
