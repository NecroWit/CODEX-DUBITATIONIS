# Hermes Chrome transport MVP

Isolated transport experiment. The existing Hermes runtime, registry, scheduler,
AKF format and operator-mediated Chrome port remain unchanged.

## Test in PyCharm

1. Open `chrome://extensions`, enable Developer mode and load the unpacked
   `Hermes/Chrome/extension` directory (version 0.3.0). Reload if installed.
2. In your local `Hermes/settings.yaml`, retain the existing Chrome AID bindings.
   Open their exact chat URLs in any tabs of the same Chrome profile. Keep each
   target open only once, with an empty composer. Do not commit private URLs.
3. In PyCharm create a Python run configuration with **Module name**
   `Chrome.probe`, working directory `Hermes`, and the existing Hermes venv.
   Set environment variable `HERMES_CHROME_TOKEN` to a local random secret
   of your choice (do not commit it). Otherwise the probe generates a fresh code.
   Optional parameters: `--aid <AID>`, `--file <AKF.yaml>`, `--port 8765`.
4. In the extension popup enter the matching code and port. Set 2 seconds for
   an unpacked-extension test, 60 for normal use. Click **Start** once.
   Chrome alarms can be delayed; shorter intervals depend on the browser version.
   The extension is now checking only the loopback endpoint, not ChatGPT.
5. Run the probe and choose an AID if requested. It uses `akf.create_task()`
   or reads the supplied UTF-8 file unchanged. No browser click is required
   to deliver this explicitly started probe while the listener is armed.
6. Observe the target chat. Use **Stop** when finished.

The probe serves one authenticated AKF on loopback and exits after receipt or
`forum.chrome_timeout_seconds`. The extension selects the exact target URL,
checks the SHA-256 and attempts one visible composer submission. Duplicate or
missing target tabs leave the request unconsumed; an ambiguous submission
stops the listener rather than retrying. No generated response is extracted,
and no repository writes occur. An HTTP receipt is not proof that the model
received the message. The `SEND` badge means the visible Send button was clicked,
not that a result was received. Do not use this to bypass provider limits.

The extension configuration is session-local; after browser restart, arm it
again. The polling interval controls local transport checks, not model
activation frequency. The future production response path is not implemented.

## Tests

With `Hermes` as working directory:
`python -m unittest discover -s tests -p test_chrome_transport.py`.
Frontend mocked tests: `node --test Chrome/extension/tests/*.test.mjs`.
