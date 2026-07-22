"""Tests for the Task 004 Storyboard Planner MVP."""

import json
from pathlib import Path

from src.models.character_memory import CharacterRecord
from src.models.story_analysis import (
    CharacterAnalysis,
    EmotionalFlow,
    SceneSuggestion,
    StoryAnalysis,
)
from src.services.character_memory import CharacterMemory
from src.services.storyboard_planner import StoryboardPlanner


def make_analysis(
    scenes: list[SceneSuggestion],
    character_names: list[str] | None = None,
) -> StoryAnalysis:
    """Build a valid story analysis for storyboard tests."""

    character_names = character_names or ["Lạc Nam"]
    characters = [
        CharacterAnalysis(
            name=name,
            role="protagonist" if index == 0 else "supporting character",
            importance="major" if index == 0 else "supporting",
            first_appearance=index == 0,
        )
        for index, name in enumerate(character_names)
    ]
    return StoryAnalysis(
        chapter_id="001",
        title="Storyboard chapter",
        summary="A protagonist faces a new situation.",
        characters=characters,
        locations=[],
        important_events=[],
        emotional_flow=EmotionalFlow(
            beginning="Confusion", middle="Fear", ending="Determination"
        ),
        story_purpose=["Introduce protagonist"],
        scene_suggestions=scenes,
    )


def character_memory() -> list[CharacterRecord]:
    """Return character memory used by planner tests."""

    return [
        CharacterRecord(
            id="lac_nam",
            name="Lạc Nam",
            aliases=[],
            role="protagonist",
            importance="major",
            first_appearance=True,
            last_seen="001",
        )
    ]


def test_empty_analysis_creates_empty_storyboard(tmp_path: Path) -> None:
    """An analysis with no scene suggestions remains valid and empty."""

    storyboard = StoryboardPlanner(tmp_path / "storyboard.json").plan(
        make_analysis([]), character_memory()
    )

    assert storyboard.chapter_id == "001"
    assert storyboard.scenes == []


def test_single_scene_preserves_fields_and_character_id() -> None:
    """A single scene preserves its title, purpose, location, and ID."""

    analysis = make_analysis(
        [
            SceneSuggestion(
                title="Lạc Nam wakes up",
                purpose="Introduce protagonist",
                participating_characters=["LẠC NAM"],
                location="Bedroom",
                emotion="Confusion",
            )
        ]
    )

    storyboard = StoryboardPlanner().plan(analysis, character_memory())
    scene = storyboard.scenes[0]

    assert scene.scene_id == "001-01"
    assert scene.title == "Lạc Nam wakes up"
    assert scene.purpose == "Introduce protagonist"
    assert scene.location == "Bedroom"
    assert scene.characters == ["lac_nam"]


def test_introduction_shot_sequence_is_exact() -> None:
    """An introduction uses establishing, wide, medium, and close-up shots."""

    analysis = make_analysis(
        [
            SceneSuggestion(
                title="Opening",
                purpose="Introduce protagonist",
                participating_characters=["Lạc Nam"],
                location="Bedroom",
                emotion="Confusion",
            )
        ]
    )

    storyboard = StoryboardPlanner().plan(analysis, character_memory())

    assert [shot.type for shot in storyboard.scenes[0].shots] == [
        "establishing",
        "wide",
        "medium",
        "close_up",
    ]


def test_multiple_scenes_and_fear_rule() -> None:
    """Multiple suggestions become ordered scenes with fear camera language."""

    storyboard = StoryboardPlanner().plan(
        make_analysis(
            [
                SceneSuggestion(
                    title="Arrival",
                    purpose="World building",
                    participating_characters=["Lạc Nam"],
                    location="Village",
                    emotion="Calm",
                ),
                SceneSuggestion(
                    title="The threat",
                    purpose="Conflict escalation",
                    participating_characters=["Lạc Nam"],
                    location="Mountain",
                    emotion="Fear",
                ),
            ]
        ),
        character_memory(),
    )

    assert [scene.scene_id for scene in storyboard.scenes] == ["001-01", "001-02"]
    assert storyboard.scenes[1].location == "Mountain"
    assert [shot.type for shot in storyboard.scenes[1].shots] == [
        "close_up",
        "point_of_view",
    ]


