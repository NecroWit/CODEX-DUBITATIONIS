import { getStatus, start, stop, poll, onAlarm } from "./poller.js";

chrome.alarms.onAlarm.addListener(onAlarm);

chrome.runtime.onMessage.addListener((request, sender, respond) => {
  if (sender.url !== chrome.runtime.getURL("popup.html")) return false;
  let operation;
  switch (request.action) {
    case "status": operation = getStatus(); break;
    case "start": operation = start(request.token, request.interval, request.port); break;
    case "stop": operation = stop(); break;
    default: return false;
  }
  operation.then(state => {
    respond({ ok: true, state });
    if (request.action === "start") void poll().catch(error => stop(String(error)));
  }, error => respond({ ok: false, reason: String(error) }));
  return true;
});
