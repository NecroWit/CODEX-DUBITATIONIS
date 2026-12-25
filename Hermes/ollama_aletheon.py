"""An Aletheon activation port backed by an independent Ollama conversation."""

from ollama_client import OllamaClient


class OllamaAletheon:
    def __init__(
        self, client: OllamaClient, model: str, system_prompt: str, kd_prompt: str
    ):
        self._client = client
        self._model = model
        self._kd_prompt = kd_prompt
        self._messages = [{"role": "system", "content": system_prompt}]

    def activate(self, akf: str | None = None) -> str:
        prompt = self._kd_prompt if akf is None else akf
        messages = self._messages + [{"role": "user", "content": prompt}]
        result = self._client.chat(self._model, messages)
        self._messages = messages + [{"role": "assistant", "content": result}]
        return result
