"""Run with: python3 -m unittest discover -s tests -v"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from router import Request, route  # noqa: E402


class TestRouter(unittest.TestCase):
    def test_sensitive_always_local(self):
        # Even hard + sensitive stays local: privacy beats quality.
        dest, _ = route(Request("x", sensitive=True, hard_reasoning=True))
        self.assertEqual(dest, "local")

    def test_hard_reasoning_goes_cloud(self):
        dest, _ = route(Request("x", hard_reasoning=True))
        self.assertEqual(dest, "cloud")

    def test_long_context_goes_cloud(self):
        dest, _ = route(Request("x", long_context=True))
        self.assertEqual(dest, "cloud")

    def test_offline_goes_local(self):
        dest, _ = route(Request("x", offline=True, hard_reasoning=True))
        self.assertEqual(dest, "local")

    def test_routine_goes_local(self):
        dest, _ = route(Request("x"))
        self.assertEqual(dest, "local")

    def test_local_down_falls_back_to_cloud(self):
        dest, _ = route(Request("x", local_available=False))
        self.assertEqual(dest, "cloud")


if __name__ == "__main__":
    unittest.main()
