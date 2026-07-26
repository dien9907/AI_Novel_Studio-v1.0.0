"""Specialized requirement-satisfaction judge agent."""

from __future__ import annotations

from typing import Any

from core.exceptions import JudgeError
from models.agent import AgentContext
from models.judge import JudgeAssessment
from services.agent_runner import JsonAgentRunner
from services.context_builder import ContextBuilder
from services.prompt_loader import PromptLoader


class JudgeAgent:
    """Evaluate requirement satisfaction and continuity, not beauty."""

    def __init__(self, provider: Any | None = None, prompt_store: PromptLoader | None = None, max_attempts: int = 2) -> None:
        self.runner = JsonAgentRunner(
            provider, "judge", JudgeAssessment, prompt_store, max_attempts,
            rule_fallback=lambda context: JudgeAssessment(
                overall_score=1, character_score=1, scene_score=1, camera_score=1,
                emotion_score=1, continuity_score=1, technical_score=1,
                prompt_coverage_score=1, confidence=1,
            ),
        ) if provider else None

    def run(self, context: AgentContext) -> JudgeAssessment:
        try:
            if self.runner:
                return self.runner.run(context)
            return JudgeAssessment(
            overall_score=1, character_score=1, scene_score=1, camera_score=1,
            emotion_score=1, continuity_score=1, technical_score=1,
            prompt_coverage_score=1, confidence=1,
            )
        except Exception as error:
            raise JudgeError(f"Judge execution failed: {error}") from error

    def evaluate(self, *, rendered_image: Any, prompt: Any, storyboard: Any, character_memory: Any = None, scene_metadata: Any = None, previous_scene: Any = None) -> JudgeAssessment:
        return self.run(ContextBuilder.build(rendered_image=rendered_image, prompt=prompt, storyboard=storyboard, character_memory=character_memory, scene_metadata=scene_metadata, previous_scene=previous_scene))
