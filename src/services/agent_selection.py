"""Capability-aware provider selection policies."""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from models.capability import AgentCapability, ProviderHealth


class AgentSelectionPolicy(StrEnum):
    quality_first = "quality_first"
    speed_first = "speed_first"
    local_first = "local_first"
    cloud_first = "cloud_first"
    balanced = "balanced"


class AgentSelector:
    """Select providers from declared capabilities and health only."""

    def select(self, providers: list[Any], policy: AgentSelectionPolicy | str = AgentSelectionPolicy.balanced) -> Any:
        if not providers:
            raise ValueError("No providers are available")
        policy = AgentSelectionPolicy(policy)
        healthy = [provider for provider in providers if getattr(provider, "health", ProviderHealth()).availability]
        candidates = healthy or providers
        return max(candidates, key=lambda provider: self._score(provider, policy))

    @staticmethod
    def _score(provider: Any, policy: AgentSelectionPolicy) -> float:
        capability: AgentCapability = provider.capabilities
        local = 1.0 if capability.supports_local_execution else 0.0
        cloud = 1.0 - local
        speed = 1.0 / (1.0 + capability.estimated_latency)
        quality = capability.estimated_quality
        cost = 1.0 / (1.0 + capability.estimated_cost)
        return {
            AgentSelectionPolicy.quality_first: quality * 4 + speed + cost,
            AgentSelectionPolicy.speed_first: speed * 4 + quality + cost,
            AgentSelectionPolicy.local_first: local * 4 + quality + speed,
            AgentSelectionPolicy.cloud_first: cloud * 4 + quality + speed,
            AgentSelectionPolicy.balanced: quality + speed + cost + local,
        }[policy]
