"""Small local HTTP adapter for the existing AWS Lambda handler.

This keeps the Lambda entry point unchanged and uses only Python's standard
library, so local development does not need AWS SAM or a web framework.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
from urllib.parse import unquote, urlsplit

from app import handler

DIST_DIR = Path(__file__).resolve().parent.parent / "dist"


class LocalApiHandler(BaseHTTPRequestHandler):
    def _dispatch(self):
        parsed = urlsplit(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length else "{}"
        event = {
            "httpMethod": self.command,
            "path": parsed.path,
            "headers": dict(self.headers.items()),
            "body": body,
            "isBase64Encoded": False,
        }
        result = handler(event, None)
        response_body = result.get("body", "")
        if isinstance(response_body, dict):
            response_body = json.dumps(response_body, ensure_ascii=False)
        payload = response_body.encode("utf-8")

        self.send_response(int(result.get("statusCode", 200)))
        headers = dict(result.get("headers", {}))
        headers.setdefault("Access-Control-Allow-Origin", os.environ.get("CORS_ORIGIN", "*"))
        headers.setdefault("Access-Control-Allow-Headers", "content-type")
        headers.setdefault("Access-Control-Allow-Methods", "POST,OPTIONS")
        headers.setdefault("Content-Type", "application/json; charset=utf-8")
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if payload and self.command != "HEAD":
            self.wfile.write(payload)

    def do_OPTIONS(self):
        self._dispatch()

    def do_POST(self):
        self._dispatch()

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/health":
            self._send_bytes(200, b'{"status":"ok"}', "application/json; charset=utf-8")
            return
        if path.startswith("/api/"):
            self._send_bytes(404, b'{"error":"Endpoint not found."}', "application/json; charset=utf-8")
            return
        if not DIST_DIR.is_dir():
            self._send_bytes(503, b'{"error":"Frontend build is unavailable."}', "application/json; charset=utf-8")
            return

        relative_path = unquote(path.lstrip("/"))
        candidate = (DIST_DIR / relative_path).resolve()
        try:
            candidate.relative_to(DIST_DIR.resolve())
        except ValueError:
            self._send_bytes(404, b"Not found", "text/plain; charset=utf-8")
            return
        if not candidate.is_file():
            candidate = DIST_DIR / "index.html"
        if not candidate.is_file():
            self._send_bytes(404, b"Not found", "text/plain; charset=utf-8")
            return
        content_type = mimetypes.guess_type(candidate.name)[0] or "application/octet-stream"
        if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
            content_type += "; charset=utf-8"
        self._send_bytes(200, candidate.read_bytes(), content_type)

    def do_HEAD(self):
        self.do_GET()

    def _send_bytes(self, status, payload, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(payload)

    def log_message(self, fmt, *args):
        # Avoid logging student IP addresses, request paths, or bodies.
        pass


if __name__ == "__main__":
    host = os.environ.get("LOCAL_API_HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", os.environ.get("LOCAL_API_PORT", "3000")))
    server = ThreadingHTTPServer((host, port), LocalApiHandler)
    print(f"CampusCare local API listening on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
