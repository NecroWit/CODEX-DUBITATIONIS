"""HTTP transport for the local Ollama runtime."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

DEFAULT_URL = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen3:4b-instruct-2507-q4_K_M"


class OllamaError(RuntimeError):
    """An unsuccessful Ollama request."""


class OllamaClient:
    def __init__(self, base_url: str = DEFAULT_URL):
        self.base_url = base_url.rstrip("/")
        self._opener = build_opener(ProxyHandler({}))

    def _request(self, path: str, payload: dict | None = None, timeout: int = 5) -> dict:
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        request = Request(
            self.base_url + path,
            data=body,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        try:
            with self._opener.open(request, timeout=timeout) as response:
                data = json.load(response)
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise OllamaError(f"Ollama HTTP {exc.code}: {detail}") from exc
        except (URLError, OSError) as exc:
            raise OllamaError(f"Cannot reach Ollama at {self.base_url}: {exc}") from exc
        except (ValueError, UnicodeError) as exc:
            raise OllamaError("Invalid JSON response from Ollama.") from exc

        if not isinstance(data, dict):
            raise OllamaError("Unexpected response from Ollama.")
        if data.get("error"):
            raise OllamaError(str(data["error"]))
        return data

    def list_models(self) -> list[str]:
        data = self._request("/api/tags")
        try:
            models = [entry["name"] for entry in data["models"]]
            if any(not isinstance(name, str) for name in models):
                raise TypeError("Invalid model name")
            return models
        except (KeyError, TypeError) as exc:
            raise OllamaError("Invalid model list from Ollama.") from exc

    def chat(self, model: str, messages: list[dict[str, str]]) -> str:
        data = self._request(
            "/api/chat",
            {"model": model, "messages": messages, "stream": False},
            timeout=180,
        )
        try:
            content = data["message"]["content"]
            if data.get("done") is not True or not isinstance(content, str):
                raise ValueError("Incomplete chat response")
            return content
        except (KeyError, TypeError, ValueError) as exc:
            raise OllamaError("Invalid or incomplete chat response from Ollama.") from exc
