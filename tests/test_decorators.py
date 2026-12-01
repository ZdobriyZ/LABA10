"""Smoke tests for decorators."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import unittest
from weathercli.decorators import count_calls, retry


class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def add(a, b):
            return a + b

        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add.call_count, 1)

    def test_retry_success(self):
        calls = {"count": 0}

        @retry(times=3)
        def sometimes_fails():
            calls["count"] += 1
            if calls["count"] < 2:
                raise ValueError("not yet")
            return "ok"

        self.assertEqual(sometimes_fails(), "ok")
        self.assertEqual(calls["count"], 2)


if __name__ == "__main__":
    unittest.main()
