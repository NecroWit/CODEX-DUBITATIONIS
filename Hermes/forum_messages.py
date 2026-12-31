"""An independent, in-memory AKF presentation model for each tab."""

from PySide6.QtCore import QObject, Property, Signal

from message_graph import Message, MessageGraph


class ForumMessages(QObject):
    changed = Signal()

    def __init__(self, participants, parent):
        super().__init__(parent)
        self._graph = MessageGraph({p["aid"]: p["modus"] for p in participants})
        self._version = 0

    @Property("QVariantList", notify=changed)
    def rows(self):
        return self._graph.rows()

    @Property(int, notify=changed)
    def version(self):
        return self._version

    def replace(self, messages):
        self._version += 1
        self._graph.messages = messages
        self.changed.emit()

    def reset(self, task=None):
        self.replace([Message.read(task)] if task else [])

    def append(self, raw, unit=None):
        self._graph.append(raw, unit)
        self.changed.emit()
