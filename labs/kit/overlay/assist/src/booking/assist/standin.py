"""A stand-in for the hosted language model behind the booking assistant, with faults you switch on.

It speaks the chat-completions shape over HTTP on this machine, needs no key from any
provider and gives the same answer to the same request every time. It is a stand-in, not a
model: it reads the booking request with rules, and it makes the mistakes a real model makes
on purpose, on a fixed share of requests, so that every lab measures the same thing.

    standin = StandIn(Faults(latency_ms=50, down=True)).start()
    standin.url                    # http://127.0.0.1:<port>
    standin.set(down=False)        # change a fault while it runs
    standin.stats()                # calls, statuses, connections, ...
    standin.stop()

Model versions: m-2026-09 (the pinned one), m-2026-10 (dates fixed), m-2026-11 (the provider's
newest: wraps the JSON in a code fence and writes hours as text). "latest" means `Faults.latest`.
"""

from __future__ import annotations

import hashlib
import json
import re
import socket
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .traffic import PURPOSES, normalise

VERSIONS = ("m-2026-09", "m-2026-10", "m-2026-11")
MAX_BATCH = 50


@dataclass
class Faults:
    latency_ms: int = 20  # time to answer one request
    slow_every: int = 0  # every k-th call is slow (0: none)
    slow_ms: int = 0  # extra time of a slow call
    fail_every: int = 0  # every k-th call answers 503 (0: none)
    down: bool = False  # every call answers 503
    rate_per_s: int = 0  # accepted requests per second; more answer 429 (0: no limit)
    handshake_ms: int = 0  # cost of opening a connection (TCP and TLS on a real network)
    chunk_ms: int = 40  # time between two pieces of a streamed answer
    per_item_ms: int = 2  # extra time per item of a batch
    latest: str = "m-2026-09"  # what the alias "latest" points at
    keys: list[str] = field(default_factory=list)  # accepted keys; empty: no key needed


@dataclass
class Call:
    n: int
    path: str
    started: float
    ended: float = 0.0
    status: int = 0
    text: str = ""
    request_id: str = ""
    stopped_by_deadline: bool = False


def bucket(text: str) -> int:
    """0 to 99, fixed for a request text: decides which planted mistake, if any, it gets."""
    return int(hashlib.sha256(normalise(text).encode("utf-8")).hexdigest()[:8], 16) % 100


def read_request(text: str) -> dict[str, Any]:
    """What a careful reader takes from the request: the right answer."""

    def number(*patterns: str) -> int | None:
        for pattern in patterns:
            found = re.search(pattern, text)
            if found:
                return int(found.group(1))
        return None

    venue = re.search(r"\bV-\d\d\b", text)
    day = re.search(r"\b\d{4}-\d{2}-\d{2}\b", text)
    purpose = next((code for code, words in PURPOSES.items() if any(w in text for w in words)), "other")
    return {
        "venue_id": venue.group(0) if venue else None,
        "date": day.group(0) if day else None,
        "start_hour": number(r"(\d{1,2}):00"),
        "hours": number(r"for (\d+) hours", r"لمدة (\d+) ساعات"),
        "attendees": number(r"(\d+) people", r"لعدد (\d+)", r"العدد (\d+)"),
        "purpose": purpose,
    }


def answer(text: str, version: str, repair: bool = False) -> str:
    """The message content the stand-in returns for one request."""
    draft = read_request(text)
    b = bucket(text)
    if b < 4 and version == "m-2026-09" and not repair and draft["date"]:
        y, m, d = str(draft["date"]).split("-")
        draft["date"] = f"{d}/{m}/{y}"  # a date in the wrong format
    elif 4 <= b < 7 and not repair:
        draft["attendees"] = f"about {draft['attendees']}"  # a number written as words
    elif 7 <= b < 9:
        draft["venue_id"] = None  # the model did not find the venue; a repair does not help
    elif b == 9 and not repair:
        draft["hours"] = 0
        draft["price"] = 0  # a field nobody asked for
    if version == "m-2026-11":
        draft["hours"] = str(draft["hours"])
        return "```json\n" + json.dumps(draft, ensure_ascii=False) + "\n```"
    return json.dumps(draft, ensure_ascii=False)


