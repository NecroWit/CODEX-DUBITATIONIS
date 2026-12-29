"""Serial KD scheduling for explicitly selected Forum participants."""

import logging
import time

from scheduler import Scheduler

logger = logging.getLogger(__name__)


def run_cycle(thread, deliver, aids, topic, rounds, kd, stop, report):
    if not aids or len(set(aids)) != len(aids) or rounds < 1 or kd < 0:
        raise ValueError("Check participants, rounds and KD")
    if stop.is_set():
        return
    report("Publishing task to Forum/main…", "")
    task = thread.open(topic)
    logger.info("Forum task published\n%s", task)
    report("Published " + thread.task["id"], task)
    scheduler = Scheduler()
    ready = list(aids)
    for number in range(1, rounds + 1):
        if number > 1:
            report(f"Waiting for KD · round {number}/{rounds}", "")
            for aid in aids:
                scheduler.schedule(aid, kd)
        for _ in aids:
            while not ready and not stop.is_set():
                ready.extend(scheduler.due())
                if not ready:
                    stop.wait(0.2)
            if stop.is_set():
                return
            recipient = ready.pop(0)
            report(f"Round {number}/{rounds} · preparing {recipient}", "")
            response = deliver(recipient)
            report(f"Published · {recipient}", response)


class ForumExchange:
    """Use the existing one-shot delivery and correlate through the Forum."""

    def __init__(self, thread, send, timeout, stop, report):
        self.thread = thread
        self.send = send
        self.timeout = timeout
        self.stop = stop
        self.report = report

    def __call__(self, aid, url, payload):
        if self.stop.is_set():
            raise InterruptedError("Forum stopped")
        deadline = time.monotonic() + self.timeout
        self.report(f"Waiting for Chrome · {aid}", "")
        claimed = self.send(aid, url, payload, self.stop)
        if self.stop.is_set():
            raise InterruptedError("Forum stopped")
        if not claimed:
            raise TimeoutError(f"Chrome did not claim the task for {aid}")
        self.report(f"Chrome claimed payload · waiting for Forum publication · {aid}", "")
        return self.thread.wait_for_answer(aid, deadline, self.stop)
