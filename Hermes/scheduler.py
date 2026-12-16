"""Track when registered AIDs become eligible for activation."""

from time import monotonic


class Scheduler:
    def __init__(self, clock=monotonic):
        self._clock = clock
        self._deadlines: dict[str, float] = {}

    def schedule(self, aid: str, kd_seconds: float) -> None:
        if kd_seconds < 0:
            raise ValueError("KD must be non-negative")
        self._deadlines[aid] = self._clock() + kd_seconds

    def due(self) -> tuple[str, ...]:
        now = self._clock()
        ready = tuple(aid for aid, deadline in self._deadlines.items()
                      if deadline <= now)
        for aid in ready:
            del self._deadlines[aid]
        return ready
