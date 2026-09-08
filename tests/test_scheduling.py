from datetime import datetime
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from public_samples.domain.scheduling import Appointment, available_slots, overlaps


class SchedulingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.start = datetime(2026, 9, 8, 9, 0)

    def test_adjacent_intervals_do_not_overlap(self) -> None:
        appointment = Appointment("pro-1", self.start, 30)
        self.assertFalse(
            overlaps(
                datetime(2026, 9, 8, 9, 30),
                datetime(2026, 9, 8, 10, 0),
                appointment,
            )
        )

    def test_busy_interval_is_removed_from_available_slots(self) -> None:
        appointments = [
            Appointment(
                "pro-1",
                datetime(2026, 9, 8, 10, 0),
                60,
            )
        ]

        result = available_slots(
            professional_id="pro-1",
            day_start=self.start,
            day_end=datetime(2026, 9, 8, 12, 0),
            service_minutes=60,
            step_minutes=60,
            appointments=appointments,
        )

        self.assertEqual(
            result,
            [
                datetime(2026, 9, 8, 9, 0),
                datetime(2026, 9, 8, 11, 0),
            ],
        )

    def test_other_professional_does_not_block_slots(self) -> None:
        appointments = [Appointment("pro-2", self.start, 60)]

        result = available_slots(
            professional_id="pro-1",
            day_start=self.start,
            day_end=datetime(2026, 9, 8, 10, 0),
            service_minutes=60,
            step_minutes=30,
            appointments=appointments,
        )

        self.assertEqual(result, [self.start])

    def test_invalid_duration_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            available_slots(
                professional_id="pro-1",
                day_start=self.start,
                day_end=datetime(2026, 9, 8, 10, 0),
                service_minutes=0,
                step_minutes=30,
                appointments=[],
            )


if __name__ == "__main__":
    unittest.main()
