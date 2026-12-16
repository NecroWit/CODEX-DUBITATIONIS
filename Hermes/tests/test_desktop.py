"""Headless desktop integration against the same mock HTTP API."""

import os
import unittest
from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer
import time

from test_ollama_client import Handler
from ollama_client import OllamaClient

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")

try:
    from PySide6.QtCore import QUrl
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlApplicationEngine
    from main import HermesController
except ImportError:
    HermesController = None


@unittest.skipIf(HermesController is None, "PySide6 not installed")
class DesktopTests(unittest.TestCase):
    def test_connect_and_chat(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.chat_response = {"message": {"role": "assistant", "content": "Received."}, "done": True}
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        app = QGuiApplication.instance() or QGuiApplication([])
        controller = HermesController()
        controller._client = OllamaClient(f"http://127.0.0.1:{server.server_port}")
        engine = QQmlApplicationEngine()
        warnings = []
        engine.warnings.connect(lambda items: warnings.extend(item.toString() for item in items))
        try:
            engine.rootContext().setContextProperty("hermes", controller)
            qml = Path(__file__).resolve().parents[1] / "Main.qml"
            engine.load(QUrl.fromLocalFile(str(qml)))
            self.assertTrue(engine.rootObjects())

            def wait_for_request():
                deadline = time.monotonic() + 5
                while controller.busy and time.monotonic() < deadline:
                    app.processEvents()
                    time.sleep(0.02)
                self.assertFalse(controller.busy, controller.status)

            wait_for_request()
            self.assertTrue(controller.connected, controller.status)
            self.assertTrue(controller.send("Connection check"))
            wait_for_request()
            self.assertIn("Assistant:\nReceived.", controller.transcript)
            controller.clearChat()
            self.assertEqual(controller.transcript, "")
            self.assertTrue(controller.startHandoff("Evaluate a proposal"))
            wait_for_request()
            self.assertEqual(controller.status, "Handoff completed.")
            self.assertIn("Author → Reviewer:\nReceived.", controller.transcript)
            self.assertIn("Reviewer → Author:\nReceived.", controller.transcript)
            controller.clearChat()
            self.assertEqual(controller.transcript, "")
            self.assertEqual(warnings, [])
        finally:
            del engine
