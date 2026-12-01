"""Smoke tests for weather transformation factories."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import unittest
from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_rainfall_filter,
    create_pressure_normalizer,
    create_pipeline,
)


class TestFactories(unittest.TestCase):
    def test_celsius_to_fahrenheit(self):
        self.assertEqual(create_celsius_to_fahrenheit()([0, 100]), [32, 212])

    def test_rainfall_filter(self):
        self.assertEqual(create_rainfall_filter(10)([5, 10, 15]), [10, 15])

    def test_pressure_normalizer(self):
        self.assertEqual(create_pressure_normalizer(760)([750, 760, 770]),
                         [-10, 0, 10])

    def test_create_pipeline(self):
        pipeline = create_pipeline([
            create_rainfall_filter(10),
            create_pressure_normalizer(10),
        ])
        self.assertEqual(pipeline([5, 10, 15]), [0, 5])


if __name__ == "__main__":
    unittest.main()
