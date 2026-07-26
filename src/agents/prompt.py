"""Specialized agent for production prompt generation."""

from __future__ import annotations

from typing import Any

from models.agent import AgentContext
from models.character_memory import CharacterRecord
from models.prompt import PromptCollection
from models.storyboard import Storyboard
from services.agent_runner import JsonAgentRunner
from services.context_builder import ContextBuilder
from services.prompt_generator import ProductionPromptGenerator
from services.prompt_loader import PromptLoader


class PromptAgent:
    """Produce validated model-independent prompt collections."""

    def __init__(self, provider: Any | None = None, prompt_store: PromptLoader | None = None, fallback: ProductionPromptGenerator | None = None, max_attempts: int = 2) -> None:
        self.fallback = fallback or ProductionPromptGenerator()
        self.runner = JsonAgentRunner(
            provider, "prompt_generation", PromptCollection, prompt_store, max_attempts,
            rule_fallback=lambda context: self.fallback.generate(
                Storyboard.model_validate(context.chapter),
                [CharacterRecord.model_validate(item) for item in context.character_memory],
            ),
        ) if provider else None

    def run(self, context: AgentContext) -> PromptCollection:
        if self.runner:
            return self.runner.run(context)
        storyboard = Storyboard.model_validate(context.chapter)
        records = [CharacterRecord.model_validate(item) for item in context.character_memory]
        return self.fallback.generate(storyboard, records)

    def generate(self, storyboard: Storyboard, character_memory: Any = None, production_memory: Any = None, **context: Any) -> PromptCollection:
        return self.run(ContextBuilder.build(chapter=storyboard, character_memory=character_memory, production_memory=production_memory, **context))
