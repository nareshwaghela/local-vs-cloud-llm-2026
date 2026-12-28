"""Run with: python3 -m unittest discover -s tests -v"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cost_calculator import CloudModel, LocalSetup  # noqa: E402


class TestCloudModel(unittest.TestCase):
    def test_cost_per_request(self):
        model = CloudModel("Example", input_per_1m=2.00, output_per_1m=10.00)
        # 1,000 input + 500 output = $0.002 + $0.005 = $0.007
        self.assertAlmostEqual(model.cost_per_request(1000, 500), 0.007)

    def test_zero_tokens_cost_nothing(self):
        model = CloudModel("Example", 2.00, 10.00)
        self.assertEqual(model.cost_per_request(0, 0), 0.0)


class TestLocalSetup(unittest.TestCase):
    def test_monthly_total(self):
        local = LocalSetup(hardware_usd=1500, lifespan_months=36,
                           watts_under_load=350, hours_per_day=8,
                           electricity_usd_per_kwh=0.15)
        # $41.67 hardware + $12.60 electricity = $54.27
        self.assertAlmostEqual(local.monthly_total_usd, 54.27, places=2)

    def test_break_even(self):
        local = LocalSetup()
        # $54.27 / $0.007 per request ≈ 7,753 requests/month
        self.assertAlmostEqual(local.break_even_requests(0.007), 7753, delta=1)

    def test_first_cheaper_request(self):
        import io
        from contextlib import redirect_stdout
        from cost_calculator import compare
        with redirect_stdout(io.StringIO()) as output:
            compare(100000, 1000, 500, LocalSetup())
        self.assertIn("7,753", output.getvalue())

    def test_break_even_rejects_zero(self):
        with self.assertRaises(ValueError):
            LocalSetup().break_even_requests(0)


if __name__ == "__main__":
    unittest.main()
