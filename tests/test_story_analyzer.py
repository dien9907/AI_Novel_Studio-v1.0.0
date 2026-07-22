"""Tests for the Task 002 Story Analyzer MVP."""

import json

from src.models.story_analysis import CharacterAnalysis, ChapterInput
from src.services.story_analyzer import StoryAnalyzer


def test_analyzer_returns_requested_analysis_fields() -> None:
    """A chapter becomes a complete Pydantic story analysis."""

    analysis = StoryAnalyzer().analyze(
        ChapterInput(
            chapter_id="chapter_001",
            title="The First Mystery",
            paragraphs=[
                "Lina woke in the village, confused by the strange silence.",
                "At the mountain, an attack caused pain and revealed a secret.",
                "Lina decided to continue with determination.",
            ],
        )
    )

    assert analysis.chapter_id == "chapter_001"
    assert len(analysis.summary.split(". ")) >= 3
    assert analysis.characters[0].name == "Lina"
    assert analysis.locations
    assert analysis.important_events
    assert analysis.emotional_flow.ending == "Determination"
    assert analysis.story_purpose
    assert analysis.scene_suggestions


def test_analyze_file_writes_json(tmp_path) -> None:
    """The file workflow writes valid story_analysis JSON without editing."""

    input_path = tmp_path / "chapter_001.json"
    output_path = tmp_path / "story_analysis.json"
    input_path.write_text(
        json.dumps({"chapter_id": "chapter_001", "title": "Opening", "paragraphs": ["A hero arrived."]}),
        encoding="utf-8",
    )

    StoryAnalyzer().analyze_file(input_path, output_path)
    payload = json.loads(output_path.read_text(encoding="utf-8"))

    assert payload["chapter_id"] == "chapter_001"
    assert "scene_suggestions" in payload


def test_story_analyzer_accepts_replaceable_extractors() -> None:
    """The orchestrator can replace an individual analysis component."""

    class StubCharacterExtractor:
        def extract(self, text: str) -> list[CharacterAnalysis]:
            return [
                CharacterAnalysis(
                    name="Injected Character",
                    role="protagonist",
                    importance="major",
                    first_appearance=False,
                )
            ]

    analysis = StoryAnalyzer(
        character_extractor=StubCharacterExtractor()
    ).analyze(ChapterInput(paragraphs=["A chapter paragraph."]))

    assert analysis.characters[0].name == "Injected Character"
    assert analysis.characters[0].first_appearance is False
