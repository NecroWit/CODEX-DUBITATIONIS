"""Loopback-only, one-shot AKF delivery; independent of Hermes orchestration."""

from hashlib import sha256
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import secrets
import time
from threading import Event
from urllib.parse import urlsplit


HOST = "127.0.0.1"
DEFAULT_PORT = 8765


class ProbeServer(HTTPServer):
    """Target discovery is non-consuming; one authorized payload is served."""

    def __init__(self, address: tuple[str, int], aid: str, url: str, akf: str, token: str):
        super().__init__(address, ProbeHandler)
        self.token = token
        self.payload = {
            "aid": aid,
            "url": url,
            "akf": akf,
            "sha256": sha256(akf.encode("utf-8")).hexdigest(),
        }
        self.delivered = False
        self.timeout = 0.25

    def get_request(self):
        client, address = super().get_request()
        client.settimeout(3)
        return client, address


class ProbeHandler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass  # Do not log authorization headers or message bodies.

    def reply(self, status: int, data: bytes, content_type: str = "text/plain; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        server = self.server
        if self.path not in ("/target", "/probe") or self.headers.get("Host") != f"{HOST}:{server.server_port}":
            return self.reply(404, b"Unknown endpoint")
        authorization = self.headers.get("Authorization", "")
        if not secrets.compare_digest(authorization.encode("utf-8"), ("Bearer " + server.token).encode("utf-8")):
            return self.reply(401, b"Invalid pairing code")
        if server.delivered:
            return self.reply(410, b"Probe already consumed")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                raise ValueError
            request = json.loads(self.rfile.read(length))
            if not isinstance(request, dict):
                raise ValueError
        except (ValueError, OSError):
            return self.reply(400, b"Invalid request")
        if self.path == "/target":
            target = {key: server.payload[key] for key in ("aid", "url")}
            return self.reply(200, json.dumps(target).encode("utf-8"), "application/json; charset=utf-8")
        if request.get("url") != server.payload["url"]:
            return self.reply(409, b"Wrong chat. Open the exact bound URL.")
        body = json.dumps(server.payload, ensure_ascii=False).encode("utf-8")
        server.delivered = True  # At-most-once even if the HTTP response fails.
        self.reply(200, body, "application/json; charset=utf-8")


def serve_request(aid: str, url: str, akf: str, token: str,
                  timeout: float, port: int = DEFAULT_PORT,
                  stop: Event | None = None) -> bool:
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc != "chatgpt.com" or not parsed.path.startswith("/c/"):
        raise ValueError("The binding must point to an existing https://chatgpt.com/c/... conversation.")
    if not akf.strip():
        raise ValueError("Empty AKF.")
    if not token or not 0 < timeout or not 0 < port <= 65535:
        raise ValueError("Invalid Chrome transport configuration.")
    if stop is not None and stop.is_set():
        return False
    with ProbeServer((HOST, port), aid, url, akf, token) as server:
        print(f"AID: {aid}\nTarget: {url}\nAKF UTF-8 bytes: {len(akf.encode('utf-8'))}")
        print(f"AKF SHA-256: {server.payload['sha256']}")
        print(f"Listening on {HOST}:{port} for {timeout:g} seconds.", flush=True)
        deadline = time.monotonic() + timeout
        while (not server.delivered and time.monotonic() < deadline
               and (stop is None or not stop.is_set())):
            server.handle_request()
        if server.delivered:
            print("HTTP payload consumed by Chrome request. Chat submission is not confirmed.")
        elif stop is not None and stop.is_set():
            print("Chrome transport cancelled.")
        else:
            print("Timed out: no authorized delivery.")
        return server.delivered


