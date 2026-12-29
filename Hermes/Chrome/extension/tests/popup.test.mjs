import assert from "node:assert/strict";
import { test } from "node:test";

test("open popup follows live status without starting another delivery", async () => {
  const controls = new Map();
  globalThis.document = { querySelector(selector) {
    const control = { addEventListener() {} };
    controls.set(selector, control);
    return control;
  }};
  let changed;
  let state = { enabled: true, reason: "Waiting for Hermes.", interval: 5, port: 8765 };
  const actions = [];
  globalThis.chrome = {
    storage: { onChanged: { addListener(listener) { changed = listener; } } },
    runtime: { sendMessage: async ({ action }) => {
      actions.push(action);
      return { ok: true, state };
    }}
  };
  await import("../popup.js");
  const status = controls.get("#status");
  assert.equal(status.textContent, state.reason);
  state = { ...state, reason: "Target chat is not open.", checkedAt: Date.now() };
  changed({ hermesProbeStatus: {} }, "session");
  await Promise.resolve();
  assert.ok(status.textContent.endsWith(" · " + state.reason));
  state = { ...state, enabled: false, reason: "Invalid pairing code" };
  changed({ hermesProbe: {} }, "session");
  await Promise.resolve();
  assert.equal(controls.get("#start").disabled, false);
  assert.deepEqual(actions, ["status", "status", "status"]);
});
