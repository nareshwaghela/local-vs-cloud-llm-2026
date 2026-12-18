#!/usr/bin/env python3
"""
Local LLM vs Cloud LLM — cost & break-even calculator (2026).

No third-party dependencies. Run:
    python3 cost_calculator.py
    python3 cost_calculator.py --requests 50000 --input-tokens 1000 --output-tokens 500

Cloud prices below are USD per 1M tokens, checked 18 Dec 2026 against
provider pricing pages (see article for sources). Prices change often —
update CLOUD_MODELS before quoting them anywhere.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class CloudModel:
    name: str
    input_per_1m: float   # USD per 1M input tokens
    output_per_1m: float  # USD per 1M output tokens

    def cost_per_request(self, input_tokens: int, output_tokens: int) -> float:
        return (
            input_tokens / 1_000_000 * self.input_per_1m
            + output_tokens / 1_000_000 * self.output_per_1m
        )


# Checked 18 Dec 2026. Verify before publishing — see README "Sources".
CLOUD_MODELS = [
    CloudModel("Claude Haiku 5.5 (prompt <=100K)", 0.10, 0.50),
    CloudModel("GPT-6.1 Terra", 1.00, 5.00),
    CloudModel("GPT-6.2 Sol", 2.00, 10.00),
    CloudModel("Claude Sonnet 5.5", 2.00, 10.00),
    CloudModel("Claude Opus 5.5", 4.00, 20.00),
]


@dataclass(frozen=True)
class LocalSetup:
    """A local machine, costed honestly: hardware + electricity."""

    name: str = "GPU PC (24 GB VRAM class)"
    hardware_usd: float = 1500.0
    lifespan_months: int = 36
    watts_under_load: float = 350.0
    hours_per_day: float = 8.0
    electricity_usd_per_kwh: float = 0.15

    @property
    def monthly_hardware_usd(self) -> float:
        return self.hardware_usd / self.lifespan_months

    @property
    def monthly_electricity_usd(self) -> float:
        kwh = self.watts_under_load / 1000 * self.hours_per_day * 30
        return kwh * self.electricity_usd_per_kwh

    @property
    def monthly_total_usd(self) -> float:
        return self.monthly_hardware_usd + self.monthly_electricity_usd

    def break_even_requests(self, cloud_cost_per_request: float) -> float:
        """Requests/month above which local is cheaper than this cloud model."""
        if cloud_cost_per_request <= 0:
            raise ValueError("cloud_cost_per_request must be positive")
        return self.monthly_total_usd / cloud_cost_per_request


def compare(requests: int, input_tokens: int, output_tokens: int,
            local: LocalSetup) -> None:
    print(f"Workload: {requests:,} requests/month, "
          f"{input_tokens:,} input + {output_tokens:,} output tokens each\n")

    print(f"{'Option':<38} {'$/request':>10} {'$/month':>10}")
    print("-" * 60)
    for model in CLOUD_MODELS:
        per_req = model.cost_per_request(input_tokens, output_tokens)
        print(f"{model.name:<38} {per_req:>10.5f} {per_req * requests:>10.2f}")

    print(f"{'Local: ' + local.name:<38} {'—':>10} "
          f"{local.monthly_total_usd:>10.2f}")
    print(f"  (hardware ${local.monthly_hardware_usd:.2f}/mo amortised over "
          f"{local.lifespan_months} mo + electricity "
          f"${local.monthly_electricity_usd:.2f}/mo)\n")

    print("Break-even vs local (requests/month above which local wins):")
    for model in CLOUD_MODELS:
        per_req = model.cost_per_request(input_tokens, output_tokens)
        print(f"  {model.name:<38} {local.break_even_requests(per_req):>12,.0f}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", type=int, default=10_000)
    parser.add_argument("--input-tokens", type=int, default=1_000)
    parser.add_argument("--output-tokens", type=int, default=500)
    parser.add_argument("--hardware-usd", type=float, default=1500.0)
    parser.add_argument("--electricity", type=float, default=0.15,
                        help="USD per kWh")
    args = parser.parse_args()

    local = LocalSetup(hardware_usd=args.hardware_usd,
                       electricity_usd_per_kwh=args.electricity)
    compare(args.requests, args.input_tokens, args.output_tokens, local)


if __name__ == "__main__":
    main()