def test_three_scene_order_is_preserved() -> None:
    """Three scene suggestions become three storyboard scenes in order."""

    scenes = [
        SceneSuggestion(
            title="First", purpose="Opening", participating_characters=[], location="A", emotion="Calm"
        ),
        SceneSuggestion(
            title="Second", purpose="Development", participating_characters=[], location="B", emotion="Tension"
        ),
        SceneSuggestion(
            title="Third", purpose="Ending", participating_characters=[], location="C", emotion="Hope"
        ),
    ]

    storyboard = StoryboardPlanner().plan(make_analysis(scenes), character_memory())

    assert len(storyboard.scenes) == 3
    assert [scene.title for scene in storyboard.scenes] == ["First", "Second", "Third"]


def test_character_memory_ids_are_preserved(tmp_path: Path) -> None:
    """The planner uses persistent IDs rather than display names."""

    memory = CharacterMemory(tmp_path / "characters.json")
    memory.update(make_analysis([], ["Lạc Nam", "Tiểu Vũ"]))
    analysis = make_analysis(
        [
            SceneSuggestion(
                title="Together",
                purpose="Character development",
                participating_characters=["LẠC NAM", "tieu vu"],
                location="Courtyard",
                emotion="Calm",
            )
        ],
        ["Lạc Nam", "Tiểu Vũ"],
    )

    storyboard = StoryboardPlanner().plan(analysis, memory)

    assert storyboard.scenes[0].characters == ["lac_nam", "tieu_vu"]


def test_fear_scene_has_close_up_or_point_of_view() -> None:
    """Fear scenes include at least one close-up or point-of-view shot."""

    storyboard = StoryboardPlanner().plan(
        make_analysis(
            [
                SceneSuggestion(
                    title="Threat",
                    purpose="Conflict escalation",
                    participating_characters=["Lạc Nam"],
                    location="Mountain",
                    emotion="Fear",
                )
            ]
        ),
        character_memory(),
    )
    shot_types = {shot.type for shot in storyboard.scenes[0].shots}

    assert shot_types.intersection({"close_up", "point_of_view"})


def test_save_load_and_file_inputs(tmp_path: Path) -> None:
    """The planner serializes and reloads the storyboard from JSON files."""

    analysis_path = tmp_path / "story_analysis.json"
    characters_path = tmp_path / "characters.json"
    storyboard_path = tmp_path / "storyboard.json"
    analysis = make_analysis(
        [
            SceneSuggestion(
                title="Opening",
                purpose="Introduce protagonist",
                participating_characters=["Lạc Nam"],
                location="Bedroom",
                emotion="Confusion",
            )
        ]
    )
    analysis_path.write_text(analysis.model_dump_json(), encoding="utf-8")
    characters_path.write_text(
        json.dumps([record.model_dump(mode="json") for record in character_memory()], ensure_ascii=False),
        encoding="utf-8",
    )

    planner = StoryboardPlanner(storyboard_path)
    planner.plan_files(analysis_path, characters_path)
    planner.save()
    loaded = StoryboardPlanner(storyboard_path).load()

    assert loaded.model_dump() == json.loads(
        storyboard_path.read_text(encoding="utf-8")
    )
    assert loaded.scenes[0].characters == ["lac_nam"]


def test_storyboard_json_round_trip() -> None:
    """Pydantic JSON serialization and validation preserve the object."""

    storyboard = StoryboardPlanner().plan(
        make_analysis(
            [
                SceneSuggestion(
                    title="Opening",
                    purpose="Introduce protagonist",
                    participating_characters=["Lạc Nam"],
                    location="Bedroom",
                    emotion="Confusion",
                )
            ]
        ),
        character_memory(),
    )

    restored = type(storyboard).model_validate_json(storyboard.model_dump_json())

    assert restored == storyboard


def test_pipeline_works_with_analysis_and_character_memory_only(tmp_path: Path) -> None:
    """Planning needs no StoryAnalyzer or Prompt Generator dependency."""

    memory = CharacterMemory(tmp_path / "characters.json")
    analysis = make_analysis(
        [
            SceneSuggestion(
                title="Independent",
                purpose="Character development",
                participating_characters=["Lạc Nam"],
                location="Room",
                emotion="Hope",
            )
        ]
    )
    memory.update(analysis)

    storyboard = StoryboardPlanner(tmp_path / "storyboard.json").plan(analysis, memory)

    assert len(storyboard.scenes) == 1
    assert storyboard.scenes[0].characters == ["lac_nam"]
