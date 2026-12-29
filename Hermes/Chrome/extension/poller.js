import { deliver } from "./delivery.js";

const ALARM = "hermes-local-check";
const KEY = "hermesProbe";
const STATUS_KEY = "hermesProbeStatus";
const DEFAULTS = { enabled: false, interval: 60, port: 8765, reason: "Stopped." };
let running = false;

async function readState() {
  const data = await chrome.storage.session.get(KEY);
  return data[KEY] ?? DEFAULTS;
}

async function writeState(state) {
  await chrome.storage.session.set({ [KEY]: state });
}

async function badge(text, title, color) {
  await chrome.action.setBadgeText({ text });
  await chrome.action.setBadgeBackgroundColor({ color });
  await chrome.action.setTitle({ title });
}

export async function getStatus() {
  const { token: _secret, ...publicState } = await readState();
  const status = (await chrome.storage.session.get(STATUS_KEY))[STATUS_KEY];
  if (publicState.enabled && status?.session === publicState.session) {
    return { ...publicState, reason: status.reason, lastState: status.state, checkedAt: status.checkedAt };
  }
  return publicState;
}

export async function start(token, interval, port) {
  if (running || (await readState()).enabled) throw new Error("Stop the current listener first.");
  if (typeof token !== "string" || !token.trim()) throw new Error("Enter the pairing code.");
  if (!Number.isInteger(interval) || interval < 2 || interval > 3600) throw new Error("Interval must be 2–3600 seconds.");
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error("Invalid local port.");
  const state = { enabled: true, token: token.trim(), interval, port, session: crypto.randomUUID(), reason: "Waiting for Hermes." };
  await writeState(state);
  try {
    await chrome.alarms.create(ALARM, { periodInMinutes: interval / 60 });
  } catch (error) {
    await stop(String(error));
    throw error;
  }
  await badge("WAIT", state.reason, "#1d4ed8");
  return getStatus();
}

export async function stop(reason = "Stopped.") {
  const state = await readState();
  // Do not persist credentials after stopping.
  await writeState({ enabled: false, interval: state.interval, port: state.port, reason });
  await chrome.alarms.clear(ALARM);
  await badge("OFF", reason, "#475569");
  return getStatus();
}

export async function poll() {
  if (running) return;
  running = true;
  try {
    const state = await readState();
    if (!state.enabled) { await chrome.alarms.clear(ALARM); return; }
    const isEnabled = async () => {
      const latest = await readState();
      return latest.enabled && latest.session === state.session;
    };
    const result = await deliver(state, isEnabled);
    if (!await isEnabled()) return;
    if (result.state === "error") {
      await stop(result.reason);
      await badge("ERR", result.reason, "#b91c1c");
      return;
    }
    // Keep status separate so a completed poll cannot re-enable a stopped listener.
    await chrome.storage.session.set({ [STATUS_KEY]: { session: state.session, checkedAt: Date.now(), ...result } });
    if (!await isEnabled()) return;
    if (result.state === "submitted") {
      await badge("SEND", result.reason, "#15803d");
    } else {
      await badge("WAIT", result.reason, "#1d4ed8");
    }
  } finally {
    running = false;
  }
}

export function onAlarm(alarm) {
  if (alarm.name === ALARM) void poll().catch(error => stop(String(error)));
}
