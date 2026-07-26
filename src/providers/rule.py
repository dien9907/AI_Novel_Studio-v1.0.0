"""Deterministic provider used as the free, backward-compatible fallback."""

from __future__ import annotations

from collections.abc import Callable

from models.capability import AgentCapability, ProviderHealth


class RuleProvider:
    """Adapt a deterministic callable to the provider interface."""

    name = "rule"

    def __init__(self, handler: Callable[[str], str], use_fallback: bool = False) -> None:
        self.handler = handler
        self.use_fallback = use_fallback
        self.capabilities = AgentCapability(
            supports_json_mode=True, supports_long_context=True,
            supports_local_execution=True, max_context_tokens=100000,
            estimated_latency=0.01, estimated_quality=0.4,
        )
        self.health = ProviderHealth()

    def complete(self, prompt: str) -> str:
        return self.handler(prompt)
