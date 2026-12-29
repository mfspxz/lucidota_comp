import unittest

from demo import chronological_join, clock_demo_stub, clock_shaper


class TimestampTests(unittest.TestCase):
    def test_non_utc_offset(self):
        self.assertEqual(
            clock_shaper("2026-01-01T10:00:00+02:00"),
            "2026-01-01T08:00:00+00:00",
        )

    def test_cross_midnight(self):
        self.assertEqual(
            clock_shaper("2026-01-01T23:45:00-03:30"),
            "2026-01-02T03:15:00+00:00",
        )

    def test_without_offset_rejected(self):
        with self.assertRaisesRegex(ValueError, "explicit UTC offset"):
            clock_shaper("2026-01-01T10:00:00")

    def test_date_only_rejected(self):
        with self.assertRaisesRegex(ValueError, "explicit UTC offset"):
            clock_shaper("2026-01-01")

    def test_invalid_date_rejected(self):
        with self.assertRaises(ValueError):
            clock_shaper("2026-02-30T00:00:00+00:00")

    def test_composition_and_stub_distinction(self):
        rows = [
            ("2026-01-01T09:00:00+00:00", "second"),
            ("2026-01-01T10:00:00+02:00", "first"),
        ]
        expected = [
            ("2026-01-01T08:00:00+00:00", "first"),
            ("2026-01-01T09:00:00+00:00", "second"),
        ]
        self.assertEqual(chronological_join(rows, clock_shaper), expected)
        self.assertNotEqual(chronological_join(rows, clock_demo_stub), expected)

    def test_uncertain_timestamp_does_not_compose(self):
        with self.assertRaises(ValueError):
            chronological_join(
                [("2026-01-01T10:00:00", "uncertain")], clock_shaper
            )


if __name__ == "__main__":
    unittest.main()
