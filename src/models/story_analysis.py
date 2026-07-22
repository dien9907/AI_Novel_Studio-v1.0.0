"""Pydantic models for chapter analysis results."""

from pydantic import BaseModel, Field, field_validator


class ChapterInput(BaseModel):
    """Structured chapter input accepted by :class:`StoryAnalyzer`."""

    chapter_id: str = "chapter_001"
    title: str = "Untitled Chapter"
    paragraphs: list[str] = Field(default_factory=list)
    content: str = ""

    @field_validator("paragraphs", mode="before")
    @classmethod
    def normalize_paragraphs(cls, value: object) -> list[str]:
        """Normalize paragraph input into a list of non-empty strings."""

        if value is None:
            return []
        if isinstance(value, str):
            return [value]
        if isinstance(value, list):
            return [str(item) for item in value if str(item).strip()]
        raise TypeError("paragraphs must be a string or list of strings")

    def text_paragraphs(self) -> list[str]:
        """Return non-empty paragraphs, falling back to ``content``."""

        if self.paragraphs:
            return [paragraph.strip() for paragraph in self.paragraphs if paragraph.strip()]
        return [paragraph.strip() for paragraph in self.content.splitlines() if paragraph.strip()]


class CharacterAnalysis(BaseModel):
    """Analysis of one character appearing in a chapter."""

    name: str
    role: str
    importance: str
    first_appearance: bool


class LocationAnalysis(BaseModel):
    """A location identified in the chapter."""

    name: str


class ImportantEvent(BaseModel):
    """A plot event selected as relevant to cinematic adaptation."""

    title: str
    description: str


class EmotionalFlow(BaseModel):
    """The chapter's broad emotional progression."""

    beginning: str
    middle: str
    ending: str


class SceneSuggestion(BaseModel):
    """A proposed cinematic scene boundary and its narrative function."""

    title: str
    purpose: str
    participating_characters: list[str]
    location: str
    emotion: str


class StoryAnalysis(BaseModel):
    """Complete structured analysis output for one chapter."""

    chapter_id: str
    title: str
    summary: str
    characters: list[CharacterAnalysis]
    locations: list[LocationAnalysis]
    important_events: list[ImportantEvent]
    emotional_flow: EmotionalFlow
    story_purpose: list[str]
    scene_suggestions: list[SceneSuggestion]

