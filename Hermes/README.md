# Hermes

Initial desktop application for the Aletheon Forum engineering direction described in [the Forum specification](../specifications/FORUM.md).

## Run on Windows

Prerequisites: Python 3.10 or newer, Ollama running locally, and the model `qwen3:4b-instruct-2507-q4_K_M` already installed.

From the repository root in PowerShell:

```powershell
cd Hermes
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

The application checks for the installed model via `GET /api/tags`, then sends chat requests to `POST /api/chat` at `http://127.0.0.1:11434`. It does not start Ollama or download a model. Requests run off the UI thread. The model's full response is displayed after generation (streaming is not implemented yet). The current conversation is held in memory until cleared or the application exits.

- `ollama_client.py`: local HTTP transport, independent of Qt.
- `main.py`: desktop controller and application entry point.
- `Main.qml`: user interface.

The desktop supports the single-model chat and a bounded two-participant handoff of a user-entered task. No persistence, AKF loading or model tool execution is implemented.

## Routing experiment

`router.py` implements local delivery to a registered AID or to every registered Aletheon in the selected current modus. Registration creates an in-memory inbox for an existing AID; it does not issue AIDs. Optional YAML registration reads explicit aid and modus fields using PyYAML; it never infers current modus from modus_id. Changing the modus affects subsequent delivery only. The payload is passed unchanged, including AKF text; there is no AKF parser or LLM call in the router.

`tests/test_router.py` exercises three test identities and the existing AKF stage-two fixture. Run the test module in PyCharm (with the `Hermes` directory on the Python path). The Qt-independent `hermes.py` class manages registered sessions, their separate model contexts, and delivery through the router. `handoff.py` is a bounded workflow using this common class. The Handoff button runs a user-entered task through two independent local model contexts (test identities). The app displays the two raw messages in delivery order. Both contexts currently use the same installed model. The scenario explicitly selects the recipient of each response; Hermes does not infer addresses or evaluate knowledge. The reply is delivered to the author’s local inbox, not automatically sent for another inference. The command-line handoff trial exercises the same code and separately checks YAML and reference fields. No external-agent connections are implemented.

## Automated tests

From `Hermes/`:

```powershell
python -m unittest discover -s tests -v
```

Tests use a local mock HTTP server, not a running Ollama instance or downloaded model. The headless desktop integration test is skipped if PySide6 is not installed.

## API references

- [Ollama model list](https://docs.ollama.com/api/tags)
- [Ollama chat](https://docs.ollama.com/api/chat)
