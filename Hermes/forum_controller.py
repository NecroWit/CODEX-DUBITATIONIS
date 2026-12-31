"""Qt presentation controller for explicit task submission and analysis by AID."""

import logging
from pathlib import Path
from threading import Event

from PySide6.QtCore import QObject, Property, QTimer, Signal, Slot
import yaml

from akf import create_task, inspect_relation, inspect_result
from background_operation import BackgroundOperation
from forum_archive import ForumArchive
from forum_messages import ForumMessages
from forum_run import forum_branch, run_forum
from orchestrator import Orchestrator

logger = logging.getLogger(__name__)


class ForumController(QObject):
    stateChanged = Signal()
    logChanged = Signal()
    _progress = Signal(str, str)

    def __init__(self, execution: Orchestrator, participants: list[dict], log_path: Path, registry_error: str = "", local_trial: bool = True, chrome_handoff: QObject | None = None, cycle_settings=None):
        super().__init__()
        self._execution = execution
        self._local_trial = local_trial
        self._chrome_handoff = chrome_handoff
        self._participants = [
            {"aid": p["aid"], "label": f'{p["modus"]} · {p["aid"]}'
             + ("" if execution.has_port(p["aid"]) else " · no endpoint")}
            for p in participants
        ]
        self._aids = {p["aid"] for p in participants if execution.has_port(p["aid"])}
        self._log_path = log_path
        self._log = ""
        self._status = registry_error or (
            "Select a registered address." if self._aids
            else "No activation endpoints configured. See settings.yaml."
        )
        self._cycle_settings = cycle_settings
        if not registry_error and self.cycleParticipants:
            self._status = "Choose participants and enter a topic."
        self._messages = ForumMessages(participants, self)
        self._archive = ForumArchive(participants, cycle_settings, self)
        self._stop = None
        self._progress.connect(self._show_progress)
        self._busy = False
        self._first = ""
        self._first_aid = ""
        self._second = ""
        self._second_aid = ""
        self._worker = BackgroundOperation(self)
        self._worker.completed.connect(self._receive_result)
        self._log_timer = QTimer(self)
        self._log_timer.setInterval(500)
        self._log_timer.timeout.connect(self._refresh_log)
        self._log_timer.start()
        self._refresh_log()

    @Property(QObject, constant=True)
    def messages(self):
        return self._messages

    @Property(QObject, constant=True)
    def archive(self):
        return self._archive

    @Property(QObject, constant=True)
    def chromeHandoff(self):
        return self._chrome_handoff

    @Property(bool, constant=True)
    def localTrial(self):
        return self._local_trial

    @Slot(str, result=bool)
    def canActivate(self, aid):
        return aid in self._aids

    @Property("QVariantList", constant=True)
    def participants(self):
        return self._participants

    @Property(str, constant=True)
    def logPath(self):
        return str(self._log_path)

    @Property(str, notify=logChanged)
    def logText(self):
        return self._log

    @Property(bool, notify=stateChanged)
    def busy(self):
        return self._busy

    @Property(str, notify=stateChanged)
    def status(self):
        return self._status

    @Property(str, notify=stateChanged)
    def firstAkf(self):
        return self._first

    @Property(str, notify=stateChanged)
    def firstAid(self):
        return self._first_aid

    @Property(str, notify=stateChanged)
    def secondAkf(self):
        return self._second

    @Property(str, notify=stateChanged)
    def secondAid(self):
        return self._second_aid

    @Property(str, constant=True)
    def forumBranch(self):
        return forum_branch(self._cycle_settings or {"forum": {}})

    @Property("QVariantList", constant=True)
    def cycleParticipants(self):
        if self._local_trial or not self._cycle_settings or not self._chrome_handoff:
            return []
        labels = {item["aid"]: item["label"] for item in self._participants}
        return [{"aid": aid, "label": labels[aid]}
                for aid, binding in self._cycle_settings["forum"]["bindings"].items()
                if binding.get("adapter") == "chrome" and aid in self._aids]

    @Property(bool, notify=stateChanged)
    def cycleOutput(self):
        return self.cycling or bool(self._second and not self._second_aid)

    @Property(bool, notify=stateChanged)
    def cycling(self):
        return self._stop is not None

    @Slot("QVariantList", str, int, int)
    def startCycle(self, aids, topic, rounds, kd):
        registered = {p["aid"] for p in self.cycleParticipants}
        if self._busy or not topic.strip() or not aids or not set(aids) <= registered:
            return
        self._messages.reset()
        self._stop = Event()
        self._busy = True
        self._first = self._second = self._first_aid = self._second_aid = ""
        self._status = "Starting Forum…"
        self.stateChanged.emit()
        self._worker.start("cycle", lambda: run_forum(
            self._cycle_settings, self._chrome_handoff.send, aids, topic, rounds, kd,
            self._stop, self._progress.emit))

    @Slot()
    def stopCycle(self):
        if self._stop:
            self._stop.set()
            self._status = "Stopping after current I/O…"
            self.stateChanged.emit()

    @Slot(str, str)
    def _show_progress(self, status, payload):
        if not self._stop or self._stop.is_set():
            return
        self._status = status
        logger.info("Forum: %s", status)
        if payload:
            self._messages.append(payload)
            self._first, self._second = self._second, payload
        self.stateChanged.emit()

    @Slot(str, str, result=bool)
    def submitTask(self, aid, content):
        if self._busy or aid not in self._aids or not content.strip():
            return False
        self._first = self._second = ""
        self._first_aid = self._second_aid = ""
        task = create_task(content)
        self._messages.reset(task)
        self._start("task", aid, task)
        return True

    @Slot(str, result=bool)
    def sendForAnalysis(self, aid):
        if self._busy or self.cycleOutput or aid not in self._aids or aid == self._first_aid or not self._first:
            return False
        self._second = self._second_aid = ""
        self._start("analysis", aid, self._first)
        return True

    def _start(self, operation, aid, payload):
        self._busy = True
        self._status = f"Waiting for {aid}..."
        self.stateChanged.emit()
        logger.info("Manual Forum operation: %s target=%s source=%s",
                    operation, aid, self._first_aid if operation == "analysis" else "human")
        self._worker.start(operation, lambda: (aid, self._execution.deliver_to_aid(aid, payload)))

    def _receive_result(self, operation, result, error):
        self._busy = False
        if operation == "cycle":
            stopped = self._stop.is_set()
            self._stop = None
            self._status = ("Forum stopped" if stopped else error or "Forum rounds completed")
            logger.info("Forum: %s", self._status)
        elif error is not None:
            self._status = error
            logger.error("Forum operation failed: %s: %s", operation, error)
        else:
            aid, payload = result
            if operation == "task":
                self._first_aid, self._first = aid, payload
            else:
                self._second_aid, self._second = aid, payload
            unit = None
            try:
                unit = inspect_result(payload, aid)
                if operation == "analysis":
                    inspect_relation(inspect_result(self._first, self._first_aid), unit)
                self._status = "Response received. Basic AKF checks passed."
                logger.info("Basic AKF checks passed: AID=%s record=%s", aid, unit["id"])
            except (ValueError, TypeError, yaml.YAMLError) as exc:
                self._status = f"Response received. AKF warning: {exc}"
                logger.warning("Raw response retained: AID=%s AKF warning=%s", aid, exc)
            self._messages.append(payload, unit)
        self.stateChanged.emit()
        self._refresh_log()

    @Slot()
    def _refresh_log(self):
        try:
            content = self._log_path.read_text(encoding="utf-8")
        except OSError as exc:
            content = f"Cannot read log: {exc}"
        if content != self._log:
            self._log = content
            self.logChanged.emit()
