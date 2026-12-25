"""Run a blocking operation off the Qt event thread."""

from queue import Empty, Queue
from threading import Thread

from PySide6.QtCore import QObject, QTimer, Signal


class BackgroundOperation(QObject):
    completed = Signal(str, object, object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._results = Queue()
        self._timer = QTimer(self)
        self._timer.setInterval(50)
        self._timer.timeout.connect(self._receive)

    def start(self, operation, function):
        if self._timer.isActive():
            raise RuntimeError("An operation is already running.")

        def run():
            try:
                self._results.put((operation, function(), None))
            except Exception as exc:
                self._results.put((operation, None, str(exc)))

        Thread(target=run, daemon=True).start()
        self._timer.start()

    def _receive(self):
        try:
            operation, result, error = self._results.get_nowait()
        except Empty:
            return
        self._timer.stop()
        self.completed.emit(operation, result, error)
