"""Model providers. Each returns a Completion with text, token usage and latency."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Completion:
    text: str
    input_tokens: int
    output_tokens: int
    latency_s: float
    stop_reason: str = "end_turn"


class Provider(Protocol):
    def complete(self, model: str, system: str, user: str) -> Completion: ...


class AnthropicProvider:
    """Calls Claude through the official Anthropic Python SDK.

    Credentials: run `ant auth login`, or set ANTHROPIC_API_KEY.
    Server-side refusal fallbacks are deliberately NOT enabled here: in an eval,
    a different model silently answering would corrupt the comparison. Refusals are
    recorded as their own outcome instead.
    """

    def __init__(self, max_tokens: int = 4096):
        import anthropic  # imported lazily so tests run without the SDK configured

        self.client = anthropic.Anthropic()
        self.max_tokens = max_tokens

    def complete(self, model: str, system: str, user: str) -> Completion:
        start = time.perf_counter()
        response = self.client.messages.create(
            model=model,
            max_tokens=self.max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        latency = time.perf_counter() - start
        if response.stop_reason == "refusal":
            text = ""
        else:
            text = "".join(b.text for b in response.content if b.type == "text")
        return Completion(
            text=text,
            input_tokens=response.usage.input_tokens,
            output_tokens=response.usage.output_tokens,
            latency_s=latency,
            stop_reason=response.stop_reason or "",
        )


class MockProvider:
    """Deterministic offline provider for tests and CI. Answers from a lookup table."""

    def __init__(self, answers: dict[str, str] | None = None, default: str = ""):
        self.answers = answers or {}
        self.default = default

    def complete(self, model: str, system: str, user: str) -> Completion:
        text = next((a for key, a in self.answers.items() if key in user), self.default)
        return Completion(
            text=text,
            input_tokens=len((system + user).split()),
            output_tokens=len(text.split()),
            latency_s=0.001,
        )
