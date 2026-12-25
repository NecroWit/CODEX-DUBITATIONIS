from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import unittest

from composition import create_external_orchestrator
from http_aletheon import HttpAletheon


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.requests.append((self.path, self.headers["X-Aletheon-AID"],
                                     self.headers["X-Aletheon-Trigger"], body))
        self.send_response(self.server.status)
        self.send_header("Content-Type", "application/yaml")
        self.end_headers()
        self.wfile.write(self.server.result)

    def log_message(self, *args):
        pass


class HttpAletheonTests(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.requests = []
        self.server.status = 200
        self.server.result = b"id: result:test\ncontent: |\n  Result.\n"
        thread = Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def test_on_demand_delivery_and_kd_preserve_bytes(self):
        port = HttpAletheon("a", self.url + "/activate", 2)
        self.assertEqual(self.server.requests, [])
        akf = "id: test\ncontent: |\n  Тест  \n"
        self.assertEqual(port.activate(akf), self.server.result.decode("utf-8"))
        port.activate()
        self.assertEqual(self.server.requests, [
            ("/activate", "a", "AKF", akf.encode("utf-8")),
            ("/activate", "a", "KD", b""),
        ])

    def test_composition_uses_only_explicitly_bound_addresses(self):
        settings = {"aletheons": [
            {"aid": "a", "modus": "prime"}, {"aid": "b", "modus": "mnemon"},
            {"aid": "unbound", "modus": "prime"},
        ], "forum": {"timeout_seconds": 2, "bindings": {
            "a": {"url": self.url + "/a"}, "b": {"url": self.url + "/b"},
        }}}
        execution = create_external_orchestrator(settings)
        self.assertEqual(self.server.requests, [])
        self.assertFalse(execution.has_port("unbound"))
        with self.assertRaises(KeyError):
            execution.deliver_to_aid("unbound", "not delivered")
        first = execution.deliver_to_aid("a", "id: test\n")
        execution.deliver_to_aid("b", first)
        self.assertEqual(self.server.requests, [
            ("/a", "a", "AKF", b"id: test\n"),
            ("/b", "b", "AKF", self.server.result),
        ])

    def test_unknown_binding_rejected_before_network(self):
        with self.assertRaisesRegex(ValueError, "unregistered"):
            create_external_orchestrator({"aletheons": [], "forum": {
                "bindings": {"a": {"url": self.url}}, "timeout_seconds": 2,
            }})
        self.assertEqual(self.server.requests, [])

    def test_error_is_not_retried_or_redirected(self):
        self.server.status = 302
        with self.assertRaisesRegex(RuntimeError, "HTTP 302"):
            HttpAletheon("a", self.url, 2).activate("test")
        self.assertEqual(len(self.server.requests), 1)

    def test_remote_plain_http_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            HttpAletheon("a", "http://example.com/activate", 2)
