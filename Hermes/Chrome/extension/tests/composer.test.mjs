import assert from "node:assert/strict";
import { test } from "node:test";
import { submitProbe } from "../submit.js";

const url = "https://chatgpt.com/c/1234-abcd";
const text = nodeValue => ({ nodeType: 3, nodeValue });
const element = (tagName, childNodes = [], classes = []) => ({
  nodeType: 1, tagName, childNodes,
  classList: { contains: name => classes.includes(name) }
});
const placeholder = () => element("BR", [], ["ProseMirror-trailingBreak"]);

function mockComposer(render, originalDraft = [element("P", [placeholder()])]) {
  let clicks = 0;
  const send = {
    getClientRects: () => [1],
    getAttribute: () => null,
    click: () => { clicks++; }
  };
  const editor = {
    ...element("DIV", originalDraft),
    id: "prompt-textarea",
    isContentEditable: true,
    isConnected: true,
    getClientRects: () => [1],
    getAttribute: () => null,
    closest: () => ({ querySelectorAll: () => [send] }),
    focus: () => {}
  };
  globalThis.location = { href: url };
  globalThis.HTMLTextAreaElement = class {};
  globalThis.getComputedStyle = () => ({ visibility: "visible" });
  globalThis.document = {
    querySelectorAll: () => [editor],
    createRange: () => ({ selectNodeContents: () => {}, collapse: () => {} }),
    execCommand: (_command, _ui, message) => {
      editor.childNodes = render(message);
      // Browser layout may report double newlines between paragraph elements.
      editor.innerText = message.replaceAll("\n", "\n\n");
      return true;
    }
  };
  globalThis.window = {
    getSelection: () => ({ removeAllRanges: () => {}, addRange: () => {} })
  };
  return () => clicks;
}

function paragraphs(message) {
  return message.split("\n").map(line => element("P", line ? [text(line)] : [placeholder()]));
}

test("multiline AKF preserves Unicode, indentation, empty and trailing lines", async () => {
  const message = "type: task\ncontent: |\n  Привет Ω  \n\n  end\n";
  const clicks = mockComposer(paragraphs);
  const result = await submitProbe(url, message);
  assert.equal(result.ok, true);
  assert.equal(clicks(), 1);
});

test("native div lines and explicit hard breaks preserve line boundaries", async () => {
  const message = "a\n  b\n\n";
  const clicks = mockComposer(() => [
    element("DIV", [text("a"), element("BR"), element("SPAN", [text("  b")])]),
    element("DIV", [element("BR")]),
    element("DIV", [element("BR")])
  ]);
  const result = await submitProbe(url, message);
  assert.equal(result.ok, true);
  assert.equal(clicks(), 1);
});

test("trailing placeholder after an actual hard break is not a second newline", async () => {
  const clicks = mockComposer(() => [
    element("P", [text("a"), element("BR"), placeholder()])
  ]);
  assert.equal((await submitProbe(url, "a\n")).ok, true);
  assert.equal(clicks(), 1);
});

test("real indentation loss prevents Send and reports the first mismatch", async () => {
  const clicks = mockComposer(message => paragraphs(message.replace("  entry", " entry")));
  const result = await submitProbe(url, "content: |\n  entry\n");
  assert.equal(result.ok, false);
  assert.match(result.reason, /first mismatch at 12 \(U\+0020 vs U\+0065\)/);
  assert.equal(clicks(), 0);
});

test("does not overwrite a non-empty existing draft", async () => {
  const clicks = mockComposer(paragraphs, [element("P", [text("existing draft")])]);
  const result = await submitProbe(url, "test");
  assert.equal(result.ok, false);
  assert.match(result.reason, /already contains a draft/);
  assert.equal(clicks(), 0);
});
