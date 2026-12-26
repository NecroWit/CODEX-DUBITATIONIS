/**
 * Executes in the selected tab after an explicitly started Forum activation.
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

  // innerText inserts presentation-dependent paragraph separators. Recover
  // plain text from the editor's actual line structure instead. Keep every
  // text character (including indentation and trailing whitespace) unchanged.
  // Keep this helper inside submitProbe: Chrome injects the function by value.
  const blockTags = new Set(["P", "DIV"]);
  const inlineTags = new Set(["SPAN", "B", "STRONG", "I", "EM", "U", "S", "CODE", "MARK"]);
  const isBreak = node => node.nodeType === 1 && node.tagName === "BR";
  const isPlaceholder = node => isBreak(node) &&
    node.classList.contains("ProseMirror-trailingBreak");

  const readInline = node => {
    if (node.nodeType === 3) return node.nodeValue;
    if (isPlaceholder(node)) return "";
    if (isBreak(node)) return "\n";
    if (node.nodeType === 1 && inlineTags.has(node.tagName)) {
      return Array.from(node.childNodes, readInline).join("");
    }
    throw new Error("Unsupported composer markup. No send attempted.");
  };

  const readLines = element => {
    const children = Array.from(element.childNodes);
    if (children.length === 1 && isBreak(children[0])) return "";
    const lines = [];
    let inline = "";
    let hasInline = false;
    for (const node of children) {
      if (node.nodeType === 1 && blockTags.has(node.tagName)) {
        if (hasInline) lines.push(inline);
        lines.push(readLines(node));
        inline = "";
        hasInline = false;
      } else if (!isPlaceholder(node)) {
        inline += readInline(node);
        hasInline = true;
      }
    }
    if (hasInline) lines.push(inline);
    return lines.join("\n");
  };
  const readDraft = () => (
    editor instanceof HTMLTextAreaElement ? editor.value : readLines(editor)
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
    const expected = normalize(message);
    const actual = normalize(readDraft());
    if (actual !== expected) {
      let offset = 0;
      while (offset < Math.min(expected.length, actual.length) && expected[offset] === actual[offset]) offset++;
      const code = text => offset >= text.length ? "end" : "U+" + text.charCodeAt(offset).toString(16).padStart(4, "0");
      return fail("Editor altered the AKF. Expected length: " + expected.length +
        ", reconstructed length: " + actual.length + ", first mismatch at " + offset +
        " (" + code(expected) + " vs " + code(actual) + "). No send attempted.");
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
