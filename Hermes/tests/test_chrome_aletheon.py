import unittest
from unittest.mock import patch

from chrome_aletheon import ChromeAletheon, open_chrome
from composition import create_external_orchestrator


class ChromeAletheonTests(unittest.TestCase):
    def test_on_demand_binding_to_existing_chat(self):
        calls = []

        def exchange(aid, url, akf):
            calls.append((aid, url, akf))
            return "id: result:test\n"

        url = "https://chatgpt.com/c/abc123"
        settings = {"aletheons": [{"aid": "a", "modus": "prime"}],
                    "forum": {"bindings": {"a": {"adapter": "chrome", "url": url}}}}
        orchestrator = create_external_orchestrator(settings, exchange)
        self.assertEqual(calls, [])
        payload = "id: test\ncontent: |\n  Тест  \n"
        self.assertEqual(orchestrator.deliver_to_aid("a", payload), "id: result:test\n")
        self.assertEqual(calls, [("a", url, payload)])

    def test_kd_does_not_construct_akf(self):
        with patch("chrome_aletheon.open_chrome") as launch:
            calls = []
            port = ChromeAletheon("a", "https://chatgpt.com/c/abc",
                                  lambda aid, url, akf: calls.append(akf) or "response")
            port.activate()
            self.assertEqual(calls, [None])
            launch.assert_not_called()

    def test_rejects_chatgpt_home_and_unsafe_urls(self):
        for url in ("https://chatgpt.com/", "file:///tmp/data", "https://user:secret@chatgpt.com/c/a"):
            with self.assertRaises(ValueError):
                ChromeAletheon("a", url, lambda *_: "")

    @patch("chrome_aletheon.subprocess.Popen")
    def test_opens_configured_chrome_without_shell_or_debugging(self, popen):
        open_chrome("https://chatgpt.com/c/abc", "chrome.exe")
        popen.assert_called_once_with(["chrome.exe", "https://chatgpt.com/c/abc"])
