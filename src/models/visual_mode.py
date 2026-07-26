"""Data-driven scene visual mode presets."""

from pydantic import BaseModel, Field


class VisualModePreset(BaseModel):
    name: str
    camera_intensity: str = "moderate"
    motion: str = "subtle"
    lighting: str = "natural"
    contrast: str = "balanced"
    effects: list[str] = Field(default_factory=list)
    composition_hints: list[str] = Field(default_factory=list)
