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
        dest, _ = route(Request("x", hard_reasoning=True, cloud_allowed=True))
        self.assertEqual(dest, "cloud")

    def test_long_context_goes_cloud(self):
        dest, _ = route(Request("x", long_context=True, cloud_allowed=True))
        self.assertEqual(dest, "cloud")

    def test_offline_goes_local(self):
        dest, _ = route(Request("x", offline=True, hard_reasoning=True))
        self.assertEqual(dest, "local")

    def test_routine_goes_local(self):
        dest, _ = route(Request("x"))
        self.assertEqual(dest, "local")

    def test_local_down_falls_back_to_cloud(self):
        dest, _ = route(Request("x", local_available=False, cloud_allowed=True))
        self.assertEqual(dest, "cloud")

    def test_sensitive_outage(self):
        request = Request("private", sensitive=True, local_available=False,
                          hard_reasoning=True, cloud_allowed=True)
        self.assertEqual(route(request)[0], "defer")

    def test_all_policy_and_availability_combinations(self):
        from itertools import product
        for flags in product((False, True), repeat=6):
            private, offline, local, cloud, hard, long = flags
            for approved in (True, False, None):
                with self.subTest(flags=flags, approved=approved):
                    request = Request("case", private, hard, long, offline,
                                      local, cloud, approved)
                    use_cloud = approved and cloud and not (private or offline)
                    expected = "local" if local else "defer"
                    if use_cloud and (hard or long or not local):
                        expected = "cloud"
                    self.assertEqual(route(request)[0], expected)

    def test_missing_policy(self):
        self.assertEqual(route(Request("x", local_available=False))[0], "defer")


if __name__ == "__main__":
    unittest.main()
