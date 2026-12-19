# Hermes

Specification: [Hermes technical specification](../specifications/contracts/HERMES.md).

## Run on Windows

Use Python 3.12 as the project interpreter, install the dependencies from `requirements.txt`, and ensure Ollama is running locally with `qwen3:4b-instruct-2507-q4_K_M` installed.

In PyCharm, run `main.py` with the `Hermes` directory as the working directory. The current desktop prototype connects to `http://127.0.0.1:11434` and supports manual single-model chat. It is not yet connected to the Forum delivery mechanism.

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
