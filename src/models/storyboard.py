"""Pydantic models for deterministic storyboard planning."""

from typing import Literal

from pydantic import BaseModel, Field

ShotType = Literal[
    "establishing",
    "wide",
    "medium",
    "close_up",
    "over_shoulder",
    "point_of_view",
    "tracking",
    "insert",
]


class Shot(BaseModel):
    """One recommended camera shot in a storyboard scene."""

    shot_id: int
    type: ShotType
    purpose: str


class StoryboardScene(BaseModel):
    """A cinematic scene containing characters, emotion, and planned shots."""

    scene_id: str
    title: str
    purpose: str
    location: str
    characters: list[str] = Field(default_factory=list)
    emotion: str
    pacing: str = "moderate"
    shots: list[Shot] = Field(default_factory=list)


class Storyboard(BaseModel):
    """Complete storyboard for one analyzed chapter."""

    chapter_id: str
    scenes: list[StoryboardScene] = Field(default_factory=list)

