import json
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from ollama_client import DEFAULT_MODEL, OllamaClient, OllamaError


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/tags":
            self.respond({"models": [{"name": DEFAULT_MODEL}]})
        else:
            self.respond({"error": "Not found"}, 404)

    def do_POST(self):
        if self.path != "/api/chat":
            self.respond({"error": "Not found"}, 404)
            return
        self.server.payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.server.payload["model"] == "missing":
            self.respond({"error": "model not found"}, 404)
        else:
            self.respond(self.server.chat_response)


class OllamaClientTests(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.chat_response = {"message": {"role": "assistant", "content": "Received."}, "done": True}
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.client = OllamaClient(f"http://127.0.0.1:{self.server.server_port}")

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def test_list_models(self):
        self.assertEqual(self.client.list_models(), [DEFAULT_MODEL])

    def test_chat_sends_history_and_returns_content(self):
        messages = [
            {"role": "user", "content": "First message"},
            {"role": "assistant", "content": "First response"},
            {"role": "user", "content": "Second message"},
        ]
        self.assertEqual(self.client.chat(DEFAULT_MODEL, messages), "Received.")
        self.assertEqual(self.server.payload, {
            "model": DEFAULT_MODEL, "messages": messages, "stream": False
        })

    def test_http_error(self):
        with self.assertRaisesRegex(OllamaError, "404.*model not found"):
            self.client.chat("missing", [])

    def test_incomplete_response(self):
        self.server.chat_response = {"message": {"content": "partial"}, "done": False}
        with self.assertRaisesRegex(OllamaError, "incomplete"):
            self.client.chat(DEFAULT_MODEL, [])
