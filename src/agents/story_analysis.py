"""Specialized agent for story analysis."""

from __future__ import annotations

from typing import Any

from models.agent import AgentContext
from models.story_analysis import ChapterInput, StoryAnalysis
from services.agent_runner import JsonAgentRunner
from services.context_builder import ContextBuilder
from services.prompt_loader import PromptLoader
from services.story_analyzer import StoryAnalyzer


class StoryAnalysisAgent:
    """Produce validated ``StoryAnalysis`` output from structured context."""

    def __init__(self, provider: Any | None = None, prompt_store: PromptLoader | None = None, fallback: StoryAnalyzer | None = None, max_attempts: int = 2) -> None:
        self.fallback = fallback or StoryAnalyzer()
        self.runner = JsonAgentRunner(
            provider, "story_analysis", StoryAnalysis, prompt_store, max_attempts,
            rule_fallback=lambda context: self.fallback.analyze(ChapterInput.model_validate(context.chapter)),
        ) if provider else None

    def run(self, context: AgentContext) -> StoryAnalysis:
        if self.runner:
            return self.runner.run(context)
        return self.fallback.analyze(ChapterInput.model_validate(context.chapter))

    def analyze(self, chapter: ChapterInput, **context: Any) -> StoryAnalysis:
        return self.run(ContextBuilder.build(chapter=chapter, **context))
