import { submitProbe } from "./submit.js";

function isConversation(url) {
  if (typeof url !== "string") return false;
  try {
    const parsed = new URL(url);
    return parsed.origin === "https://chatgpt.com" && /^\/c\/[0-9a-f-]+\/?$/i.test(parsed.pathname);
  } catch {
    return false;
  }
}

export function selectTarget(tabs, url) {
  if (!isConversation(url)) throw new Error("Invalid target conversation URL.");
  const matches = tabs.filter(tab => Number.isInteger(tab.id) && tab.url === url);
  if (!matches.length) throw new Error("Target chat is not open. Open the configured URL in Chrome.");
  const ready = matches.filter(tab => tab.status !== "loading" && !tab.discarded);
  if (!ready.length) throw new Error("Target chat is loading or discarded. Open it and wait for loading.");
  return ready.find(tab => tab.active) ?? ready[0];
}

async function digestUtf8(text) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return Array.from(new Uint8Array(digest), byte => byte.toString(16).padStart(2, "0")).join("");
}

class HttpError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

async function request(config, path, data) {
  const response = await fetch("http://127.0.0.1:" + config.port + path, {
    method: "POST",
    headers: { "Authorization": "Bearer " + config.token, "Content-Type": "application/json" },
    body: JSON.stringify(data),
    cache: "no-store",
    redirect: "error",
    signal: AbortSignal.timeout(8000)
  });
  if (!response.ok) throw new HttpError(response.status, "Hermes HTTP " + response.status + ": " + await response.text());
  return response.json();
}

// Returns a transport status, not a model result. Only the local endpoint is polled.
export async function deliver(config, isEnabled) {
  let target;
  try {
    target = await request(config, "/target", {});
  } catch (error) {
    if (error instanceof TypeError || error.name === "TimeoutError" || error.status === 410) {
      return { state: "waiting", reason: "Waiting for a local Hermes request." };
    }
    return { state: "error", reason: String(error) };
  }
  let tab;
  try {
    tab = selectTarget(await chrome.tabs.query({ url: "https://chatgpt.com/*" }), target.url);
    const current = await chrome.tabs.get(tab.id);
    if (current.url !== target.url || current.status === "loading") throw new Error("Target changed before delivery.");
  } catch (error) {
    return { state: "waiting", reason: String(error) };
  }
  if (!await isEnabled()) return { state: "stopped", reason: "Stopped before delivery." };
  // After requesting the payload, never retry an ambiguous submission.
  try {
    const payload = await request(config, "/probe", { url: target.url });
    if (payload.url !== target.url || payload.aid !== target.aid || typeof payload.akf !== "string" || !payload.akf.length) {
      throw new Error("Invalid request or recipient.");
    }
    if (await digestUtf8(payload.akf) !== payload.sha256) throw new Error("AKF checksum mismatch.");
    if (!await isEnabled()) throw new Error("Stopped after receipt. No send attempted.");
    await chrome.tabs.update(tab.id, { active: true });
    if (Number.isInteger(tab.windowId)) await chrome.windows.update(tab.windowId, { focused: true });
    const ready = await chrome.tabs.get(tab.id);
    if (ready.url !== target.url || ready.status === "loading") throw new Error("Target changed before submission.");
    if (!await isEnabled()) throw new Error("Stopped before submission.");
    const [execution] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: submitProbe,
      args: [target.url, payload.akf]
    });
    const result = execution?.result;
    return { state: result?.ok ? "submitted" : "error", reason: result?.reason ?? "No execution result." };
  } catch (error) {
    return { state: "error", reason: String(error) };
  }
}
