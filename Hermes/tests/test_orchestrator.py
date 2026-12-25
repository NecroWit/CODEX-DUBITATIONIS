import unittest

from orchestrator import Orchestrator
from router import Router
from scheduler import Scheduler


AKF = 'id: observation:test\ncontent: |\n  Knowledge with  spaces.\n'


class _Port:
    def __init__(self, akf):
        self.akf = akf
        self.calls = []

    def activate(self, akf=None):
        self.calls.append(akf)
        return self.akf


class OrchestratorTests(unittest.TestCase):
    def test_kd_activates_only_due_aletheon_and_returns_its_akf(self):
        now = 0
        scheduler = Scheduler(clock=lambda: now)
        payload = "id: observation:test\ncontent: |\n  Test knowledge.\n"
        a = _Port(payload)
        b = _Port("id: observation:other\n")
        orchestrator = Orchestrator(scheduler, Router(), {"a": a, "b": b})

        scheduler.schedule("a", 5)
        scheduler.schedule("b", 10)
        self.assertEqual(orchestrator.activate_due(), {})
        self.assertEqual(a.calls, [])
        self.assertEqual(b.calls, [])

        now = 5
        self.assertEqual(orchestrator.activate_due(), {"a": payload})
        self.assertEqual(a.calls, [None])
        self.assertEqual(b.calls, [])
        self.assertEqual(orchestrator.activate_due(), {})

        now = 10
        self.assertEqual(orchestrator.activate_due(), {"b": b.akf})
        self.assertEqual(b.calls, [None])

    def test_direct_delivery_activates_only_recipient(self):
        router = Router()
        router.register("a", "prime")
        router.register("b", "prime")
        a, b = _Port("result: a\n"), _Port("result: b\n")
        orchestrator = Orchestrator(Scheduler(), router, {"a": a, "b": b})

        router.send_to_aid("b", AKF)

        self.assertIsNone(orchestrator.activate_received("a"))
        self.assertEqual(orchestrator.activate_received("b"), b.akf)
        self.assertEqual(a.calls, [])
        self.assertEqual(b.calls, [AKF])
        self.assertIsNone(orchestrator.activate_received("b"))
        self.assertEqual(b.calls, [AKF])

    def test_modus_delivery_activates_every_member(self):
        router = Router()
        router.register("a", "prime")
        router.register("b", "prime")
        router.register("c", "mnemon")
        ports = {aid: _Port(f"result: {aid}\n") for aid in ("a", "b", "c")}
        orchestrator = Orchestrator(Scheduler(), router, ports)

        recipients = router.send_to_modus("prime", AKF)
        results = {aid: orchestrator.activate_received(aid) for aid in recipients}

        self.assertEqual(results, {"a": ports["a"].akf, "b": ports["b"].akf})
        self.assertEqual(ports["a"].calls, [AKF])
        self.assertEqual(ports["b"].calls, [AKF])
        self.assertEqual(ports["c"].calls, [])

    def test_pending_deliveries_activate_in_order(self):
        router = Router()
        router.register("a", "prime")
        a = _Port("result: a\n")
        orchestrator = Orchestrator(Scheduler(), router, {"a": a})
        next_akf = "id: observation:next\n"

        router.send_to_aid("a", AKF)
        router.send_to_aid("a", next_akf)

        self.assertEqual(orchestrator.activate_received("a"), a.akf)
        self.assertEqual(orchestrator.activate_received("a"), a.akf)
        self.assertIsNone(orchestrator.activate_received("a"))
        self.assertEqual(a.calls, [AKF, next_akf])

    def test_missing_port_does_not_consume_delivery(self):
        router = Router()
        router.register("a", "prime")
        router.send_to_aid("a", AKF)
        orchestrator = Orchestrator(Scheduler(), router, {})

        with self.assertRaises(KeyError):
            orchestrator.activate_received("a")
        self.assertEqual(router.receive("a"), AKF)


if __name__ == "__main__":
    unittest.main()
