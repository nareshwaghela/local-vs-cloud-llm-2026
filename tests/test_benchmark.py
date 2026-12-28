import io
import os
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import benchmark as b


class TestBenchmark(unittest.TestCase):
    def cloud(self, model):
        data = {"choices": [{"message": {"content": "billing"}}],
                "usage": {"prompt_tokens": 1000, "completion_tokens": 10}}
        with patch.dict(os.environ, OPENAI_API_KEY="mock"), \
                patch.object(b, "_post_json", return_value=data):
            return b.run_cloud(model, "test", "https://example.invalid")

    def test_unpriced_models(self):
        for model in ("unknown", "gpt", "terra", "gpt-6.1-terra-extra", ""):
            result = self.cloud(model)
            self.assertIsNone(result.cost_usd)
            with redirect_stdout(io.StringIO()) as output:
                b.report([result])
            self.assertTrue(output.getvalue().splitlines()[2].endswith("N/A"))

    def test_exact_rate(self):
        self.assertAlmostEqual(self.cloud("gpt-6.1-terra").cost_usd, 0.00105)

    def test_explicit_zero(self):
        with redirect_stdout(io.StringIO()) as output:
            b.report([b.Result("free", 1, 3, 0.0)])
        self.assertTrue(output.getvalue().splitlines()[2].endswith("0.00000"))

    def test_local_counts(self):
        with patch.object(b, "_post_json", return_value={"eval_count": 10}):
            result = b.run_local("test", "prompt", "http://localhost")
        self.assertEqual(result.output_tokens, 10)
        self.assertIsNone(result.cost_usd)
