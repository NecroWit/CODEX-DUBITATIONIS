import assert from "node:assert/strict";
import { test } from "node:test";
import { createHash } from "node:crypto";
import { deliver, selectTarget } from "../delivery.js";
import { start, stop, getStatus, poll } from "../poller.js";

const url = "https://chatgpt.com/c/1234-abcd";
const tab = { id: 77, windowId: 4, index: 5, url, status: "complete", active: false };
const akf = "schema_version: '0.2'\ncontent: |\n  Привет Ω";
const hash = createHash("sha256").update(akf).digest("hex");

test("selects inactive tab by URL and rejects missing or loading targets", () => {
  const tabs = [{ id: 1, url: "https://chatgpt.com/c/0000" }, tab];
  assert.equal(selectTarget(tabs, url).id, 77);
  assert.throws(() => selectTarget([], url), /not open/);

  assert.throws(() => selectTarget([{ ...tab, status: "loading" }], url), /loading/);
});

test("duplicate conversations prefer an active ready match then the first ready match", () => {
  const second = { ...tab, id: 88, windowId: 7 };
  const active = { ...second, active: true };
  assert.equal(selectTarget([tab, active], url), active);
  assert.equal(selectTarget([tab, second], url), tab);
  assert.equal(selectTarget([{ ...tab, active: true, status: "loading" }, second], url), second);
  assert.equal(selectTarget([{ ...tab, discarded: true }, second], url), second);
  assert.equal(selectTarget([{ ...active, url: url + "0" }, tab], url), tab);
  assert.equal(selectTarget([{ ...tab, active: true }, active], url).id, tab.id);
});

test("polling with duplicate tabs claims and submits the payload only once", async () => {
  const storage = {};
  const sent = [];
  const calls = [];
  let server = false;
  let consumed = false;
  let alarm = null;
  globalThis.chrome = {
    storage: { session: {
      get: async key => ({ [key]: storage[key] }),
      set: async data => Object.assign(storage, data)
    }},
    alarms: {
      create: async (name, opts) => { alarm = { name, ...opts }; },
      clear: async () => { alarm = null; }
    },
    action: { setBadgeText: async () => {}, setBadgeBackgroundColor: async () => {}, setTitle: async () => {} },
    tabs: {
      query: async q => { assert.deepEqual(q, { url: "https://chatgpt.com/*" }); return [{ ...tab, id: 88 }, { ...tab, active: true }]; },
      get: async id => { assert.equal(id, tab.id); return tab; },
      update: async id => { assert.equal(id, tab.id); }
    },
    windows: { update: async id => assert.equal(id, tab.windowId) },
    scripting: { executeScript: async opts => {
      sent.push(opts); return [{ result: { ok: true, reason: "clicked once" } }];
    }}
  };
  globalThis.fetch = async (endpoint, opts) => {
    calls.push(endpoint);
    assert.equal(opts.headers.Authorization, "Bearer test-code");
    if (!server) throw new TypeError("No local server");
    if (endpoint.endsWith("/target")) {
      if (consumed) return { ok: false, status: 410, text: async () => "Consumed" };
      return { ok: true, json: async () => ({ aid: "a", url }) };
    }
    assert.equal(JSON.parse(opts.body).url, url);
    assert(!consumed);
    consumed = true;
    return { ok: true, json: async () => ({ aid: "a", url, akf, sha256: hash }) };
  };

  await start("test-code", 2, 8765);
  assert.equal(alarm.periodInMinutes, 2 / 60);
  assert.equal((await getStatus()).token, undefined);
  await poll();
  assert.equal((await getStatus()).lastState, "waiting");
  assert.equal(sent.length, 0);
  server = true;
  await poll();
  assert.equal((await getStatus()).lastState, "submitted");
  assert.equal(sent.length, 1);
  assert.equal(sent[0].target.tabId, tab.id);
  assert.deepEqual(sent[0].args, [url, akf]);
  await poll();
  assert.equal(sent.length, 1);
  assert.equal(calls.filter(path => path.endsWith("/probe")).length, 1);
  await stop();
  const count = calls.length;
  await poll();
  assert.equal(calls.length, count);
  assert.equal(alarm, null);
  assert.equal((await getStatus()).enabled, false);
});
