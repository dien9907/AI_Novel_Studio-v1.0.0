"""Pydantic models for persistent character memory."""

from pydantic import BaseModel, Field


class CharacterAppearance(BaseModel):
    """Optional appearance details retained for a character."""

    hair: str | None = None
    eyes: str | None = None
    clothes: str | None = None
    age: str | int | None = None
    height: str | None = None


class CharacterRecord(BaseModel):
    """Persistent character record maintained across analyzed chapters."""

    id: str
    name: str
    aliases: list[str] = Field(default_factory=list)
    role: str
    importance: str
    first_appearance: bool
    last_seen: str
    appearance: CharacterAppearance | None = None
    personality: list[str] = Field(default_factory=list)
    relationships: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)

