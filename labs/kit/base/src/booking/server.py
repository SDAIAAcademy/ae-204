"""A small HTTP server around the Api, for local use. It listens on this machine only."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlsplit

from .api import Api

MAX_BODY = 64 * 1024


def make_handler(api: Api) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def _answer(self, status: int, payload: dict[str, object]) -> None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _dispatch(self, method: str) -> None:
            parts = urlsplit(self.path)
            body: object = None
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY:
                self._answer(413, {"error": "too_large", "message": "body too large"})
                return
            if length:
                try:
                    body = json.loads(self.rfile.read(length))
                except json.JSONDecodeError:
                    self._answer(400, {"error": "invalid", "message": "body is not JSON"})
                    return
            status, payload = api.handle(
                method, parts.path, body, dict(self.headers.items()), dict(parse_qsl(parts.query))
            )
            self._answer(status, payload)

        def do_GET(self) -> None:  # noqa: N802 (the name is fixed by http.server)
            self._dispatch("GET")

        def do_POST(self) -> None:  # noqa: N802
            self._dispatch("POST")

        def log_message(self, format: str, *args: object) -> None:
            return  # the audit table is the record; no request log on the console

    return Handler


def serve(api: Api, port: int) -> None:
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(api))
    print(f"The booking service listens on http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
