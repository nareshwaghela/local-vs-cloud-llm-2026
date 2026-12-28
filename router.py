#!/usr/bin/env python3
"""
Hybrid local/cloud router — the article's conclusion as runnable code.

Defer if neither destination is available and permitted.

Run the built-in examples:
    python3 router.py
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    task: str
    sensitive: bool = False        # regulated / private / confidential data
    hard_reasoning: bool = False   # multi-step reasoning, big code changes
    long_context: bool = False     # hundreds of thousands of tokens
    offline: bool = False          # no internet available
    local_available: bool = True   # local machine up and qualified for this task
    cloud_available: bool = True
    cloud_allowed: bool | None = None  # missing approval blocks cloud routing


def route(request: Request) -> tuple[str, str]:
    """Choose a destination. The caller handles deferred jobs."""
    allowed = request.cloud_allowed is True and not request.sensitive
    cloud_ready = allowed and request.cloud_available and not request.offline
    if cloud_ready and (request.hard_reasoning or request.long_context):
        return "cloud", "reasoning or context preference"
    if request.local_available:
        return "local", "local preferred or cloud unavailable by policy or status"
    if cloud_ready:
        return "cloud", "local unavailable, cloud approved"
    return "defer", "no approved destination is ready"


EXAMPLES = [
    Request("Summarise a patient discharge note", sensitive=True),
    Request("Classify 50,000 support tickets"),
    Request("Refactor a 40-file codebase", hard_reasoning=True, cloud_allowed=True),
    Request("Answer questions over a 300K-token contract", long_context=True, cloud_allowed=True),
    Request("Translate signs on a factory floor", offline=True),
    Request("Draft a marketing email", local_available=False, cloud_allowed=True),
    Request("Private note during maintenance", sensitive=True, local_available=False),
]


def main() -> None:
    print(f"{'Task':<46} {'Route':<7} Reason")
    print("-" * 92)
    for example in EXAMPLES:
        destination, reason = route(example)
        print(f"{example.task:<46} {destination:<7} {reason}")


if __name__ == "__main__":
    main()