def notice(text: str) -> list[str]:
    """A short reply, streamed in pieces."""
    draft = read_request(text)
    words = (
        f"Your request for {draft['venue_id']} on {draft['date']} from {draft['start_hour']}:00 "
        f"for {draft['hours']} hours has been received. A member of staff will confirm it, "
        "and the deposit is due within two days of the confirmation."
    ).split(" ")
    return [" ".join(words[i : i + 3]) + " " for i in range(0, len(words), 3)]


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # many callers may connect at once
    daemon_threads = True


class StandIn:
    def __init__(self, faults: Faults | None = None) -> None:
        self.faults = faults or Faults()
        self.lock = threading.Lock()
        self.reset()
        self.server: ThreadingHTTPServer | None = None

    def reset(self) -> None:
        with self.lock:
            self.calls: list[Call] = []
            self.statuses: dict[int, int] = {}
            self.connections = 0
            self.items = 0
            self.in_flight = 0
            self.max_in_flight = 0
            self.accepted: deque[float] = deque()

    def set(self, **changes: Any) -> None:
        for name, value in changes.items():
            if not hasattr(self.faults, name):
                raise AttributeError(f"no fault named {name}")
            setattr(self.faults, name, value)

    @property
    def url(self) -> str:
        assert self.server is not None, "start() first"
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def start(self, port: int = 0) -> StandIn:
        self.server = Server(("127.0.0.1", port), make_handler(self))
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def stop(self) -> None:
        if self.server:
            self.server.shutdown()
            self.server.server_close()

    def stats(self) -> dict[str, Any]:
        with self.lock:
            return {
                "calls": len(self.calls),
                "statuses": dict(sorted(self.statuses.items())),
                "connections": self.connections,
                "items": self.items,
                "max_in_flight": self.max_in_flight,
                "stopped_by_deadline": sum(c.stopped_by_deadline for c in self.calls),
            }

    # decisions taken for one call, in order: key, limit, outage, then the work
    def admit(self, call: Call, key: str) -> tuple[int, dict[str, Any], dict[str, str]]:
        f = self.faults
        if f.keys and key not in f.keys:
            return 401, {"error": {"type": "authentication", "message": "the key is not valid"}}, {}
        now = time.monotonic()
        with self.lock:
            while self.accepted and now - self.accepted[0] >= 1.0:
                self.accepted.popleft()
            if f.rate_per_s and len(self.accepted) >= f.rate_per_s:
                limit = f"limit of {f.rate_per_s} requests per second"
                return 429, {"error": {"type": "rate_limit", "message": limit}}, {"Retry-After": "1"}
            self.accepted.append(now)
        if f.down or (f.fail_every and call.n % f.fail_every == 0):
            return 503, {"error": {"type": "unavailable", "message": "the model is overloaded"}}, {"Retry-After": "2"}
        return 0, {}, {}


