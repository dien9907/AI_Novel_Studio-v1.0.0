"""Shared contracts for AI agents, scene metadata, and quality control."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


VisualMode = Literal[
    "normal", "combat", "comedy", "romance", "flashback", "dream",
    "inner_monologue", "climax",
]


class SceneMetadata(BaseModel):
    """Scene-level visual direction independent from global art style."""

    scene_id: str
    visual_mode: VisualMode = "normal"
    camera_intensity: str = "moderate"
    motion: str = "subtle"
    lighting: str = "natural"
    contrast: str = "balanced"
    effects: list[str] = Field(default_factory=list)
    composition: str = "balanced composition"


class AgentContext(BaseModel):
    """Structured context passed to an agent instead of raw source files."""

    chapter: dict[str, Any] = Field(default_factory=dict)
    character_memory: list[dict[str, Any]] = Field(default_factory=list)
    previous_scene: dict[str, Any] | None = None
    previous_character_state: dict[str, Any] | None = None
    world_information: dict[str, Any] = Field(default_factory=dict)
    scene_metadata: dict[str, Any] | None = None
    storyboard: dict[str, Any] | None = None
    prompt: dict[str, Any] | None = None
    rendered_image: dict[str, Any] | str | None = None


class JudgeResult(BaseModel):
    """Requirement-satisfaction evaluation for a rendered scene."""

    overall_score: float = Field(ge=0, le=1)
    character_score: float = Field(ge=0, le=1)
    scene_score: float = Field(ge=0, le=1)
    camera_score: float = Field(ge=0, le=1)
    emotion_score: float = Field(ge=0, le=1)
    continuity_score: float = Field(ge=0, le=1)
    technical_score: float = Field(ge=0, le=1)
    prompt_coverage_score: float = Field(ge=0, le=1)
    issues: list[str] = Field(default_factory=list)
    decision: Literal["PASS", "RETRY_SEED", "REGENERATE_PROMPT", "MANUAL_REVIEW"]
