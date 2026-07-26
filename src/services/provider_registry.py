"""Configuration-driven provider construction and agent creation."""

from __future__ import annotations

from typing import Any, Callable

from core.exceptions import ProviderError
from core.runtime_config import RuntimeConfiguration
from providers import DeepSeekProvider, GeminiProvider, QwenProvider, RuleProvider
from services.agent_selection import AgentSelectionPolicy, AgentSelector


class ProviderRegistry:
    """Create only providers enabled by runtime configuration."""

    FACTORIES: dict[str, Callable[[], Any]] = {
        "gemini": GeminiProvider,
        "qwen": QwenProvider,
        "ollama": QwenProvider,
        "deepseek": DeepSeekProvider,
    }

    def __init__(self, configuration: RuntimeConfiguration, rule_handler: Callable[[str], str] | None = None) -> None:
        self.configuration = configuration
        self.rule_handler = rule_handler or (lambda prompt: "{}")
        self.providers = self._build()

    def _build(self) -> dict[str, Any]:
        providers: dict[str, Any] = {}
        for entry in self.configuration.provider_entries():
            provider_id = str(entry.get("id", ""))
            if provider_id == "rule":
                providers[provider_id] = RuleProvider(self.rule_handler, use_fallback=True)
            elif provider_id in self.FACTORIES:
                providers[provider_id] = self.FACTORIES[provider_id](**entry.get("options", {}))
        return providers

    def get(self, provider_id: str) -> Any:
        try:
            return self.providers[provider_id]
        except KeyError as error:
            raise ProviderError(f"Provider is not enabled: {provider_id}") from error

    def select(self, agent_name: str) -> Any:
        policy_name = self.configuration.agent_policies().get(agent_name, AgentSelectionPolicy.balanced)
        try:
            return AgentSelector().select(list(self.providers.values()), policy_name)
        except (ValueError, KeyError) as error:
            raise ProviderError(f"Unable to select a provider for agent '{agent_name}'") from error