def make_handler(standin: StandIn) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def setup(self) -> None:
            super().setup()
            self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            with standin.lock:
                standin.connections += 1
            if standin.faults.handshake_ms:
                time.sleep(standin.faults.handshake_ms / 1000)

        def log_message(self, format: str, *args: object) -> None:
            return

        def send_json(self, status: int, payload: dict[str, Any], headers: dict[str, str] | None = None) -> None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:  # noqa: N802
            if self.path == "/v1/models":
                self.send_json(200, {"data": [{"id": v} for v in VERSIONS], "latest": standin.faults.latest})
            else:
                self.send_json(404, {"error": {"type": "not_found", "message": "no such path"}})

        def do_POST(self) -> None:  # noqa: N802
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b""
            with standin.lock:
                request_id = self.headers.get("X-Request-Id", "")
                call = Call(len(standin.calls) + 1, self.path, time.monotonic(), request_id=request_id)
                standin.calls.append(call)
                standin.in_flight += 1
                standin.max_in_flight = max(standin.max_in_flight, standin.in_flight)
            try:
                status = self.serve(call, raw)
            finally:
                with standin.lock:
                    standin.in_flight -= 1
                    call.ended, call.status = time.monotonic(), status
                    standin.statuses[status] = standin.statuses.get(status, 0) + 1

        def serve(self, call: Call, raw: bytes) -> int:
            if self.path not in ("/v1/chat/completions", "/v1/batch"):
                self.send_json(404, {"error": {"type": "not_found", "message": "no such path"}})
                return 404
            try:
                body = json.loads(raw or b"{}")
            except json.JSONDecodeError:
                self.send_json(400, {"error": {"type": "invalid_request", "message": "body is not JSON"}})
                return 400
            key = self.headers.get("Authorization", "").removeprefix("Bearer ").strip()
            status, payload, headers = standin.admit(call, key)
            if status:
                self.send_json(status, payload, headers)
                return status
            f = standin.faults
            model = str(body.get("model") or "latest")
            version = f.latest if model == "latest" else model
            if version not in VERSIONS:
                self.send_json(404, {"error": {"type": "model_not_found", "message": f"no model {model}"}})
                return 404
            work = f.latency_ms + (f.slow_ms if f.slow_every and call.n % f.slow_every == 0 else 0)
            if self.path == "/v1/batch":
                inputs = body.get("inputs")
                if not isinstance(inputs, list) or not inputs or len(inputs) > MAX_BATCH:
                    message = f"inputs: a list of 1 to {MAX_BATCH} texts"
                    self.send_json(400, {"error": {"type": "invalid_request", "message": message}})
                    return 400
                time.sleep((work + f.per_item_ms * len(inputs)) / 1000)
                with standin.lock:
                    standin.items += len(inputs)
                self.send_json(200, {"model": version, "outputs": [answer(str(t), version) for t in inputs]})
                return 200
            messages = body.get("messages") or []
            asked = [str(m.get("content", "")) for m in messages if m.get("role") == "user"]
            text = next((a for a in reversed(asked) if "Validation errors" not in a), "")
            call.text = text
            if not text.strip():
                self.send_json(400, {"error": {"type": "invalid_request", "message": "the request has no user text"}})
                return 400
            with standin.lock:
                standin.items += 1
            budget = self.headers.get("X-Deadline-Ms")
            if budget is not None and float(budget) < work:
                time.sleep(max(0.0, float(budget)) / 1000)  # it stops when the caller's time is up
                call.stopped_by_deadline = True
                stopped = {"type": "deadline_exceeded", "message": "stopped at the caller's deadline"}
                self.send_json(504, {"error": stopped})
                return 504
            if body.get("stream"):
                return self.stream(text, version, work)
            time.sleep(work / 1000)
            repair = any("Validation errors" in str(m.get("content", "")) for m in messages)
            content = answer(text, version, repair)
            usage = {"prompt_tokens": 60 + len(text) // 4, "completion_tokens": 12 + len(content) // 4}
            self.send_json(200, {
                "id": f"cmpl-{call.n:06d}", "object": "chat.completion", "model": version,
                "choices": [
                    {"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}
                ],
                "usage": usage,
            })
            return 200

        def stream(self, text: str, version: str, work: int) -> int:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            time.sleep(work / 1000)
            pieces = notice(text)
            for i, piece in enumerate(pieces):
                finish = "stop" if i == len(pieces) - 1 else None
                choice = {"index": 0, "delta": {"content": piece}, "finish_reason": finish}
                event = {"model": version, "choices": [choice]}
                self.chunk(("data: " + json.dumps(event, ensure_ascii=False) + "\n\n").encode("utf-8"))
                time.sleep(standin.faults.chunk_ms / 1000)
            self.chunk(b"data: [DONE]\n\n")
            self.wfile.write(b"0\r\n\r\n")
            self.wfile.flush()
            return 200

        def chunk(self, data: bytes) -> None:
            self.wfile.write(f"{len(data):x}\r\n".encode("ascii") + data + b"\r\n")
            self.wfile.flush()

    return Handler
