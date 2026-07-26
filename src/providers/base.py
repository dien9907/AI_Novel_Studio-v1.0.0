"""Provider protocol with no application-specific business logic."""

from __future__ import annotations

from typing import Protocol

from core.exceptions import ProviderError
from models.capability import AgentCapability

class AIProvider(Protocol):
    """Minimal communication contract consumed by agents."""

    def complete(self, prompt: str) -> str:
        """Return a text completion for a prompt."""
    capabilities: AgentCapability

    @property
    def name(self) -> str:
        """Stable provider identifier used by selection and health metrics."""
