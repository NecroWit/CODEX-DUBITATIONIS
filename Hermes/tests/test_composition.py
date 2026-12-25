import tempfile
import unittest
from pathlib import Path

from composition import create_orchestrator
from router import Router
from settings import load_settings


class _Port:
    def activate(self, akf=None):
        return "id: observation:test\n"


class CompositionTests(unittest.TestCase):
    def test_load_yaml_and_schedule_bound_port(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "settings.yaml"
            path.write_text(
                "aletheons:\n  - aid: test-aid\n    modus: prime\n    kd_seconds: 0\n",
                encoding="utf-8",
            )
            settings = load_settings(path)
            router = Router()
            orchestrator = create_orchestrator(settings, router, {"test-aid": _Port()})
        self.assertEqual(orchestrator.activate_due(), {"test-aid": "id: observation:test\n"})
        self.assertEqual(
            router.send_to_modus("prime", "id: observation:incoming\n"),
            ("test-aid",),
        )
        self.assertEqual(
            orchestrator.activate_received("test-aid"), "id: observation:test\n"
        )

    def test_missing_port_is_reported(self):
        with self.assertRaises(KeyError):
            create_orchestrator({"aletheons": [{"aid": "missing", "kd_seconds": 1}]}, Router(), {})


if __name__ == "__main__":
    unittest.main()
