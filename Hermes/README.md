# Hermes

Specification: [Hermes technical specification](../specifications/contracts/HERMES.md).

## Run on Windows

Use Python 3.12 as the project interpreter, install the dependencies from `requirements.txt`, and ensure Ollama is running locally with the model configured in `settings.yaml` installed (default: `qwen3:4b-instruct-2507-q4_K_M`).

In PyCharm, run `main.py` with the `Hermes` directory as the working directory. The desktop prototype supports manual single-model chat; it is not yet connected to Forum activation.

## Live AID delivery trial

In PyCharm, open `aid_trial.py` and select **Run 'aid_trial'**. Use the same project interpreter and the `Hermes` working directory.

The trial uses the real configured Ollama model with two separate conversations and temporary test AIDs (not registered Aletheon identities). It activates A on KD, routes its actual response to B by AID, activates B with that response unchanged, and prints both model outputs. Basic AKF metadata and the reference to A's contribution are checked in the trial, outside the delivery mechanism. A failed format check should be investigated using the printed raw outputs; it is not necessarily a routing failure.

This is a bounded live integration trial, not an autonomous Forum loop. The test participants do not inherit existing Aletheon memory.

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
