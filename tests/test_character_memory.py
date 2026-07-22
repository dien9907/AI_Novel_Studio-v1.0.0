"""Tests for the Task 003 Character Memory MVP."""

import json
from pathlib import Path

from src.models.story_analysis import (
    CharacterAnalysis,
    EmotionalFlow,
    StoryAnalysis,
)
from src.services.character_memory import CharacterMemory
from src.utils.normalization import normalize_name


def make_analysis(
    chapter_id: str,
    name: str,
    *,
    role: str = "protagonist",
    importance: str = "major",
    first_appearance: bool = True,
) -> StoryAnalysis:
    """Build the smallest valid story analysis for memory tests."""

    return StoryAnalysis(
        chapter_id=chapter_id,
        title="Test chapter",
        summary="A test chapter advances the story.",
        characters=[
            CharacterAnalysis(
                name=name,
                role=role,
                importance=importance,
                first_appearance=first_appearance,
            )
        ],
        locations=[],
        important_events=[],
        emotional_flow=EmotionalFlow(
            beginning="Calm", middle="Tension", ending="Hope"
        ),
        story_purpose=["Character development"],
        scene_suggestions=[],
    )


def test_empty_database_loads(tmp_path: Path) -> None:
    """A missing database starts empty."""

    memory = CharacterMemory(tmp_path / "characters.json")

    assert memory.load() == []


def test_add_first_character_and_persist(tmp_path: Path) -> None:
    """The first character is created and saved as JSON."""

    path = tmp_path / "characters.json"
    memory = CharacterMemory(path)
    memory.update(make_analysis("chapter_001", "Lạc Nam"))

    assert path.exists()
    assert memory.find("Lạc Nam").id == "lac_nam"
    assert json.loads(path.read_text(encoding="utf-8"))[0]["last_seen"] == "chapter_001"


def test_name_normalization_matches_accents_and_case() -> None:
    """Equivalent accented and unaccented names normalize identically."""

    assert normalize_name("Lạc Nam") == normalize_name("LẠC NAM")
    assert normalize_name("Lạc Nam") == normalize_name("lac nam")


def test_update_preserves_first_appearance_and_updates_last_seen(tmp_path: Path) -> None:
    """Existing identity history is preserved while the latest chapter changes."""

    memory = CharacterMemory(tmp_path / "characters.json")
    memory.update(make_analysis("chapter_001", "Lạc Nam", first_appearance=True))
    memory.update(
        make_analysis(
            "chapter_002",
            "lac nam",
            role="supporting character",
            importance="supporting",
            first_appearance=False,
        )
    )

    character = memory.find("LẠC NAM")
    assert character is not None
    assert len(memory.load()) == 1
    assert character.id == "lac_nam"
    assert character.first_appearance is True
    assert character.last_seen == "chapter_002"
    assert character.role == "supporting character"
    assert character.importance == "supporting"

