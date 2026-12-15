"""The HTTP API of the booking assistant, used by the citizen portal and the staff app (lab 2.1).

    POST /v1/booking-requests      {"text": ..., "customer": ...}  ->  201 and the draft
    GET  /v1/booking-requests/<id>                                ->  200 and the draft
    POST /v1/jobs                  {"text": ..., "customer": ...}  ->  202 and a job id
    GET  /v1/jobs/<id>                                            ->  200 and the job
    GET  /healthz                                                 ->  200

`handle` takes the method, the path, the raw body and the headers, and returns the status,
the headers and the JSON body of the answer. `serve` puts it on a port.
"""

from __future__ import annotations

import json
import traceback
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .extract import Extractor
from .jobs import Queue
from .settings import Settings
from .store import AssistStore

Answer = tuple[int, dict[str, str], dict[str, Any]]
MAX_TEXT = 2000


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
        try:
            return self.route(method, path, body, headers)
        except Exception:
            return 500, {}, {"error": "internal", "detail": traceback.format_exc()}

    def route(self, method: str, path: str, body: bytes, headers: dict[str, str]) -> Answer:
        if method == "POST" and path == "/v1/booking-requests":
            request = json.loads(body)
            result = self.extractor.run(request["text"], request.get("customer"), timeout_s=self.settings().timeout_s)
            return 201, {}, result
        if method == "GET" and path.startswith("/v1/booking-requests/"):
            row = self.store.draft(int(path.rsplit("/", 1)[1]))
            assert row is not None
            return 200, {}, {"id": row["id"], "status": "draft", "booking": json.loads(row["draft_json"])}
        if method == "POST" and path == "/v1/jobs":
            request = json.loads(body)
            job_id = self.queue.submit(request["text"], request.get("customer"), headers.get("idempotency-key"))
            return 202, {"Location": f"/v1/jobs/{job_id}"}, {"job_id": job_id, "status": "queued"}
        if method == "GET" and path.startswith("/v1/jobs/"):
            job = self.queue.get(path.rsplit("/", 1)[1])
            assert job is not None
            return 200, {}, job
        if method == "GET" and path == "/healthz":
            return 200, {}, {"status": "ok"}
        return 404, {}, {"error": "not_found", "message": f"no route {method} {path}"}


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
