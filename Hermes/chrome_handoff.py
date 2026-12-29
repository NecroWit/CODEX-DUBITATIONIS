"""Qt bridge between the existing activation worker and the Chrome transport."""

from dataclasses import dataclass, field
from hashlib import sha256
import logging
import os
from queue import Empty, Queue
import secrets
from threading import Event
import time

from PySide6.QtCore import QObject, Property, Signal, Slot
from PySide6.QtGui import QGuiApplication

from Chrome.transport import DEFAULT_PORT, serve_request

logger = logging.getLogger(__name__)


@dataclass
class _Request:
    aid: str
    url: str
    payload: str
    answer: Queue = field(default_factory=lambda: Queue(maxsize=1))
    cancelled: Event = field(default_factory=Event)


class ChromeHandoff(QObject):
    changed = Signal()
    _requested = Signal(object)
    _claimed = Signal(object)
    _finished = Signal(object)

    def __init__(self, timeout: float, kd_prompt: str = "", port: int = DEFAULT_PORT):
        super().__init__()
        self._timeout = timeout
        self._kd_prompt = kd_prompt
        self._port = port
        self._token = os.environ.get("HERMES_CHROME_TOKEN") or secrets.token_hex(16)
        self._request: _Request | None = None
        self._payload_claimed = False
        self._requested.connect(self._present)
        self._claimed.connect(self._mark_claimed)
        self._finished.connect(self._dismiss)

    def send(self, aid: str, url: str, payload: str, stop: Event) -> bool:
        return serve_request(aid, url, payload, self._token, self._timeout, self._port, stop=stop)

    def exchange(self, aid: str, url: str, akf: str | None) -> str:
        """Called on the existing activation worker; no permanent server."""
        payload = self._kd_prompt if akf is None else akf
        request = _Request(aid, url, payload)
        deadline = time.monotonic() + self._timeout
        self._requested.emit(request)
        logger.info("Chrome activation: AID=%s port=%s bytes=%s sha256=%s", aid,
                    self._port, len(payload.encode("utf-8")),
                    sha256(payload.encode("utf-8")).hexdigest())
        try:
            claimed = self.send(aid, url, payload, request.cancelled)
            if request.cancelled.is_set():
                raise RuntimeError("Chrome activation cancelled by operator.")
            if not claimed:
                raise RuntimeError("Chrome transport timed out; no automatic retry.")
            logger.info("Chrome payload claimed: AID=%s; chat submission unconfirmed", aid)
            self._claimed.emit(request)
            try:
                result = request.answer.get(timeout=max(0, deadline - time.monotonic()))
            except Empty as exc:
                raise RuntimeError("Chrome response timed out; verify the chat before retrying.") from exc
            if result is None or request.cancelled.is_set():
                raise RuntimeError("Chrome activation cancelled by operator.")
            logger.info("Chrome response supplied by operator: AID=%s", aid)
            return result
        finally:
            self._finished.emit(request)

    @Slot(object)
    def _present(self, request):
        self._request = request
        self._payload_claimed = False
        self.changed.emit()

    @Slot(object)
    def _mark_claimed(self, request):
        if self._request is request:
            self._payload_claimed = True
            self.changed.emit()

    @Slot(object)
    def _dismiss(self, request):
        if self._request is request:
            self._request = None
            self._payload_claimed = False
            self.changed.emit()

    @Property(bool, notify=changed)
    def pending(self):
        return self._request is not None

    @Property(bool, notify=changed)
    def payloadClaimed(self):
        return self._payload_claimed

    @Property(str, notify=changed)
    def aid(self):
        return self._request.aid if self._request else ""

    @Property(str, notify=changed)
    def url(self):
        return self._request.url if self._request else ""

    @Property(str, notify=changed)
    def outgoing(self):
        return self._request.payload if self._request else ""

    @Property(int, constant=True)
    def port(self):
        return self._port

    @Slot()
    def copyPairingCode(self):
        QGuiApplication.clipboard().setText(self._token)

    @Slot(str)
    def submit(self, response):
        if self._request is not None and self._payload_claimed and response.strip():
            self._complete(response)

    @Slot()
    def cancel(self):
        if self._request is not None:
            self._request.cancelled.set()
            self._complete(None)

    def _complete(self, response):
        request = self._request
        self._request = None
        self._payload_claimed = False
        self.changed.emit()
        request.answer.put_nowait(response)
