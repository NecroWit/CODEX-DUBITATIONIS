"""On-demand activation handoff to an existing Chrome conversation."""

from collections.abc import Callable
from pathlib import Path
import os
import shutil
import subprocess
from urllib.parse import urlsplit


def open_chrome(url: str, executable: str = "") -> None:
    """Open the supplied conversation in the user's ordinary Chrome profile."""
    if not executable:
        executable = shutil.which("chrome") or shutil.which("google-chrome") or ""
        if not executable and os.name == "nt":
            for variable in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
                root = os.environ.get(variable)
                if root:
                    candidate = Path(root) / "Google/Chrome/Application/chrome.exe"
                    if candidate.is_file():
                        executable = str(candidate)
                        break
    if not executable:
        raise RuntimeError("Chrome executable not found. Configure forum.chrome_executable.")
    subprocess.Popen([executable, url])


class ChromeAletheon:
    def __init__(self, aid: str, url: str,
                 exchange: Callable[[str, str, str | None], str]):
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("Expected an HTTPS conversation URL without credentials.")
        if parsed.hostname == "chatgpt.com" and "/c/" not in parsed.path:
            raise ValueError("Use the URL of an existing ChatGPT conversation, not the home page.")
        self._aid = aid
        self._url = url
        self._exchange = exchange

    def activate(self, akf: str | None = None) -> str:
        return self._exchange(self._aid, self._url, akf)
