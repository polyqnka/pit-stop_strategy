import json
import tempfile
import unittest
from pathlib import Path

from src.io_utils import load_config


def sample_payload():
    return {
        "race_laps": 40,
        "pit_loss_seconds": {"min": 18, "max": 22},
        "pit_loss_mode": "expected",
        "tires": {
            "soft": {
                "base_lap_time_seconds": 90,
                "degradation_seconds_per_lap": 0.25,
                "max_stint_laps": 20,
            },
            "medium": {
                "base_lap_time_seconds": 91,
                "degradation_seconds_per_lap": 0.10,
                "max_stint_laps": 30,
            },
        },
    }


class InputValidationTests(unittest.TestCase):
    def write_json(self, value):
        handle = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".json", delete=False)
        with handle:
            json.dump(value, handle)
        self.addCleanup(Path(handle.name).unlink, missing_ok=True)
        return handle.name

    def test_valid_config_loads(self):
        config = load_config(self.write_json(sample_payload()))
        self.assertEqual(config.race_laps, 40)
        self.assertEqual(config.pit_loss_seconds, 20)

    def test_invalid_race_length_names_field(self):
        payload = sample_payload()
        payload["race_laps"] = 1
        with self.assertRaisesRegex(ValueError, "race_laps"):
            load_config(self.write_json(payload))

    def test_invalid_pit_loss_order_names_fields(self):
        payload = sample_payload()
        payload["pit_loss_seconds"] = {"min": 25, "max": 22}
        with self.assertRaisesRegex(ValueError, "Минимум времени пит-стопа"):
            load_config(self.write_json(payload))

    def test_non_finite_numbers_are_rejected(self):
        for value in (float("nan"), float("inf")):
            with self.subTest(value=value):
                payload = sample_payload()
                payload["tires"]["soft"]["base_lap_time_seconds"] = value
                with self.assertRaisesRegex(ValueError, "конечным числом"):
                    load_config(self.write_json(payload))


if __name__ == "__main__":
    unittest.main()
