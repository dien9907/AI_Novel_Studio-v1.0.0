"""Cinematic scene-splitting component."""

from __future__ import annotations

try:
    from ...models.story_analysis import (
        CharacterAnalysis,
        LocationAnalysis,
        SceneSuggestion,
    )
except ImportError:
    from models.story_analysis import (
        CharacterAnalysis,
        LocationAnalysis,
        SceneSuggestion,
    )
from .emotion_analyzer import EmotionAnalyzer


class SceneSplitter:
    """Split ordered chapter paragraphs into cinematic scene suggestions."""

    def __init__(self, emotion_analyzer: EmotionAnalyzer | None = None) -> None:
        """Create a scene splitter with an injectable emotion analyzer."""

        self._emotion_analyzer = emotion_analyzer or EmotionAnalyzer()

    def split(
        self,
        paragraphs: list[str],
        characters: list[CharacterAnalysis],
        locations: list[LocationAnalysis],
    ) -> list[SceneSuggestion]:
        """Create scene suggestions from chapter beats and extracted context."""

        selected = paragraphs[:3] or ["No narrative content is available."]
        names = [character.name for character in characters]
        location = locations[0].name
        return [
            SceneSuggestion(
                title=f"Scene {index}: Narrative beat",
                purpose="Advance the chapter's central story beat",
                participating_characters=names,
                location=location,
                emotion=self._emotion_analyzer.classify(paragraph),
            )
            for index, paragraph in enumerate(selected, start=1)
        ]
