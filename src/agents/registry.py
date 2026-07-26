"""Configuration-driven construction of specialized agents."""

from __future__ import annotations

from typing import Any

from agents.judge import JudgeAgent
from agents.prompt import PromptAgent
from agents.story_analysis import StoryAnalysisAgent
from agents.storyboard import StoryboardAgent
from agents.visual_mode import VisualModeAgent
from core.runtime_config import RuntimeConfiguration
from services.prompt_loader import PromptLoader
from services.provider_registry import ProviderRegistry
from services.visual_mode_library import VisualModeLibrary


class AgentRegistry:
    """Create agents through provider selection and runtime configuration."""

    AGENTS = {
        "story_analysis": StoryAnalysisAgent,
        "storyboard": StoryboardAgent,
        "prompt_generation": PromptAgent,
        "visual_mode": VisualModeAgent,
        "judge": JudgeAgent,
    }

    def __init__(self, configuration: RuntimeConfiguration, providers: ProviderRegistry) -> None:
        self.configuration = configuration
        self.providers = providers
        self.prompt_loader = PromptLoader(
            configuration.prompt_directory(), configuration.prompt_versions()
        )

    def create(self, agent_name: str) -> Any:
        try:
            agent_type = self.AGENTS[agent_name]
        except KeyError as error:
            raise KeyError(f"Unknown agent: {agent_name}") from error
        provider = self.providers.select(agent_name)
        if agent_name == "visual_mode":
            return agent_type(
                provider=provider,
                prompt_store=self.prompt_loader,
                library=VisualModeLibrary(self.configuration.visual_mode_directory()),
            )
        return agent_type(provider=provider, prompt_store=self.prompt_loader)
