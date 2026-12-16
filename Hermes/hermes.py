"""Qt-independent orchestration for registered Aletheon sessions."""

from dataclasses import dataclass
from queue import Queue

from router import Router


@dataclass
class _Session:
    model: str
    inbox: Queue[str]
    messages: list[dict[str, str]]


class Hermes:
    def __init__(self, client):
        self._client = client
        self._router = Router()
        self._sessions: dict[str, _Session] = {}

    def register(self, aid: str, modus: str, model: str, system: str = "") -> None:
        messages = [{"role": "system", "content": system}] if system else []
        inbox = self._router.register(aid, modus)
        self._sessions[aid] = _Session(model, inbox, messages)

    def set_modus(self, aid: str, modus: str) -> None:
        self._router.set_modus(aid, modus)

    def ask(self, aid: str, message: str) -> str:
        session = self._sessions[aid]
        messages = session.messages + [{"role": "user", "content": message}]
        answer = self._client.chat(session.model, messages)
        session.messages = messages + [{"role": "assistant", "content": answer}]
        return answer

    def send_to_aid(self, aid: str, payload: str) -> tuple[str, ...]:
        return self._router.send_to_aid(aid, payload)

    def send_to_modus(self, modus: str, payload: str) -> tuple[str, ...]:
        return self._router.send_to_modus(modus, payload)

    def receive(self, aid: str) -> str:
        return self._sessions[aid].inbox.get_nowait()
