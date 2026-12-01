"""Smoke tests for WeatherPipeline."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import unittest
from weathercli import WeatherPipeline
from weathercli.factories import create_rainfall_filter


class TestWeatherPipeline(unittest.TestCase):
    def test_process_and_len(self):
        pipeline = WeatherPipeline([create_rainfall_filter(10)])
        self.assertEqual(pipeline.process([5, 10, 15]), [10, 15])
        self.assertEqual(len(pipeline), 1)

    def test_iteration(self):
        transformer = create_rainfall_filter(0)
        pipeline = WeatherPipeline([transformer])
        self.assertEqual(list(pipeline), [transformer])


if __name__ == "__main__":
    unittest.main()
