"""Hermes desktop entry point."""

import sys
from pathlib import Path
from queue import Empty, Queue
from threading import Thread

from PySide6.QtCore import QObject, Property, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from ollama_client import DEFAULT_MODEL, DEFAULT_URL, OllamaClient
from handoff import exchange


class HermesController(QObject):
    stateChanged = Signal()
    responseReceived = Signal()

    def __init__(self):
        super().__init__()
        self._client = OllamaClient()
        self._model = DEFAULT_MODEL
        self._connected = False
        self._busy = False
        self._status = "Not connected"
        self._messages = []
        self._handoff_messages = []
        self._results = Queue()
        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._receive_result)

    @Property(str, constant=True)
    def endpoint(self):
        return DEFAULT_URL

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
        chat = [f"{message['role'].capitalize()}:\n{message['content']}"
                for message in self._messages]
        return "\n\n".join(chat + self._handoff_messages)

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

    @Slot(str, result=bool)
    def startHandoff(self, task):
        if self._busy or not self._connected or not task.strip():
            return False
        self._handoff_messages = [f"Task:\n{task}"]
        self._status = "Author is working..."

        def report(route, payload):
            self._results.put(("handoff_progress", (route, payload), None))

        model = self._model
        self._start("handoff", lambda: exchange(self._client, model, task, report))
        return True

    @Slot()
    def clearChat(self):
        if not self._busy:
            self._messages.clear()
            self._handoff_messages.clear()
            self.stateChanged.emit()

    @Slot()
    def _receive_result(self):
        try:
            operation, result, error = self._results.get_nowait()
        except Empty:
            return

        if operation == "handoff_progress":
            route, payload = result
            self._handoff_messages.append(f"{route}:\n{payload}")
            self._status = "Reviewer is working..." if route.startswith("Author") else "Finishing handoff..."
            self.stateChanged.emit()
            return

        self._timer.stop()
        self._busy = False
        if error is not None:
            self._status = error
        elif operation == "connect":
            match = next(
                (name for name in result if name.lower() == DEFAULT_MODEL.lower()),
                None,
            )
            self._connected = match is not None
            if match:
                self._model = match
                self._status = "Connected. Model available."
            else:
                self._status = f"Ollama is running, but {DEFAULT_MODEL} is not installed."
        elif operation == "handoff":
            self._status = "Handoff completed."
        else:
            messages, answer = result
            self._messages = messages + [{"role": "assistant", "content": answer}]
            self._status = "Response received."
        self.stateChanged.emit()
        if operation in ("chat", "handoff") and error is None:
            self.responseReceived.emit()


def main():
    app = QGuiApplication(sys.argv)
    app.setApplicationName("Hermes")
    controller = HermesController()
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
