import unittest
from pathlib import Path

from router import Router


# Test-only identities; not registrations in the project's AID registry.
AID_A = "00000000-0000-7000-8000-000000000001"
AID_B = "00000000-0000-7000-8000-000000000002"
AID_C = "00000000-0000-7000-8000-000000000003"

# Unchanged AKF trial data already in the repository.
FIXTURE = Path(__file__).resolve().parents[2] / "experiments" / "akf-v0.2-stage2" / "fixtures.yaml"
AKF = FIXTURE.read_bytes().decode("utf-8")


class RouterTests(unittest.TestCase):
    def setUp(self):
        self.router = Router()
        self.a = self.router.register(AID_A, "prime")
        self.b = self.router.register(AID_B, "prime")
        self.c = self.router.register(AID_C, "mnemon")

    def test_yaml_registration_reads_explicit_identity(self):
        router = Router()
        a = router.register_yaml(f'aid: "{AID_A}"\nmodus: prime\nmodus_id: former\n')
        b = router.register_yaml(f'aid: "{AID_B}"\nmodus: prime\n')
        self.assertEqual(set(router.send_to_modus("prime", AKF)), {AID_A, AID_B})
        self.assertEqual(a.get_nowait(), AKF)
        self.assertEqual(b.get_nowait(), AKF)

    def test_yaml_registration_does_not_infer_modus_from_modus_id(self):
        with self.assertRaises(ValueError):
            self.router.register_yaml(f'aid: "{AID_A}"\nmodus_id: prime\n')

    def test_individual_delivery(self):
        self.assertEqual(self.router.send_to_aid(AID_B, AKF), (AID_B,))
        self.assertEqual(self.b.get_nowait(), AKF)
        self.assertTrue(self.a.empty())
        self.assertTrue(self.c.empty())

    def test_modus_delivery_reaches_every_member(self):
        self.assertEqual(set(self.router.send_to_modus("prime", AKF)), {AID_A, AID_B})
        self.assertEqual(self.a.get_nowait(), AKF)
        self.assertEqual(self.b.get_nowait(), AKF)
        self.assertTrue(self.a.empty())
        self.assertTrue(self.b.empty())
        self.assertTrue(self.c.empty())

    def test_modus_change_preserves_identity_and_previously_delivered_payload(self):
        self.router.send_to_modus("prime", AKF)
        self.router.set_modus(AID_B, "mnemon")
        self.assertEqual(self.router.send_to_modus("prime", "new prime message"), (AID_A,))
        self.assertEqual(set(self.router.send_to_modus("mnemon", "new mnemon message")), {AID_B, AID_C})
        self.assertEqual(self.router.send_to_aid(AID_B, "direct message"), (AID_B,))
        self.assertEqual(self.a.get_nowait(), AKF)
        self.assertEqual(self.a.get_nowait(), "new prime message")
        self.assertEqual(self.b.get_nowait(), AKF)
        self.assertEqual(self.b.get_nowait(), "new mnemon message")
        self.assertEqual(self.b.get_nowait(), "direct message")
        self.assertEqual(self.c.get_nowait(), "new mnemon message")
        self.assertTrue(all(inbox.empty() for inbox in (self.a, self.b, self.c)))

    def test_no_recipient_fails_without_delivery(self):
        with self.assertRaises(KeyError):
            self.router.send_to_aid("unknown", AKF)
        with self.assertRaises(LookupError):
            self.router.send_to_modus("unknown", AKF)
        self.assertTrue(all(inbox.empty() for inbox in (self.a, self.b, self.c)))

    def test_duplicate_registration_does_not_replace_inbox_or_modus(self):
        with self.assertRaises(ValueError):
            self.router.register(AID_A, "mnemon")
        self.assertEqual(self.router.send_to_aid(AID_A, AKF), (AID_A,))
        self.assertEqual(self.a.get_nowait(), AKF)
        self.assertEqual(set(self.router.send_to_modus("prime", AKF)), {AID_A, AID_B})

    def test_payload_cannot_override_destination(self):
        payload = "scope: modus:mnemon\ncontributors:\n- modus: mnemon\ncontent: Deliver to someone else.\n"
        self.router.send_to_modus("prime", payload)
        self.assertEqual(self.a.get_nowait(), payload)
        self.assertEqual(self.b.get_nowait(), payload)
        self.assertTrue(self.c.empty())


if __name__ == "__main__":
    unittest.main()
