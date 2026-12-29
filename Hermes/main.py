"""Hermes desktop entry point."""

import logging
import sys
from pathlib import Path

import yaml

from PySide6.QtCore import QObject, Property, QUrl, Signal, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from background_operation import BackgroundOperation
from chrome_handoff import ChromeHandoff
from Chrome.transport import DEFAULT_PORT
from composition import create_external_orchestrator, create_local_orchestrator
from forum_controller import ForumController
from ollama_client import OllamaClient
from session_log import configure_logging
from settings import load_forum_settings, load_settings


class HermesController(QObject):
    stateChanged = Signal()
    responseReceived = Signal()

    def __init__(self, client: OllamaClient, model: str):
        super().__init__()
        self._client = client
        self._model = model
        self._connected = False
        self._busy = False
        self._status = "Not connected"
        self._messages = []
        self._worker = BackgroundOperation(self)
        self._worker.completed.connect(self._receive_result)

    @Property(str, constant=True)
    def endpoint(self):
        return self._client.base_url

    @Property(str, notify=stateChanged)
    def modelName(self):
        return self._model

    @Property(bool, notify=stateChanged)
    def connected(self):
        return self._connected

    @Property(bool, notify=stateChanged)
    def busy(self):
        return self._busy

    @Property(str, notify=stateChanged)
    def status(self):
        return self._status

    @Property(str, notify=stateChanged)
    def transcript(self):
        return "\n\n".join(
            f"{message['role'].capitalize()}:\n{message['content']}"
            for message in self._messages
        )

    def _start(self, operation, function):
        self._busy = True
        self.stateChanged.emit()

        self._worker.start(operation, function)

    @Slot()
    def connectOllama(self):
        if self._busy:
            return
        self._connected = False
        self._status = "Checking local Ollama..."
        self._start("connect", self._client.list_models)

    @Slot(str, result=bool)
    def send(self, prompt):
        if self._busy or not self._connected or not prompt.strip():
            return False

        messages = self._messages + [{"role": "user", "content": prompt}]
        model = self._model
        self._status = "Waiting for the model..."
        self._start("chat", lambda: (messages, self._client.chat(model, messages)))
        return True

    @Slot()
    def clearChat(self):
        if not self._busy:
            self._messages.clear()
            self.stateChanged.emit()

    def _receive_result(self, operation, result, error):
        self._busy = False
        if error is not None:
            self._status = error
        elif operation == "connect":
            match = next(
                (name for name in result if name.lower() == self._model.lower()),
                None,
            )
            self._connected = match is not None
            if match:
                self._model = match
                self._status = "Connected. Model available."
            else:
                self._status = f"Ollama is running, but {self._model} is not installed."
        else:
            messages, answer = result
            self._messages = messages + [{"role": "assistant", "content": answer}]
            self._status = "Response received."
        self.stateChanged.emit()
        if operation == "chat" and error is None:
            self.responseReceived.emit()


def main():
    app = QGuiApplication(sys.argv)
    app.setApplicationName("Hermes")
    settings = load_settings()
    client = OllamaClient(settings["ollama"]["url"])
    controller = HermesController(client, settings["ollama"]["model"])
    log_path = configure_logging()
    registry_error = ""
    handoff = ChromeHandoff(
        settings["forum"]["chrome_timeout_seconds"],
        settings["forum"]["kd_prompt"],
        port=settings["forum"].get("chrome_port", DEFAULT_PORT),
    )
    local_trial = settings["forum"]["mode"] == "local_trial"
    try:
        forum_settings = load_forum_settings(settings)
        if local_trial:
            execution = create_local_orchestrator(forum_settings, client)
        elif settings["forum"]["mode"] == "external":
            execution = create_external_orchestrator(forum_settings, handoff.exchange)
        else:
            raise ValueError("Unknown Forum mode.")
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
        registry_error = f"Cannot configure Forum: {exc}"
        logging.getLogger(__name__).error(registry_error)
        forum_settings = {**settings, "aletheons": []}
        execution = create_external_orchestrator({**forum_settings, "forum": {"bindings": {}}})
    forum = ForumController(
        execution,
        forum_settings["aletheons"],
        log_path,
        registry_error,
        local_trial,
        handoff,
        cycle_settings=forum_settings,
    )
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("hermes", controller)
    engine.rootContext().setContextProperty("forum", forum)
    engine.load(QUrl.fromLocalFile(str(Path(__file__).resolve().with_name("Main.qml"))))
    if not engine.rootObjects():
        return 1
    exit_code = app.exec()
    del engine  # Destroy QML while the controller is still alive.
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
