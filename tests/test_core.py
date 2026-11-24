import unittest

from debounce_kit import Debouncer, Throttler


class FakeClock:
    def __init__(self, start=0.0):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, dt):
        self.now += dt


class TestDebouncer(unittest.TestCase):
    def test_trailing_only(self):
        clock = FakeClock()
        calls = []
        d = Debouncer(1.0, lambda x: calls.append(x), trailing=True, clock=clock)

        d(1)
        self.assertEqual(calls, [])
        clock.advance(0.5)
        d(2)
        self.assertEqual(calls, [])
        clock.advance(1.0)
        d(3)
        self.assertEqual(calls, [])
        d.flush()
        self.assertEqual(calls, [3])

    def test_leading_only(self):
        clock = FakeClock()
        calls = []
        d = Debouncer(1.0, lambda x: calls.append(x), leading=True, trailing=False, clock=clock)

        d(1)
        self.assertEqual(calls, [1])
        clock.advance(0.5)
        d(2)
        self.assertEqual(calls, [1])
        clock.advance(1.0)
        d(3)
        self.assertEqual(calls, [1, 3])

    def test_leading_and_trailing(self):
        clock = FakeClock()
        calls = []
        d = Debouncer(1.0, lambda x: calls.append(x), leading=True, trailing=True, clock=clock)

        d(1)
        self.assertEqual(calls, [1])
        clock.advance(0.5)
        d(2)
        self.assertEqual(calls, [1])
        d.flush()
        self.assertEqual(calls, [1, 2])

    def test_flush_without_pending(self):
        clock = FakeClock()
        calls = []
        d = Debouncer(1.0, lambda x: calls.append(x), leading=True, trailing=False, clock=clock)
        d(1)
        d.flush()
        self.assertEqual(calls, [1])

    def test_validation(self):
        with self.assertRaises(ValueError):
            Debouncer(1.0, lambda: None, leading=False, trailing=False)
        with self.assertRaises(ValueError):
            Debouncer(-1.0, lambda: None)
        with self.assertRaises(TypeError):
            Debouncer(1.0, "not callable")


class TestThrottler(unittest.TestCase):
    def test_leading_only(self):
        clock = FakeClock()
        calls = []
        t = Throttler(1.0, lambda x: calls.append(x), leading=True, trailing=False, clock=clock)

        t(1)
        self.assertEqual(calls, [1])
        t(2)
        self.assertEqual(calls, [1])
        clock.advance(1.0)
        t(3)
        self.assertEqual(calls, [1, 3])

    def test_trailing_only(self):
        clock = FakeClock()
        calls = []
        t = Throttler(1.0, lambda x: calls.append(x), leading=False, trailing=True, clock=clock)

        t(1)
        self.assertEqual(calls, [])
        t(2)
        self.assertEqual(calls, [])
        t.flush()
        self.assertEqual(calls, [2])

    def test_leading_and_trailing(self):
        clock = FakeClock()
        calls = []
        t = Throttler(1.0, lambda x: calls.append(x), leading=True, trailing=True, clock=clock)

        t(1)
        self.assertEqual(calls, [1])
        t(2)
        self.assertEqual(calls, [1])
        t.flush()
        self.assertEqual(calls, [1, 2])

    def test_flush_without_pending(self):
        clock = FakeClock()
        calls = []
        t = Throttler(1.0, lambda x: calls.append(x), leading=True, trailing=False, clock=clock)
        t(1)
        t.flush()
        self.assertEqual(calls, [1])

    def test_validation(self):
        with self.assertRaises(ValueError):
            Throttler(1.0, lambda: None, leading=False, trailing=False)
        with self.assertRaises(ValueError):
            Throttler(-1.0, lambda: None)
        with self.assertRaises(TypeError):
            Throttler(1.0, "not callable")


if __name__ == "__main__":
    unittest.main()
