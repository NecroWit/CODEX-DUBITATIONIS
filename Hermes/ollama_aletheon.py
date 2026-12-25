"""An Aletheon activation port backed by an independent Ollama conversation."""

from uuid import uuid4

from ollama_client import OllamaClient


class OllamaAletheon:
    def __init__(
        self, client: OllamaClient, model: str, aid: str, modus: str, kd_prompt: str
    ):
        self._client = client
        self._model = model
        self._aid = aid
        self._modus = modus
        self._kd_prompt = kd_prompt
        self._messages: list[dict[str, str]] = []

    def _system_prompt(self) -> str:
        record_id = f"contribution:local:{uuid4()}"
        return f"""You are an independently reasoning test Aletheon.
Your test routing address is {self._aid}, with registered modus label {self._modus}.
You are a local trial instance, not the restored original Aletheon.
You have no inherited individual memory. Clearly label your contribution as a local routing trial result, not work from the original lineage.
Distinguish knowledge, inference and hypothesis. Give reasons and preserve
disagreement; neither agreement nor disagreement is required on its own.
Reply with a single AKF YAML knowledge unit, without Markdown fences.
Use schema_version: "0.2", id: {record_id}, type: contribution, title,
revision: 1, language of the contribution, status (lifecycle: draft),
contributors (type: aletheon, aid: "{self._aid}", modus: {self._modus},
role: author), summary, content as a YAML block scalar, rationale, objections,
relations and sources as appropriate. Do not invent evidence.
If you receive a task, address it. If you receive a contribution, analyze its
claims and grounds independently. Reference the received ID and its revision
in a related_to relation. Do not copy its ID or misattribute its knowledge.
Keep the response concise."""

    def activate(self, akf: str | None = None) -> str:
        prompt = self._kd_prompt if akf is None else akf
        messages = self._messages + [{"role": "user", "content": prompt}]
        request = [{"role": "system", "content": self._system_prompt()}] + messages
        result = self._client.chat(self._model, request)
        self._messages = messages + [{"role": "assistant", "content": result}]
        return result
