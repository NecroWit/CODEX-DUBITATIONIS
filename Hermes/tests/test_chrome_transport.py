import http.client
import json
import threading
import time
import socket
import unittest
from hashlib import sha256

from Chrome.probe import choose_binding
from Chrome.transport import ProbeServer, serve_request


class ChromeTransportTests(unittest.TestCase):
    def setUp(self):
        self.url = "https://chatgpt.com/c/1234-abcd"
        self.akf = "schema_version: '0.2'\ncontent: |\n  Проба Ω  \n"
        self.server = ProbeServer(("127.0.0.1", 0), "test-aid", self.url, self.akf, "test-code")
        self.worker = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.worker.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join()

    def post(self, path, data, token="test-code"):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        try:
            connection.request("POST", path, json.dumps(data), {
                "Authorization": "Bearer " + token, "Content-Type": "application/json"
            })
            response = connection.getresponse()
            return response.status, response.read()
        finally:
            connection.close()

    def test_target_lookup_is_non_consuming_and_private(self):
        code, body = self.post("/target", {})
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body), {"aid": "test-aid", "url": self.url})
        self.assertFalse(self.server.delivered)

    def test_bad_token_and_wrong_url_do_not_consume(self):
        self.assertEqual(self.post("/target", {}, "wrong")[0], 401)
        self.assertEqual(self.post("/probe", {"url": self.url}, "wrong")[0], 401)
        self.assertEqual(self.post("/probe", {"url": "wrong"})[0], 409)
        self.assertFalse(self.server.delivered)

    def test_payload_is_unchanged_and_consumed_once(self):
        code, body = self.post("/probe", {"url": self.url})
        self.assertEqual(code, 200)
        payload = json.loads(body)
        self.assertEqual(payload["akf"], self.akf)
        self.assertEqual(payload["sha256"], sha256(self.akf.encode()).hexdigest())
        self.assertEqual(self.post("/probe", {"url": self.url})[0], 410)

    def test_existing_configuration_binding(self):
        settings = {"forum": {"bindings": {"a": {"adapter": "chrome", "url": self.url}}}}
        self.assertEqual(choose_binding(settings, "a"), ("a", self.url))
        with self.assertRaises(ValueError):
            choose_binding(settings, "b")

    def test_cancel_closes_one_shot_listener(self):
        stop = threading.Event()
        with socket.socket() as reservation:
            reservation.bind(("127.0.0.1", 0))
            port = reservation.getsockname()[1]
        outcomes = []
        worker = threading.Thread(target=lambda: outcomes.append(
            serve_request("test-aid", self.url, self.akf, "test-code", 10, port, stop)
        ), daemon=True)
        worker.start()
        try:
            deadline = time.monotonic() + 2
            while True:
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                        break
                except OSError:
                    if time.monotonic() >= deadline:
                        self.fail("Listener did not start.")
                    time.sleep(0.01)
            stop.set()
            worker.join(4)
            self.assertFalse(worker.is_alive())
            self.assertEqual(outcomes, [False])
            with self.assertRaises(OSError):
                socket.create_connection(("127.0.0.1", port), timeout=0.2)
        finally:
            stop.set()
            worker.join(4)
