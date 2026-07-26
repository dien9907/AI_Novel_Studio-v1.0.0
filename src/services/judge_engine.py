"""Deterministic decision engine separated from Judge Agent scoring."""

from __future__ import annotations

from dataclasses import dataclass

from models.agent import JudgeResult
from models.judge import JudgeAssessment


@dataclass(frozen=True)
class JudgeThresholds:
    pass_score: float = 0.90
    retry_seed_score: float = 0.80
    regenerate_prompt_score: float = 0.60


class JudgeDecisionEngine:
    def __init__(self, thresholds: JudgeThresholds | None = None) -> None:
        self.thresholds = thresholds or JudgeThresholds()

    def decide(self, result: JudgeResult | JudgeAssessment) -> str:
        score = result.overall_score
        if score >= self.thresholds.pass_score:
            return "PASS"
        if score >= self.thresholds.retry_seed_score:
            return "RETRY_SEED"
        if score >= self.thresholds.regenerate_prompt_score:
            return "REGENERATE_PROMPT"
        return "MANUAL_REVIEW"
