#!/usr/bin/env python3
"""
Hybrid local/cloud router — the article's conclusion as runnable code.

Rule of thumb:
  sensitive data            -> local   (privacy first, no exceptions)
  hard reasoning / long ctx -> cloud   (frontier quality)
  offline / edge            -> local   (no alternative)
  everything else           -> local   (fixed cost, good enough)
  local machine down        -> cloud   (fallback, if data allows it)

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
    local_available: bool = True   # local machine up and not saturated


def route(request: Request) -> tuple[str, str]:
    """Return (destination, reason). Destination is 'local' or 'cloud'."""
    if request.sensitive:
        return "local", "sensitive data never leaves the building"
    if request.offline:
        return "local", "offline: cloud is unreachable"
    if request.hard_reasoning or request.long_context:
        return "cloud", "frontier quality / very long context"
    if not request.local_available:
        return "cloud", "local machine busy or down: cloud fallback"
    return "local", "routine task: fixed cost, good enough quality"


EXAMPLES = [
    Request("Summarise a patient discharge note", sensitive=True),
    Request("Classify 50,000 support tickets"),
    Request("Refactor a 40-file codebase", hard_reasoning=True),
    Request("Answer questions over a 300K-token contract", long_context=True),
    Request("Translate signs on a factory floor", offline=True),
    Request("Draft a marketing email", local_available=False),
]


def main() -> None:
    print(f"{'Task':<46} {'Route':<7} Reason")
    print("-" * 92)
    for example in EXAMPLES:
        destination, reason = route(example)
        print(f"{example.task:<46} {destination:<7} {reason}")


if __name__ == "__main__":
    main()
