"""Smoke tests for WeatherReport."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import unittest
from weathercli import WeatherReport
from weathercli.factories import create_celsius_to_fahrenheit


class TestWeatherReport(unittest.TestCase):
    def test_call_and_history(self):
        report = WeatherReport([0, 10])
        report(create_celsius_to_fahrenheit())
        self.assertEqual(report.data, [32, 50])
        self.assertEqual(report.history(), ["transformer"])

    def test_len_and_str(self):
        report = WeatherReport([1, 2, 3])
        self.assertEqual(len(report), 3)
        self.assertIn("Погодный отчёт", str(report))


if __name__ == "__main__":
    unittest.main()
