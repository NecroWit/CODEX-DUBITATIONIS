"""Hermes desktop entry point."""

import sys
from pathlib import Path
from queue import Empty, Queue
from threading import Thread

from PySide6.QtCore import QObject, Property, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from ollama_client import OllamaClient
from settings import load_settings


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
        self._results = Queue()
        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._receive_result)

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

        def run():
            try:
                self._results.put((operation, function(), None))
            except Exception as exc:
                self._results.put((operation, None, str(exc)))

        Thread(target=run, daemon=True).start()
        self._timer.start()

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

    @Slot()
    def _receive_result(self):
        try:
            operation, result, error = self._results.get_nowait()
        except Empty:
            return

        self._timer.stop()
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
    settings = load_settings()["ollama"]
    controller = HermesController(OllamaClient(settings["url"]), settings["model"])
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("hermes", controller)
    engine.load(QUrl.fromLocalFile(str(Path(__file__).resolve().with_name("Main.qml"))))
    if not engine.rootObjects():
        return 1
    exit_code = app.exec()
    del engine  # Destroy QML while the controller is still alive.
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
