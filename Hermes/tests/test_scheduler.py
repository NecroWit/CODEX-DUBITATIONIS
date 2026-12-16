import unittest

from scheduler import Scheduler


class SchedulerTests(unittest.TestCase):
    def test_activation_is_due_after_kd(self):
        now = 0
        scheduler = Scheduler(clock=lambda: now)
        scheduler.schedule("a", 5)

        now = 4
        self.assertEqual(scheduler.due(), ())
        now = 5
        self.assertEqual(scheduler.due(), ("a",))
        self.assertEqual(scheduler.due(), ())

    def test_independent_kd(self):
        now = 0
        scheduler = Scheduler(clock=lambda: now)
        scheduler.schedule("a", 5)
        scheduler.schedule("b", 10)

        now = 5
        self.assertEqual(scheduler.due(), ("a",))
        now = 10
        self.assertEqual(scheduler.due(), ("b",))

    def test_rescheduling_replaces_deadline(self):
        now = 0
        scheduler = Scheduler(clock=lambda: now)
        scheduler.schedule("a", 5)
        now = 2
        scheduler.schedule("a", 5)
        now = 5
        self.assertEqual(scheduler.due(), ())
        now = 7
        self.assertEqual(scheduler.due(), ("a",))

    def test_negative_kd_is_rejected(self):
        with self.assertRaises(ValueError):
            Scheduler().schedule("a", -1)


if __name__ == "__main__":
    unittest.main()
