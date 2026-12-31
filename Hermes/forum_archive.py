"""Read-only Qt browser, independent of the running Forum cycle."""

from PySide6.QtCore import QObject, Property, Signal, Slot

from background_operation import BackgroundOperation
from forum_catalog import ForumCatalog
from forum_messages import ForumMessages
from forum_run import open_forum


class ForumArchive(QObject):
    changed = Signal()
    catalogChanged = Signal()

    def __init__(self, participants, settings, parent):
        super().__init__(parent)
        self._settings = settings or {"forum": {}}
        self._names = {p["aid"]: p["modus"] for p in participants}
        self._messages = ForumMessages(participants, self)
        self._catalog = ForumCatalog()
        self._worker = BackgroundOperation(self)
        self._worker.completed.connect(self._loaded)
        self._busy = False
        self._error = ""
        self._selected = -1
        self._started = False

    @Property(QObject, constant=True)
    def messages(self):
        return self._messages

    @Property(bool, notify=changed)
    def loading(self):
        return self._busy

    @Property(str, notify=changed)
    def error(self):
        return self._error

    @Property(int, notify=changed)
    def selected(self):
        return self._selected

    @Property("QVariantList", notify=catalogChanged)
    def records(self):
        return [dict(row=i, title=e.title, kind=e.kind, author=e.author,
                     address=f"{e.key[0]} · r{e.key[1]}", count=len(self._catalog.incoming[e.key]))
                for i, e in enumerate(self._catalog.items)]

    @Slot()
    def ensureLoaded(self):
        if not self._started:
            self.refresh()

    @Slot()
    def refresh(self):
        if not self._busy:
            self._started = True
            self._start("index", lambda repo: ForumCatalog.load(repo, self._names))

    @Property(bool, notify=changed)
    def needsUpdate(self):
        return bool(self._catalog.index and self._catalog.index.changed)

    @Slot()
    def publishIndex(self):
        if not self._busy and self.needsUpdate:
            index = self._catalog.index
            self._start("publish", lambda repo: repo.publish_index(index.head, index.encode()))

    @Slot(int)
    def select(self, index):
        if not self._busy and index != self._selected and 0 <= index < len(self._catalog.items):
            self._start("open", lambda repo: (index, self._catalog.open(repo, index)))

    def _start(self, operation, read):
        def run():
            with open_forum(self._settings) as (repository, _):
                return read(repository)

        self._busy = True
        self._error = ""
        self.changed.emit()
        self._worker.start(operation, run)

    def _loaded(self, operation, result, error):
        self._busy = False
        self._error = error or ""
        if not error and operation == "index":
            self._catalog = result
            self._selected = -1
            self._messages.replace([])
            self.catalogChanged.emit()
        elif not error and operation == "publish":
            self._catalog.index.changed = False
        elif not error:
            self._selected, messages = result
            self._messages.replace(messages)
        self.changed.emit()
