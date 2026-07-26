"""Judge agent assessment contract without pipeline decision ownership."""

from __future__ import annotations

from pydantic import BaseModel, Field


class JudgeAssessment(BaseModel):
    overall_score: float = Field(ge=0, le=1)
    character_score: float = Field(ge=0, le=1)
    scene_score: float = Field(ge=0, le=1)
    camera_score: float = Field(ge=0, le=1)
    emotion_score: float = Field(ge=0, le=1)
    continuity_score: float = Field(ge=0, le=1)
    technical_score: float = Field(ge=0, le=1)
    prompt_coverage_score: float = Field(ge=0, le=1)
    confidence: float = Field(default=1, ge=0, le=1)
    issues: list[str] = Field(default_factory=list)

    @property
    def decision(self) -> str:
        """Legacy read-only view; runtime decisions belong to the engine."""

        return "PASS" if self.overall_score >= 0.9 else "MANUAL_REVIEW"
