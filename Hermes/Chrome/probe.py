"""Run a single Chrome delivery from PyCharm (module Chrome.probe)."""

import argparse
import os
from pathlib import Path
import secrets

from akf import create_task
from settings import load_settings

from .transport import DEFAULT_PORT, serve_request


DEFAULT_TASK = (
    "HERMES-AKF-MVP: transport test.\n"
    "Проверь получение многострочного AKF.\n"
    "Ответь только: AKF ПОЛУЧЕН. РЕПОЗИТОРИЙ НЕ ИЗМЕНЯТЬ."
)


def choose_binding(settings: dict, aid: str | None = None) -> tuple[str, str]:
    bindings = settings["forum"]["bindings"]
    choices = [(key, binding["url"]) for key, binding in bindings.items()
               if binding.get("adapter") == "chrome"]
    if not choices:
        raise ValueError("No Chrome bindings in forum.bindings in settings.yaml.")
    if aid is not None:
        for key, url in choices:
            if key == aid:
                return key, url
        raise ValueError("The specified AID has no Chrome binding.")
    if len(choices) == 1:
        return choices[0]
    print("Choose target AID:")
    for index, (key, _) in enumerate(choices, 1):
        print(f" {index}. {key}")
    index = int(input("Number: "))
    if not 1 <= index <= len(choices):
        raise ValueError("Invalid choice.")
    return choices[index - 1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aid", help="A configured Chrome AID; otherwise choose interactively.")
    parser.add_argument("--file", type=Path, help="An existing UTF-8 AKF; passed as opaque text.")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()
    settings = load_settings()
    aid, url = choose_binding(settings, args.aid)
    token = os.environ.get("HERMES_CHROME_TOKEN")
    if not token:
        token = secrets.token_hex(16)
        print(f"Pairing code: {token}", flush=True)
    akf = args.file.read_bytes().decode("utf-8") if args.file else create_task(DEFAULT_TASK).removesuffix("\n")
    timeout = float(settings["forum"].get("chrome_timeout_seconds", 600))
    return 0 if serve_request(aid, url, akf, token, timeout, args.port) else 1


if __name__ == "__main__":
    raise SystemExit(main())
