"""Persistent deterministic production memory records."""

from pydantic import BaseModel, Field


class ProductionMemoryState(BaseModel):
    judge_failures: list[dict] = Field(default_factory=list)
    successful_prompts: list[dict] = Field(default_factory=list)
    renderer_history: list[str] = Field(default_factory=list)
    retry_history: list[dict] = Field(default_factory=list)
    visual_mode_history: list[dict] = Field(default_factory=list)
    character_drift_history: list[dict] = Field(default_factory=list)
