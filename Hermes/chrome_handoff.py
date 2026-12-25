"""Qt handoff for an operator-mediated Chrome activation; no DOM access."""

from dataclasses import dataclass, field
import logging
from queue import Empty, Queue

from PySide6.QtCore import QObject, Property, Signal, Slot
from PySide6.QtGui import QGuiApplication

from chrome_aletheon import open_chrome

logger = logging.getLogger(__name__)


@dataclass
class _Request:
    aid: str
    url: str
    akf: str | None
    answer: Queue = field(default_factory=lambda: Queue(maxsize=1))


class ChromeHandoff(QObject):
    changed = Signal()
    _requested = Signal(object)
    _finished = Signal(object)

    def __init__(self, timeout: float, executable: str = "", kd_prompt: str = ""):
        super().__init__()
        self._timeout = timeout
        self._executable = executable
        self._kd_prompt = kd_prompt
        self._request: _Request | None = None
        self._error = ""
        self._requested.connect(self._present)
        self._finished.connect(self._dismiss)

    def exchange(self, aid: str, url: str, akf: str | None) -> str:
        """Called only on the existing background activation worker."""
        request = _Request(aid, url, akf)
        self._requested.emit(request)
        logger.info("Chrome handoff requested: AID=%s; operator-mediated", aid)
        try:
            try:
                result = request.answer.get(timeout=self._timeout)
            except Empty as exc:
                raise RuntimeError("Chrome handoff timed out; no automatic retry.") from exc
            if result is None:
                raise RuntimeError("Chrome handoff cancelled by operator.")
            logger.info("Chrome handoff response supplied by operator: AID=%s", aid)
            return result
        finally:
            self._finished.emit(request)

    @Slot(object)
    def _present(self, request):
        self._request = request
        self._error = ""
        self.changed.emit()

    @Slot(object)
    def _dismiss(self, request):
        if self._request is request:
            self._request = None
            self.changed.emit()

    @Property(bool, notify=changed)
    def pending(self):
        return self._request is not None

    @Property(str, notify=changed)
    def aid(self):
        return self._request.aid if self._request else ""

    @Property(str, notify=changed)
    def url(self):
        return self._request.url if self._request else ""

    @Property(str, notify=changed)
    def outgoing(self):
        if not self._request:
            return ""
        return self._kd_prompt if self._request.akf is None else self._request.akf

    @Property(str, notify=changed)
    def error(self):
        return self._error

    @Slot()
    def copyAndOpen(self):
        if self._request is None:
            return
        try:
            QGuiApplication.clipboard().setText(self.outgoing)
            open_chrome(self._request.url, self._executable)
            self._error = ""
        except (OSError, RuntimeError) as exc:
            self._error = str(exc)
        self.changed.emit()

    @Slot(str)
    def submit(self, response):
        if self._request is not None and response.strip():
            self._complete(response)

    @Slot()
    def cancel(self):
        if self._request is not None:
            self._complete(None)

    def _complete(self, response):
        request = self._request
        self._request = None
        self.changed.emit()
        request.answer.put_nowait(response)
