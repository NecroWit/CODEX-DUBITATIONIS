"""Headless desktop integration against the same mock HTTP API."""

import os
import logging
import tempfile
import unittest
from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer
import time
import yaml

from test_ollama_client import Handler, TEST_MODEL
from test_identity_registry import write_registry
from ollama_client import OllamaClient

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")

try:
    from PySide6.QtCore import QCoreApplication, QEvent, QMetaObject, QObject, QUrl
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQml import QQmlApplicationEngine
    from main import HermesController
    from composition import create_local_orchestrator
    from forum_controller import ForumController
    from settings import load_forum_settings, load_settings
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
        client = OllamaClient(f"http://127.0.0.1:{server.server_port}")
        controller = HermesController(client, TEST_MODEL)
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
            self.assertEqual(warnings, [])
        finally:
            del engine

    def test_forum_window_delivers_two_akf_by_aid_and_logs(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        app = QGuiApplication.instance() or QGuiApplication([])
        client = OllamaClient(f"http://127.0.0.1:{server.server_port}")
        settings = load_settings()
        settings["ollama"]["model"] = TEST_MODEL


        def response(aid, record_id, target=None):
            content = yaml.safe_dump({
                "schema_version": "0.2", "id": record_id, "revision": 1,
                "type": "contribution", "content": "Reasoned contribution",
                "contributors": [{"type": "aletheon", "aid": aid}],
                "relations": ([{"type": "related_to", "target": target,
                                "revision": 1}] if target else []),
            })
            server.chat_response = {"message": {"content": content}, "done": True,
                                    "prompt_eval_count": 10, "eval_count": 5}
            return content

        def wait_for(predicate):
            deadline = time.monotonic() + 5
            while not predicate() and time.monotonic() < deadline:
                app.processEvents()
                time.sleep(0.02)
            self.assertTrue(predicate(), "Qt operation timed out")

        with tempfile.TemporaryDirectory() as directory:
            root_path = Path(directory)
            write_registry(root_path)
            settings = load_forum_settings(settings, root_path)
            aid_a, aid_b = [p["aid"] for p in settings["aletheons"]]
            log_path = root_path / "test.log"
            handler = logging.FileHandler(log_path, encoding="utf-8")
            root = logging.getLogger()
            previous_level = root.level
            root.setLevel(logging.INFO)
            root.addHandler(handler)
            hermes = HermesController(client, TEST_MODEL)
            forum = ForumController(create_local_orchestrator(settings, client),
                                    settings["aletheons"], log_path)
            engine = QQmlApplicationEngine()
            warnings = []
            engine.warnings.connect(lambda items: warnings.extend(item.toString() for item in items))
            try:
                engine.rootContext().setContextProperty("hermes", hermes)
                engine.rootContext().setContextProperty("forum", forum)
                engine.load(QUrl.fromLocalFile(str(Path(__file__).resolve().parents[1] / "Main.qml")))
                self.assertTrue(engine.rootObjects())
                wait_for(lambda: hermes.connected)
                main_window = engine.rootObjects()[0]
                open_button = main_window.findChild(QObject, "openForumButton")
                self.assertTrue(QMetaObject.invokeMethod(open_button, "clicked"))
                wait_for(lambda: any(w.objectName() == "forumWindow" for w in app.allWindows()))
                window = next(w for w in app.allWindows() if w.objectName() == "forumWindow")

                task_selector = window.findChild(QObject, "taskAidSelector")
                analysis_selector = window.findChild(QObject, "analysisAidSelector")
                self.assertEqual(task_selector.property("currentText"), f"Мнемон · {aid_a}")
                self.assertEqual(task_selector.property("currentValue"), aid_a)
                self.assertEqual(analysis_selector.property("currentText"), f"Эволон · {aid_b}")
                self.assertEqual(analysis_selector.property("currentValue"), aid_b)
                first = response(aid_a, "contribution:test:a")
                task_input = window.findChild(QObject, "forumTaskInput")
                task_button = window.findChild(QObject, "sendTaskButton")
                task_input.setProperty("text", "Исследовать различия.")
                self.assertTrue(QMetaObject.invokeMethod(task_button, "clicked"))
                wait_for(lambda: bool(forum.firstAkf))
                self.assertEqual(forum.firstAid, aid_a)
                self.assertEqual(window.findChild(QObject, "firstAkfOutput").property("text"), first)
                self.assertEqual(yaml.safe_load(server.payload["messages"][-1]["content"])["content"],
                                 "Исследовать различия.")

                second = response(aid_b, "contribution:test:b", "contribution:test:a")
                analysis_button = window.findChild(QObject, "sendAnalysisButton")
                self.assertTrue(QMetaObject.invokeMethod(analysis_button, "clicked"))
                wait_for(lambda: bool(forum.secondAkf))
                self.assertEqual(forum.secondAid, aid_b)
                self.assertEqual(window.findChild(QObject, "secondAkfOutput").property("text"), second)
                self.assertEqual(len(server.payload["messages"]), 2)
                self.assertEqual(server.payload["messages"][-1]["content"], first)
                self.assertIn(aid_b, server.payload["messages"][0]["content"])
                self.assertNotIn("DO NOT TRANSFER PERSONAL MEMORY", str(server.payload))
                self.assertIn("Basic AKF checks passed", forum.status)
                handler.flush()
                log = log_path.read_text(encoding="utf-8")
                self.assertIn(first, log)
                self.assertIn(second, log)
                self.assertIn("input_tokens=10 output_tokens=5", log)
                self.assertIn("sha256=", log)
                self.assertEqual(warnings, [])
            finally:
                del engine
                forum.deleteLater()
                hermes.deleteLater()
                QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
                root.removeHandler(handler)
                root.setLevel(previous_level)
                handler.close()
