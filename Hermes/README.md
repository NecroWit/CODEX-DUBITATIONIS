# Hermes

Specification: [Hermes technical specification](../specifications/contracts/HERMES.md).

## Run on Windows

Use Python 3.12 as the project interpreter, install the dependencies from `requirements.txt`, and ensure Ollama is running locally with the model configured in `settings.yaml` installed (default: `qwen3:4b-instruct-2507-q4_K_M`).

In PyCharm, run `main.py` with the `Hermes` directory as the working directory. The desktop supports the existing single-model chat and a separate manual Forum exchange window.

## Manual Forum exchange by AID

Forum defaults to external, on-demand activation. The registry supplies AIDs
and modus labels, not execution addresses. Configure only already existing
external endpoints in `settings.yaml`, then restart Hermes:

```yaml
forum:
  mode: external
  timeout_seconds: 180
  bindings:
    "01a1e5e5-ac92-7920-8f17-0058fd4648d6":
      url: http://127.0.0.1:8765/activate
      # token_env: ALETHEON_ACTIVATION_TOKEN
  kd_prompt: Reflect on intellectual cooperation.
```

The example address is illustrative, not a deployed endpoint. Keep credentials
in environment variables, not Git. The registry remains unchanged. Unbound
AIDs are visible but cannot be activated; Hermes neither creates nor restores
their instances. It never falls back to a local model in external mode.

### Existing web chats in Chrome

Configure the actual conversation links under their registered AIDs. Do not
commit private conversation URLs to a public repository. Example:

```yaml
forum:
  mode: external
  timeout_seconds: 180
  chrome_timeout_seconds: 600
  chrome_executable: ""  # Optional absolute Chrome executable path.
  bindings:
    "01a1e5e5-ac92-7920-8f17-0058fd4648d6":
      adapter: chrome
      url: https://chatgpt.com/c/<existing-conversation-id>
  kd_prompt: Reflect on intellectual cooperation.
```

Select the AID in Forum and send the task. The Chrome handoff dialog displays
the target AID, URL and outgoing AKF. Click **Copy request and open Chrome**,
verify the conversation, paste and send the request. Copy the chat's AKF
answer, return to Hermes, paste it and click **Return AKF**. Repeat for the
analysis AID. Cancel or timeout terminates the pending operation without a
retry.

Chrome opens the supplied URL through its normal profile; no debug port,
extension, automation of the site, access to cookies, extraction of chat
history or paid API is required. This is an explicitly operator-mediated
transport, not automated chat activation or proof that the selected AID owns
the browser session. The returned text is preserved as submitted by the
operator. Hermes cannot verify the actual web-chat contents or session
identity from the URL alone. HTTP bindings remain available separately.

### Chrome extension transport experiment

A separate, opt-in local delivery MVP lives in [Chrome/](Chrome/README.md).
It is not yet wired as a replacement for the Forum activation port.

### External activation transport

The external application, which owns its own Aletheon context, implements:

- HTTP `POST` to the configured URL, `Content-Type: application/yaml; charset=utf-8`.
- Headers `X-Aletheon-AID` (registered destination) and `X-Aletheon-Trigger`
  (`AKF` or `KD`). The endpoint is responsible for checking the AID and
  activating the correct instance.
- AKF activation: original UTF-8 YAML bytes as the request body. KD activation:
  empty body. Reply with HTTP 200 and the resulting UTF-8 AKF as the response
  body. This is a transport convention, not a modification of AKF.
- HTTPS is required for non-loopback URLs. Optional Bearer token comes from
  the specified environment variable. The connection is opened on activation
  and closed afterward; no polling, retries, redirects or keepalives.

Run `main.py` and open **Forum**, independently of Ollama. Select a configured
AID, enter a task and click **Send task**. Select another configured AID and
click **Send AKF for analysis**. The first response is forwarded unchanged,
even if basic AKF diagnostics detect a problem. The raw replies and technical
log remain visible; logs are saved under `Hermes/logs/` and excluded from Git.

The HTTP adapter requires a real externally operated activation endpoint. It does
not connect to a consumer web chat URL or create provider sessions. The prior
local experiment is still available by explicitly setting `mode: local_trial`
and running Ollama; its separate trial conversations do not restore or publish
personal memory.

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
