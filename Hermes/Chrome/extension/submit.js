/**
 * Executes in the selected tab, only after a user toolbar click.
 * Touches the visible composer and its Send button; never reads assistant output.
 */
export async function submitProbe(expectedUrl, message) {
  const fail = (reason) => ({ ok: false, reason });

  if (location.href !== expectedUrl) {
    return fail("The tab navigated before the probe.");
  }

  const isVisible = element => (
    element.getClientRects().length > 0 &&
    getComputedStyle(element).visibility === "visible"
  );
  const isEditor = element => (
    isVisible(element) &&
    (element.isContentEditable ||
      (element instanceof HTMLTextAreaElement && !element.disabled && !element.readOnly))
  );
  const generic = 'textarea,[contenteditable="true"],[contenteditable="plaintext-only"]';
  const selectors = [
    '#prompt-textarea, #prompt-textarea textarea, #prompt-textarea [contenteditable]',
    '[data-testid="prompt-textarea"], [data-testid="composer-input"], [data-testid="composer-textarea"]',
    '[role="textbox"][contenteditable], textarea[role="textbox"]',
    generic
  ];
  const describe = element => [
    element.tagName.toLowerCase(),
    element.id ? '#' + element.id : '',
    element.getAttribute('role') ? '[role=' + element.getAttribute('role') + ']' : '',
    element.getAttribute('data-testid') ? '[testid=' + element.getAttribute('data-testid') + ']' : ''
  ].join('');
  let editor;
  let genericMatch = false;
  for (const selector of selectors) {
    const candidates = Array.from(document.querySelectorAll(selector)).filter(isEditor);
    // A nested match may point inside the same contenteditable root.
    const roots = candidates.filter(item => !candidates.some(other => other !== item && other.contains(item)));
    if (roots.length === 1) {
      editor = roots[0];
      genericMatch = selector === generic;
      break;
    }
    if (roots.length > 1) {
      return fail("Multiple editors: " + roots.slice(0, 4).map(describe).join(", ") + ". No send attempted.");
    }
  }
  if (!editor) {
    const candidates = Array.from(document.querySelectorAll(generic)).slice(0, 5);
    return fail("Composer not found. Candidates: " + (candidates.map(describe).join(", ") || "none") +
      "; iframes: " + document.querySelectorAll("iframe").length);
  }

  const findSend = () => {
    const explicit = 'button[data-testid="send-button"], button[aria-label="Send message"], ' +
      'button[aria-label="Отправить сообщение"], button[aria-label="Send"], button[aria-label="Отправить"]';
    const form = editor.closest("form");
    const scoped = form ? Array.from(form.querySelectorAll(explicit)) : [];
    const matches = scoped.length ? scoped : Array.from(document.querySelectorAll(explicit));
    const visible = matches.filter(isVisible);
    return visible.length === 1 ? visible[0] : null;
  };
  // The Send button often appears only after input. For a generic editor,
  // require a form, an explicit textbox role, or an existing Send control.
  if (genericMatch && !editor.closest("form") && editor.getAttribute("role") !== "textbox" && !findSend()) {
    return fail("Unverified editor (" + describe(editor) + "). Nothing was inserted.");
  }

  const readDraft = () => (
    editor instanceof HTMLTextAreaElement ? editor.value : editor.innerText
  );

  if (readDraft().trim()) {
    return fail("The composer already contains a draft. Nothing was overwritten.");
  }

  editor.focus();
  if (editor instanceof HTMLTextAreaElement) {
    const setValue = Object.getOwnPropertyDescriptor(
      HTMLTextAreaElement.prototype, "value"
    ).set;
    setValue.call(editor, message);
    editor.dispatchEvent(new InputEvent("input", {
      bubbles: true, inputType: "insertText", data: message
    }));
  } else {
    const range = document.createRange();
    range.selectNodeContents(editor);
    range.collapse(false);
    const selection = window.getSelection();
    if (!selection) {
      return fail("The editor selection is unavailable.");
    }
    selection.removeAllRanges();
    selection.addRange(range);
    if (!document.execCommand("insertText", false, message)) {
      return fail("The browser rejected text insertion. No send was attempted.");
    }
  }

  const deadline = Date.now() + 3000;
  while (Date.now() < deadline) {
    if (location.href !== expectedUrl || !editor.isConnected) {
      return fail("The conversation changed before submission.");
    }
    const normalize = value => value.replace(/\r\n/g, "\n");
    if (normalize(readDraft()) !== normalize(message)) {
      return fail("Editor altered the AKF. Expected length: " + message.length + ", displayed length: " + readDraft().length + ". No send attempted.");
    }

    const send = findSend();
    if (send && !send.disabled && send.getAttribute("aria-disabled") !== "true"
        && send.getClientRects().length > 0) {
      send.click();
      return { ok: true, reason: "Send button clicked once; delivery must be checked in the chat." };
    }
    await new Promise(resolve => setTimeout(resolve, 100));
  }

  return fail("Send button not available. The test draft may remain; no send was attempted.");
}
