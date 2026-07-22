"""Pydantic models for model-independent production prompts."""

from pydantic import BaseModel, Field


class PositivePrompt(BaseModel):
    """Structured positive prompt data derived from production inputs."""

    character: str = ""
    environment: str = ""
    camera: str = ""
    emotion: str = ""
    style: str = "cinematic anime"


class NegativePrompt(BaseModel):
    """Configurable negative prompt terms."""

    quality: list[str] = Field(default_factory=list)


class Prompt(BaseModel):
    """One production prompt associated with one storyboard shot."""

    shot_id: str
    positive: PositivePrompt
    negative: NegativePrompt


class PromptCollection(BaseModel):
    """Complete prompt set for one storyboard chapter."""

    chapter_id: str
    prompts: list[Prompt] = Field(default_factory=list)


PromptSet = PromptCollection
