"""The HTTP API of the booking assistant, used by the citizen portal and the staff app (lab 2.1).

    POST /v1/booking-requests      {"text": ..., "customer": ...}  ->  201 and the draft
    GET  /v1/booking-requests/<id>                                ->  200 and the draft
    POST /v1/jobs                  {"text": ..., "customer": ...}  ->  202 and a job id
    GET  /v1/jobs/<id>                                            ->  200 and the job
    GET  /healthz                                                 ->  200

The contract with callers: 4xx means "change your request", 5xx means "our fault, try again
later" (503 says when, in Retry-After). Every answer carries the request id, in the body and in
the header X-Request-Id; drafts also carry the model and prompt versions. An error body never
holds a stack trace: the trace goes to our log, under the same request id.
"""

from __future__ import annotations

import json
import logging
import uuid
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .client import ModelRejected, ModelTimeout, ModelUnavailable
from .extract import Extractor
from .jobs import Queue
from .settings import Settings
from .store import AssistStore

Answer = tuple[int, dict[str, str], dict[str, Any]]
MAX_TEXT = 2000
log = logging.getLogger("booking.assist")


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def read_text(body: bytes) -> tuple[str, str | None]:
    try:
        request = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ApiError(400, "invalid_json", "the body is not valid JSON") from None
    if not isinstance(request, dict):
        raise ApiError(400, "invalid_json", "the body must be a JSON object")
    text = request.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ApiError(422, "text_missing", "the field text is required")
    if len(text) > MAX_TEXT:
        raise ApiError(422, "text_too_long", f"the text has {len(text)} characters; the limit is {MAX_TEXT}")
    customer = request.get("customer")
    return text, customer if isinstance(customer, str) else None


class BookingAssistant:
    def __init__(
        self, extractor: Extractor, queue: Queue, settings: Callable[[], Settings], store: AssistStore
    ) -> None:
        self.extractor = extractor
        self.queue = queue
        self.settings = settings
        self.store = store

    def handle(self, method: str, path: str, body: bytes, headers: dict[str, str]) -> Answer:
        headers = {name.lower(): value for name, value in headers.items()}
        request_id = headers.get("x-request-id") or f"req-{uuid.uuid4().hex[:12]}"
        try:
            status, out, payload = self.route(method, path, body, headers, request_id)
        except ApiError as error:
            status, out, payload = error.status, {}, {"error": error.code, "message": error.message}
        except ModelUnavailable as error:
            wait = max(1, round(error.retry_after or 2))
            busy = {"error": "model_unavailable", "message": "the assistant is busy; try again shortly"}
            status, out, payload = 503, {"Retry-After": str(wait)}, busy
        except ModelTimeout:
            late = {"error": "model_timeout", "message": "the assistant did not answer in time"}
            status, out, payload = 504, {}, late
        except ModelRejected:
            log.exception("request %s: the model refused our call", request_id)
            refused = {"error": "model_rejected", "message": "the assistant could not handle the request"}
            status, out, payload = 502, {}, refused
        except Exception:
            log.exception("request %s failed", request_id)
            status, out, payload = 500, {}, {"error": "internal", "message": "something went wrong on our side"}
        payload["request_id"] = request_id
        out["X-Request-Id"] = request_id
        return status, out, payload

    def route(self, method: str, path: str, body: bytes, headers: dict[str, str], request_id: str) -> Answer:
        if method == "POST" and path == "/v1/booking-requests":
            text, customer = read_text(body)
            result = self.extractor.run(text, customer, request_id=request_id, timeout_s=self.settings().timeout_s,
                                        headers={"X-Request-Id": request_id})
            return 201, {}, result
        if method == "GET" and path.startswith("/v1/booking-requests/"):
            tail = path.rsplit("/", 1)[1]
            row = self.store.draft(int(tail)) if tail.isdigit() else None
            if row is None:
                raise ApiError(404, "not_found", f"no draft {tail}")
            return 200, {}, {"id": row["id"], "status": "draft", "booking": json.loads(row["draft_json"]),
                             "model_version": row["model_version"], "prompt_version": row["prompt_version"]}
        if method == "POST" and path == "/v1/jobs":
            text, customer = read_text(body)
            job_id = self.queue.submit(text, customer, headers.get("idempotency-key"))
            return 202, {"Location": f"/v1/jobs/{job_id}"}, {"job_id": job_id, "status": "queued"}
        if method == "GET" and path.startswith("/v1/jobs/"):
            job = self.queue.get(path.rsplit("/", 1)[1])
            if job is None:
                raise ApiError(404, "not_found", "no such job")
            return 200, {}, job
        if method == "GET" and path == "/healthz":
            return 200, {}, {"status": "ok"}
        raise ApiError(404, "not_found", f"no route {method} {path}")


def serve(assist: BookingAssistant, port: int = 8090) -> None:
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def answer(self, method: str) -> None:
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            status, headers, payload = assist.handle(method, self.path, body, dict(self.headers.items()))
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            for name, value in headers.items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:  # noqa: N802
            self.answer("GET")

        def do_POST(self) -> None:  # noqa: N802
            self.answer("POST")

        def log_message(self, format: str, *args: object) -> None:
            return

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"The booking assistant listens on http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
