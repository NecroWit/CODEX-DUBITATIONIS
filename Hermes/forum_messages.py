"""Desktop session graph and on-demand, read-only discussion history."""

from PySide6.QtCore import QObject, Property, Signal, Slot

from background_operation import BackgroundOperation
from forum_run import read_discussions
from message_graph import MessageGraph


class ForumMessages(QObject):
    changed = Signal()
    historyChanged = Signal()
    historyReady = Signal()

    def __init__(self, participants, settings, parent):
        super().__init__(parent)
        self._graph = MessageGraph({p["aid"]: p["modus"] for p in participants})
        self._history = []
        self._settings = settings
        self._worker = BackgroundOperation(self)
        self._worker.completed.connect(self._loaded)
        self._loading = False
        self._error = ""
        self._version = 0

    @Property("QVariantList", notify=changed)
    def rows(self):
        return self._graph.rows()

    @Property(int, notify=changed)
    def version(self):
        return self._version

    def reset(self, task=None):
        self._version += 1
        self._graph.messages.clear()
        if task:
            self._graph.append(task)
        self.changed.emit()

    def append(self, raw, unit=None):
        self._graph.append(raw, unit)
        self.changed.emit()

    @Property(bool, constant=True)
    def canLoad(self):
        return bool(self._settings and self._settings["forum"]["mode"] == "external")

    @Property(bool, notify=historyChanged)
    def loading(self):
        return self._loading

    @Property(str, notify=historyChanged)
    def error(self):
        return self._error

    @Property("QVariantList", notify=historyChanged)
    def topics(self):
        return [dict(title=str(t[0].unit.get("content") or t[0].key[0]),
                     address=t[0].key[0], count=len(t)-1) for t in self._history]

    @Slot()
    def load(self):
        if not self.canLoad or self._loading or self.parent().busy:
            return
        self._loading = True
        self._error = ""
        self.historyChanged.emit()
        self._worker.start("history", lambda: read_discussions(self._settings))

    def _loaded(self, operation, result, error):
        self._loading = False
        self._history = result or []
        self._error = error or ""
        self.historyChanged.emit()

    @Slot(int)
    def select(self, index):
        if self.parent().busy or self._loading or not 0 <= index < len(self._history):
            return
        self._version += 1
        self._graph.messages = list(self._history[index])
        self.historyReady.emit()
        self.changed.emit()
