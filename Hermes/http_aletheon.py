"""On-demand activation of an external Aletheon implementing the HTTP contract."""

from http.client import HTTPConnection, HTTPSConnection, HTTPException
import ipaddress
import logging
from os import environ
from time import monotonic
from urllib.parse import urlsplit

logger = logging.getLogger(__name__)


class HttpAletheon:
    def __init__(self, aid: str, endpoint: str, timeout: float,
                 token_env: str | None = None):
        self._aid = aid
        self._url = urlsplit(endpoint)
        self._timeout = timeout
        self._token_env = token_env
        if (self._url.scheme not in ("http", "https") or not self._url.hostname
                or self._url.username or self._url.password
                or self._url.query or self._url.fragment):
            raise ValueError("Expected an HTTP(S) activation URL without credentials, query or fragment.")
        # Plain HTTP is only appropriate for the local development endpoint.
        if self._url.scheme == "http":
            host = self._url.hostname
            try:
                local = ipaddress.ip_address(host).is_loopback
            except ValueError:
                local = host == "localhost"
            if not local:
                raise ValueError("Remote activation endpoints require HTTPS.")
        if timeout <= 0:
            raise ValueError("Activation timeout must be positive.")

    def activate(self, akf: str | None = None) -> str:
        body = b"" if akf is None else akf.encode("utf-8")
        trigger = "KD" if akf is None else "AKF"
        headers = {
            "Accept": "application/yaml",
            "Content-Type": "application/yaml; charset=utf-8",
            "X-Aletheon-AID": self._aid,
            "X-Aletheon-Trigger": trigger,
            "Connection": "close",
        }
        if self._token_env:
            token = environ.get(self._token_env)
            if not token:
                raise RuntimeError(f"Missing activation token environment variable: {self._token_env}")
            headers["Authorization"] = f"Bearer {token}"

        connection_type = HTTPSConnection if self._url.scheme == "https" else HTTPConnection
        connection = connection_type(self._url.hostname, self._url.port, timeout=self._timeout)
        started = monotonic()
        logger.info("External activation: AID=%s trigger=%s endpoint=%s",
                    self._aid, trigger, self._url.geturl())
        try:
            connection.request("POST", self._url.path or "/", body=body, headers=headers)
            response = connection.getresponse()
            if response.status != 200:
                raise RuntimeError(f"External activation failed: HTTP {response.status}")
            result = response.read().decode("utf-8")
            if not result:
                raise RuntimeError("External activation returned an empty response.")
            logger.info("External activation complete: AID=%s HTTP=%s elapsed=%.3fs",
                        self._aid, response.status, monotonic() - started)
            return result
        except (OSError, HTTPException, UnicodeError) as exc:
            raise RuntimeError(f"External activation failed for {self._aid}: {exc}") from exc
        finally:
            connection.close()
