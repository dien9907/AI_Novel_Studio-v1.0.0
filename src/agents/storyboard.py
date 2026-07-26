"""Specialized agent for storyboard planning."""

from __future__ import annotations

from typing import Any

from models.agent import AgentContext
from models.character_memory import CharacterRecord
from models.story_analysis import StoryAnalysis
from models.storyboard import Storyboard
from services.agent_runner import JsonAgentRunner
from services.context_builder import ContextBuilder
from services.prompt_loader import PromptLoader
from services.storyboard_planner import StoryboardPlanner


class StoryboardAgent:
    """Produce validated storyboard output from analysis context."""

    def __init__(self, provider: Any | None = None, prompt_store: PromptLoader | None = None, fallback: StoryboardPlanner | None = None, max_attempts: int = 2) -> None:
        self.fallback = fallback or StoryboardPlanner()
        self.runner = JsonAgentRunner(
            provider, "storyboard", Storyboard, prompt_store, max_attempts,
            rule_fallback=lambda context: self.fallback.plan(
                StoryAnalysis.model_validate(context.chapter),
                [CharacterRecord.model_validate(item) for item in context.character_memory],
            ),
        ) if provider else None

    def run(self, context: AgentContext) -> Storyboard:
        if self.runner:
            return self.runner.run(context)
        analysis = StoryAnalysis.model_validate(context.chapter)
        records = [CharacterRecord.model_validate(item) for item in context.character_memory]
        return self.fallback.plan(analysis, records)

    def plan(self, analysis: StoryAnalysis, character_memory: Any = None, **context: Any) -> Storyboard:
        return self.run(ContextBuilder.build(chapter=analysis, character_memory=character_memory, **context))
