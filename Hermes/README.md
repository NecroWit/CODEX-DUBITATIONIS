# Hermes

Specification: [Hermes technical specification](../specifications/contracts/HERMES.md).

## Run on Windows

Use Python 3.12 as the project interpreter, install the dependencies from `requirements.txt`, and ensure Ollama is running locally with the model configured in `settings.yaml` installed (default: `qwen3:4b-instruct-2507-q4_K_M`).

In PyCharm, run `main.py` with the `Hermes` directory as the working directory. The desktop supports the existing single-model chat and a separate manual Forum exchange window.

## Manual Forum exchange by AID

1. Run `main.py`, wait for Ollama to connect, and click **Forum**.
2. Select the first AID, enter a task, and click **Send task**.
3. Select a different AID and click **Send AKF for analysis**.
4. Inspect the two raw model responses side by side and the session log below.

Both steps use the same configured Ollama model through separate conversation histories. Participants are read from the local checkout of `context/v0.3/shared.yaml` and their matching individual identity metadata. The selectors display the current modus and AID. Addresses are registered, but the model instances are local trial stand-ins: they do not restore or publish personal memory and are not the original participants. Update the checkout and restart Hermes to refresh the list. The task is encoded as AKF YAML using the existing format. The first response is forwarded unchanged, even if the basic AKF diagnostics find a problem.

The session log includes raw AKF, AIDs, delivery and activation events, timings, payload sizes and SHA-256 hashes, model and provider token counts when available, and errors. It is also saved locally under `Hermes/logs/`, which is excluded from Git. AKF diagnostics are not full schema validation and do not control delivery.

## Command-line AID delivery trial

In PyCharm, open `aid_trial.py` and select **Run 'aid_trial'** with the same interpreter and working directory. It uses the same runtime and task-to-AID / response-to-AID operations as the desktop exchange and prints both responses. This is a bounded manual trial, not an autonomous Forum loop.

## Automated tests

In PyCharm, run unittest discovery in the `tests` directory with `Hermes` on the Python path.

Equivalent command from `Hermes/`:

```text
python -m unittest discover -s tests -v
```

The tests use a local mock HTTP server rather than a running Ollama instance or downloaded model. The headless desktop integration test is skipped if PySide6 is not installed.

## API references

- [Ollama model list](https://docs.ollama.com/api/tags)
- [Ollama chat](https://docs.ollama.com/api/chat)
