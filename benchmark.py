#!/usr/bin/env python3
"""
Benchmark a local LLM (Ollama) against a cloud LLM (OpenAI-compatible API).

Measures what actually matters to users:
  - total latency (seconds, end to end)
  - output throughput (tokens/second)
  - estimated cost per request (N/A when unpriced)

Standard library only — no `pip install` needed.

Examples:
    # Local only (Ollama running on your machine)
    ollama pull llama3.1:8b
    python3 benchmark.py --mode local --local-model llama3.1:8b

    # Cloud only (key stays in your environment, never in code)
    export OPENAI_API_KEY="sk-..."
    python3 benchmark.py --mode cloud --cloud-model gpt-6.1-terra

    # Both, same prompt, 3 runs each
    python3 benchmark.py --mode both --runs 3

    # No setup at all: prints clearly-labelled SIMULATED example numbers
    python3 benchmark.py --mode demo
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

from cost_calculator import CLOUD_MODELS

PROMPT = (
    "Explain in about 200 words why the sky is blue, "
    "for a curious 12-year-old."
)


@dataclass
class Result:
    label: str
    latency_s: float
    output_tokens: int
    cost_usd: float | None  # None = unpriced or unmetered

    @property
    def tokens_per_second(self) -> float:
        return self.output_tokens / self.latency_s if self.latency_s else 0.0


def _post_json(url: str, payload: dict, headers: dict | None = None,
               timeout: int = 120) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", **(headers or {})},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode())


def estimate_tokens(text: str) -> int:
    """Rough fallback (~4 chars/token) when an API returns no usage data."""
    return max(1, len(text) // 4)


def run_local(model: str, prompt: str, host: str) -> Result:
    start = time.perf_counter()
    data = _post_json(
        f"{host}/api/generate",
        {"model": model, "prompt": prompt, "stream": False},
    )
    latency = time.perf_counter() - start
    # Ollama reports eval_count = generated tokens. Prefer real counts.
    tokens = data.get("eval_count") or estimate_tokens(data.get("response", ""))
    return Result(f"Local ({model})", latency, int(tokens), cost_usd=None)


def run_cloud(model: str, prompt: str, base_url: str) -> Result:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit(
            "OPENAI_API_KEY is not set. Run: export OPENAI_API_KEY='sk-...'"
        )
    start = time.perf_counter()
    data = _post_json(
        f"{base_url}/chat/completions",
        {"model": model,
         "messages": [{"role": "user", "content": prompt}]},
        headers={"Authorization": f"Bearer {api_key}"},
    )
    latency = time.perf_counter() - start
    usage = data.get("usage", {})
    text = data["choices"][0]["message"]["content"]
    input_tokens = usage.get("prompt_tokens") or estimate_tokens(prompt)
    output_tokens = usage.get("completion_tokens") or estimate_tokens(text)

    cost = None
    for known in CLOUD_MODELS:  # price it if we know this model's rates
        if model.casefold() == known.name.split(" (")[0].casefold().replace(" ", "-"):
            cost = known.cost_per_request(input_tokens, output_tokens)
            break
    return Result(f"Cloud ({model})", latency, int(output_tokens), cost)


def demo_results() -> list[Result]:
    """SIMULATED numbers for illustration only — not a measurement."""
    print("NOTE: demo mode — these are simulated example values, "
          "not a real benchmark.\n")
    return [
        Result("Local (llama3.1:8b, simulated)", 6.2, 280, None),
        Result("Cloud (simulated)", 4.1, 280, 0.0035),
    ]


def report(results: list[Result]) -> None:
    print(f"{'Option':<38} {'Latency':>9} {'Tok/s':>8} {'$/request':>11}")
    print("-" * 70)
    # Group repeated runs by label and show medians (first run includes
    # local model loading, so a median is fairer than a mean).
    labels = list(dict.fromkeys(r.label for r in results))
    for label in labels:
        runs = [r for r in results if r.label == label]
        latency = statistics.median(r.latency_s for r in runs)
        tps = statistics.median(r.tokens_per_second for r in runs)
        costs = [r.cost_usd for r in runs if r.cost_usd is not None]
        cost_str = f"{statistics.median(costs):.5f}" if costs else "N/A"
        print(f"{label:<38} {latency:>8.2f}s {tps:>8.1f} {cost_str:>11}")
    print("\nN/A means local cost is unmetered or no exact cloud rate is configured.")
    print("Costs use sample rates in cost_calculator.py. Verify before budgeting.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["local", "cloud", "both", "demo"],
                        default="demo")
    parser.add_argument("--local-model", default="llama3.1:8b")
    parser.add_argument("--cloud-model", default="gpt-6.1-terra")
    parser.add_argument("--ollama-host", default="http://localhost:11434")
    parser.add_argument("--cloud-base-url",
                        default="https://api.openai.com/v1")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--prompt", default=PROMPT)
    args = parser.parse_args()

    if args.runs < 1:
        parser.error("--runs must be positive")
    results: list[Result] = []
    try:
        if args.mode == "demo":
            results = demo_results()
        else:
            for _ in range(args.runs):
                if args.mode in ("local", "both"):
                    results.append(run_local(args.local_model, args.prompt,
                                             args.ollama_host))
                if args.mode in ("cloud", "both"):
                    results.append(run_cloud(args.cloud_model, args.prompt,
                                             args.cloud_base_url))
    except urllib.error.URLError as exc:
        raise SystemExit(
            f"Could not reach the model endpoint ({exc}). "
            "Is Ollama running? Try: ollama serve"
        ) from exc

    report(results)


if __name__ == "__main__":
    main()
