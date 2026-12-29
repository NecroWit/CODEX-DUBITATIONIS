const token = document.querySelector("#token");
const interval = document.querySelector("#interval");
const port = document.querySelector("#port");
const start = document.querySelector("#start");
const stop = document.querySelector("#stop");
const status = document.querySelector("#status");

function render(state) {
  token.disabled = interval.disabled = port.disabled = start.disabled = state.enabled;
  stop.disabled = !state.enabled;
  interval.value = state.interval;
  port.value = state.port;
  const time = state.checkedAt ? new Date(state.checkedAt).toLocaleTimeString() + " · " : "";
  status.textContent = time + state.reason;
}

let sequence = 0;
async function call(request) {
  const current = ++sequence;
  try {
    const result = await chrome.runtime.sendMessage(request);
    if (current !== sequence) return;
    if (!result?.ok) { status.textContent = result?.reason ?? "No response."; return; }
    render(result.state);
  } catch (error) {
    if (current === sequence) status.textContent = String(error);
  }
}

start.addEventListener("click", async () => {
  start.disabled = true;
  await call({ action: "start", token: token.value, interval: Number(interval.value), port: Number(port.value) });
  token.value = "";
  // Restore button state even when validation failed.
  if (!token.disabled) start.disabled = false;
});
stop.addEventListener("click", () => call({ action: "stop" }));
// Observe completed polls without starting additional deliveries.
chrome.storage.onChanged.addListener((changes, area) => {
  if (area === "session" && (changes.hermesProbeStatus || changes.hermesProbe)) {
    void call({ action: "status" });
  }
});
void call({ action: "status" });
