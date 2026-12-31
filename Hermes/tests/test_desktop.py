"""Headless desktop integration against the same mock HTTP API."""

import os
import http.client
import json
import socket
import logging
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer
import time
import yaml

from test_ollama_client import Handler, TEST_MODEL
from test_identity_registry import AID_A, AID_B, write_registry
from test_http_aletheon import Handler as ActivationHandler
from ollama_client import OllamaClient

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")

try:
    from PySide6.QtCore import QCoreApplication, QEvent, QMetaObject, QObject, QUrl
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtQuick import QQuickItem
    from PySide6.QtQml import QQmlApplicationEngine
    from main import HermesController
    from composition import create_external_orchestrator, create_local_orchestrator
    from chrome_handoff import ChromeHandoff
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
        settings["forum"]["mode"] = "local_trial"


        def response(aid, record_id, target=None):
            content = yaml.safe_dump({
                "schema_version": "0.2", "id": record_id, "revision": 1,
                "type": "contribution", "content": "Reasoned contribution", "summary": "Short",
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
                self.assertEqual(forum.messages.rows[1]["raw"], first)
                self.assertEqual(yaml.safe_load(server.payload["messages"][-1]["content"])["content"],
                                 "Исследовать различия.")

                second = response(aid_b, "contribution:test:b", "contribution:test:a")
                analysis_button = window.findChild(QObject, "sendAnalysisButton")
                self.assertTrue(QMetaObject.invokeMethod(analysis_button, "clicked"))
                wait_for(lambda: bool(forum.secondAkf))
                self.assertEqual(forum.secondAid, aid_b)
                self.assertEqual(forum.messages.rows[2]["raw"], second)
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

                def visual_items(item):
                    yield item
                    for child in item.childItems():
                        yield from visual_items(child)

                graph = window.findChild(QQuickItem, "forumGraph")
                body = next(item for item in visual_items(graph)
                            if item.objectName() == "messageBody2")
                graph.setProperty("selected", 1)
                with patch("message_graph.yaml.safe_load") as parse, patch("forum_archive.open_forum") as load:
                    for mode, expected in enumerate(("Short", "Reasoned contribution",
                                                     "Short\n\nReasoned contribution", first)):
                        graph.setProperty("mode", mode)
                        app.processEvents()
                        self.assertEqual(body.property("text"), expected)
                        self.assertEqual(graph.property("selected"), 1)
                    parse.assert_not_called()
                    load.assert_not_called()
                tabs = window.findChild(QObject, "forumTabs")
                archive_graph = window.findChild(QQuickItem, "archiveGraph")
                self.assertEqual(tabs.property("currentIndex"), 0)
                with patch("forum_archive.open_forum") as source:
                    repo = unittest.mock.Mock()
                    source.return_value.__enter__.return_value = (repo, None)
                    repo.index_snapshot.return_value = ("head", {b"a.yaml": "oid"}, None)
                    repo.read_blobs.side_effect = lambda ids: [first.encode() for _ in ids]
                    tabs.setProperty("currentIndex", 1)
                    wait_for(lambda: bool(forum.archive.records))
                    forum.archive.select(0)
                    wait_for(lambda: forum.archive.selected == 0)
                    self.assertEqual(forum.archive.messages.rows[0]["raw"], first)
                    self.assertEqual(archive_graph.property("mode"), 0)
                    archive_graph.setProperty("mode", 1)
                    tabs.setProperty("currentIndex", 0)
                    self.assertEqual(graph.property("mode"), 3)
                    self.assertEqual(graph.property("selected"), 1)
                    self.assertEqual(forum.messages.rows[2]["raw"], second)
                    self.assertEqual(forum.secondAkf, second)
                    tabs.setProperty("currentIndex", 1)
                    app.processEvents()
                    self.assertEqual(archive_graph.property("mode"), 1)
                    self.assertEqual(repo.index_snapshot.call_count, 1)
                self.assertEqual(warnings, [])
            finally:
                del engine
                forum.deleteLater()
                hermes.deleteLater()
                QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
                root.removeHandler(handler)
                root.setLevel(previous_level)
                handler.close()


    def test_external_forum_without_ollama(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), ActivationHandler)
        server.requests = []
        server.status = 200
        server.result = yaml.safe_dump({
            "schema_version": "0.2", "id": "contribution:test:external",
            "revision": 1, "type": "contribution", "content": "External response",
            "contributors": [{"type": "aletheon", "aid": AID_A}],
        }).encode("utf-8")
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        app = QGuiApplication.instance() or QGuiApplication([])
        endpoint = f"http://127.0.0.1:{server.server_port}"
        hermes = HermesController(OllamaClient(endpoint), TEST_MODEL)

        def wait_for(predicate):
            deadline = time.monotonic() + 5
            while not predicate() and time.monotonic() < deadline:
                app.processEvents()
                time.sleep(0.02)
            self.assertTrue(predicate(), "Qt operation timed out")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_registry(root)
            settings = load_settings()
            settings["forum"]["bindings"] = {AID_A: {"url": endpoint + "/activate"}}
            settings = load_forum_settings(settings, root)
            forum = ForumController(create_external_orchestrator(settings),
                                    settings["aletheons"], root / "test.log",
                                    local_trial=False)
            engine = QQmlApplicationEngine()
            warnings = []
            engine.warnings.connect(lambda items: warnings.extend(item.toString() for item in items))
            try:
                engine.rootContext().setContextProperty("hermes", hermes)
                engine.rootContext().setContextProperty("forum", forum)
                engine.load(QUrl.fromLocalFile(str(Path(__file__).resolve().parents[1] / "Main.qml")))
                self.assertTrue(engine.rootObjects())
                wait_for(lambda: not hermes.busy)
                self.assertFalse(hermes.connected)
                self.assertEqual(server.requests, [])
                main_window = engine.rootObjects()[0]
                open_button = main_window.findChild(QObject, "openForumButton")
                self.assertTrue(open_button.property("enabled"))
                self.assertTrue(QMetaObject.invokeMethod(open_button, "clicked"))
                wait_for(lambda: any(w.objectName() == "forumWindow" for w in app.allWindows()))
                window = next(w for w in app.allWindows() if w.objectName() == "forumWindow")
                task_input = window.findChild(QObject, "forumTaskInput")
                task_button = window.findChild(QObject, "sendTaskButton")
                selector = window.findChild(QObject, "taskAidSelector")
                task_input.setProperty("text", "External routing test.")
                selector.setProperty("currentIndex", 1)
                app.processEvents()
                self.assertEqual(selector.property("currentValue"), AID_B)
                self.assertFalse(task_button.property("enabled"))
                selector.setProperty("currentIndex", 0)
                app.processEvents()
                self.assertTrue(task_button.property("enabled"))
                self.assertTrue(QMetaObject.invokeMethod(task_button, "clicked"))
                wait_for(lambda: bool(forum.firstAkf))
                self.assertEqual(forum.firstAkf.encode("utf-8"), server.result)
                self.assertEqual(server.requests[0][:3], ("/activate", AID_A, "AKF"))
                self.assertEqual(warnings, [])
            finally:
                del engine
                forum.deleteLater()
                hermes.deleteLater()
                QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


    def test_chrome_handoff_from_forum(self):
        app = QGuiApplication.instance() or QGuiApplication([])
        client = OllamaClient("http://127.0.0.1:1")
        hermes = HermesController(client, TEST_MODEL)

        def wait_for(predicate):
            deadline = time.monotonic() + 5
            while not predicate() and time.monotonic() < deadline:
                app.processEvents()
                time.sleep(0.02)
            self.assertTrue(predicate(), "Qt operation timed out")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write_registry(root)
            settings = load_settings()
            url = "https://chatgpt.com/c/example"
            settings["forum"]["bindings"] = {AID_A: {"adapter": "chrome", "url": url}}
            settings = load_forum_settings(settings, root)
            with socket.socket() as reservation:
                reservation.bind(("127.0.0.1", 0))
                port = reservation.getsockname()[1]
            with patch.dict(os.environ, {"HERMES_CHROME_TOKEN": "test-code"}):
                handoff = ChromeHandoff(10, "KD", port=port)
            forum = ForumController(create_external_orchestrator(settings, handoff.exchange),
                                    settings["aletheons"], root / "test.log",
                                    local_trial=False, chrome_handoff=handoff, cycle_settings=settings)
            engine = QQmlApplicationEngine()
            warnings = []
            engine.warnings.connect(lambda items: warnings.extend(item.toString() for item in items))
            try:
                engine.rootContext().setContextProperty("hermes", hermes)
                engine.rootContext().setContextProperty("forum", forum)
                engine.load(QUrl.fromLocalFile(str(Path(__file__).resolve().parents[1] / "Main.qml")))
                wait_for(lambda: not hermes.busy)
                main_window = engine.rootObjects()[0]
                open_button = main_window.findChild(QObject, "openForumButton")
                self.assertTrue(QMetaObject.invokeMethod(open_button, "clicked"))
                wait_for(lambda: any(w.objectName() == "forumWindow" for w in app.allWindows()))
                window = next(w for w in app.allWindows() if w.objectName() == "forumWindow")
                task_input = window.findChild(QObject, "forumTaskInput")
                task_button = window.findChild(QObject, "sendTaskButton")
                self.assertEqual([p["aid"] for p in forum.cycleParticipants], [AID_A])
                self.assertTrue(window.findChild(QObject, "chooseParticipants").property("visible"))
                self.assertFalse(window.findChild(QObject, "publishForum").property("enabled"))
                window.findChild(QObject, "directButton").setProperty("checked", True)
                task_input.setProperty("text", "Chrome test")
                self.assertTrue(QMetaObject.invokeMethod(task_button, "clicked"))
                wait_for(lambda: handoff.pending)
                self.assertEqual(handoff.aid, AID_A)
                self.assertEqual(handoff.url, url)
                self.assertEqual(yaml.safe_load(handoff.outgoing)["content"], "Chrome test")
                handoff.copyPairingCode()
                self.assertEqual(QGuiApplication.clipboard().text(), "test-code")
                self.assertEqual(handoff.port, port)
                outgoing = handoff.outgoing
                self.assertFalse(handoff.payloadClaimed)

                def poll(path, body):
                    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
                    try:
                        connection.request("POST", path, json.dumps(body), {
                            "Authorization": "Bearer test-code", "Content-Type": "application/json"
                        })
                        reply = connection.getresponse()
                        self.assertEqual(reply.status, 200)
                        return json.loads(reply.read())
                    finally:
                        connection.close()

                deadline = time.monotonic() + 3
                while True:
                    try:
                        target = poll("/target", {})
                        break
                    except ConnectionRefusedError:
                        if time.monotonic() >= deadline:
                            self.fail("Chrome transport did not start.")
                        time.sleep(0.02)
                self.assertEqual(target, {"aid": AID_A, "url": url})
                payload = poll("/probe", {"url": url})
                self.assertEqual(payload["akf"], outgoing)
                wait_for(lambda: handoff.payloadClaimed)
                response = yaml.safe_dump({
                    "schema_version": "0.2", "id": "contribution:test:chrome",
                    "revision": 1, "type": "contribution", "content": "Chrome response",
                    "contributors": [{"type": "aletheon", "aid": AID_A}],
                })
                response_input = window.findChild(QObject, "chromeResponse")
                return_button = window.findChild(QObject, "chromeReturnAkf")
                self.assertIsNotNone(response_input)
                response_input.setProperty("text", response)
                self.assertTrue(QMetaObject.invokeMethod(return_button, "clicked"))
                wait_for(lambda: not forum.busy)
                self.assertEqual(forum.firstAkf, response)
                self.assertFalse(handoff.pending)
                self.assertTrue(forum.submitTask(AID_A, "Cancel test"))
                wait_for(lambda: handoff.pending)
                handoff.cancel()
                wait_for(lambda: not forum.busy)
                self.assertIn("cancelled", forum.status)
                self.assertEqual(forum.firstAkf, "")
                self.assertEqual(warnings, [])
            finally:
                del engine
                forum.deleteLater()
                hermes.deleteLater()
                handoff.deleteLater()
                QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
