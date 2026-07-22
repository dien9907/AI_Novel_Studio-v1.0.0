"""Tests for the Task 005 Production Prompt Generator MVP."""

import json
from pathlib import Path

from src.models.character_memory import CharacterAppearance, CharacterRecord
from src.models.prompt import (
    NegativePrompt,
    PositivePrompt,
    Prompt,
    PromptCollection,
)
from src.models.storyboard import Shot, Storyboard, StoryboardScene
from src.services.prompt_generator import ProductionPromptGenerator


def character_memory() -> list[CharacterRecord]:
    """Return deterministic character records for prompt tests."""

    return [
        CharacterRecord(
            id="lac_nam",
            name="Lạc Nam",
            aliases=[],
            role="protagonist",
            importance="major",
            first_appearance=True,
            last_seen="001",
            appearance=CharacterAppearance(hair="black", eyes="blue", age=16),
            personality=["quiet"],
            relationships=[],
            notes=["wears a blue robe"],
        )
    ]


def storyboard_with_scenes(scenes: list[StoryboardScene]) -> Storyboard:
    """Build a storyboard fixture."""

    return Storyboard(chapter_id="001", scenes=scenes)


def scene_with_shots(
    shots: list[Shot],
    *,
    characters: list[str] | None = None,
    location: str = "Bedroom",
    emotion: str = "Confusion",
) -> StoryboardScene:
    """Build a storyboard scene fixture."""

    return StoryboardScene(
        scene_id="001-01",
        title="Lạc Nam wakes up",
        purpose="Introduce protagonist",
        location=location,
        characters=characters or ["lac_nam"],
        emotion=emotion,
        shots=shots,
    )


def test_empty_storyboard_generates_empty_prompt_set() -> None:
    """An empty storyboard produces no prompts and does not raise."""

    prompt_set = ProductionPromptGenerator().generate(
        storyboard_with_scenes([]), character_memory()
    )

    assert prompt_set.chapter_id == "001"
    assert prompt_set.prompts == []


def test_one_shot_combines_storyboard_and_character_memory() -> None:
    """A prompt uses only stored character and storyboard information."""

    storyboard = storyboard_with_scenes(
        [
            scene_with_shots(
                [Shot(shot_id=1, type="wide", purpose="Establish environment")]
            )
        ]
    )

    prompt_set = ProductionPromptGenerator().generate(storyboard, character_memory())
    prompt = prompt_set.prompts[0]

    assert prompt.shot_id == "001-01-001"
    assert "name: Lạc Nam" in prompt.positive.character
    assert "hair: black" in prompt.positive.character
    assert prompt.positive.environment == "Bedroom"
    assert prompt.positive.camera == "wide shot"
    assert prompt.positive.emotion == "Confusion"
    assert prompt.positive.style == "cinematic anime"
    assert prompt.negative.quality == [
        "low quality",
        "blurry",
        "bad anatomy",
        "extra fingers",
        "duplicate",
        "watermark",
        "text",
    ]


def test_multiple_shots_generate_one_prompt_per_shot() -> None:
    """Every storyboard shot receives one ordered production prompt."""

    storyboard = storyboard_with_scenes(
        [
            scene_with_shots(
                [
                    Shot(shot_id=1, type="establishing", purpose="Open"),
                    Shot(shot_id=2, type="close_up", purpose="Show emotion"),
                ]
            ),
            StoryboardScene(
                scene_id="001-02",
                title="Threat",
                purpose="Conflict escalation",
                location="Mountain",
                characters=["lac_nam"],
                emotion="Fear",
                shots=[Shot(shot_id=1, type="point_of_view", purpose="Threat view")],
            ),
        ]
    )

    prompts = ProductionPromptGenerator().generate(storyboard, character_memory()).prompts

    assert len(prompts) == 3
    assert [prompt.shot_id for prompt in prompts] == [
        "001-01-001",
        "001-01-002",
        "001-02-001",
    ]
    assert prompts[2].positive.camera == "POV shot"
    assert prompts[2].positive.environment == "Mountain"
    assert prompts[2].positive.emotion == "Fear"


def test_missing_character_produces_empty_character_field() -> None:
    """An unknown storyboard character ID is not hallucinated."""

    storyboard = storyboard_with_scenes(
        [
            scene_with_shots(
                [Shot(shot_id=1, type="medium", purpose="Action")],
                characters=["unknown_id"],
            )
        ]
    )

    prompt = ProductionPromptGenerator().generate(storyboard, character_memory()).prompts[0]

    assert prompt.positive.character == ""


def test_custom_style_and_negative_quality_are_configurable() -> None:
    """Prompt defaults can be replaced without changing source data."""

    storyboard = storyboard_with_scenes(
        [scene_with_shots([Shot(shot_id=1, type="insert", purpose="Detail")])]
    )
    generator = ProductionPromptGenerator(
        style="watercolor",
        negative_quality=["custom negative"],
    )

    prompt = generator.generate(storyboard, character_memory()).prompts[0]

    assert prompt.positive.style == "watercolor"
    assert prompt.negative.quality == ["custom negative"]
    assert prompt.positive.camera == "insert shot"


def test_save_load_and_serialization_round_trip(tmp_path: Path) -> None:
    """Prompt sets can be saved, loaded, and validated from JSON."""

    path = tmp_path / "prompts.json"
    storyboard = storyboard_with_scenes(
        [scene_with_shots([Shot(shot_id=1, type="tracking", purpose="Follow")])]
    )
    generator = ProductionPromptGenerator(path)
    generated = generator.generate(storyboard, character_memory())
    generator.save()
    loaded = ProductionPromptGenerator(path).load()
    restored = PromptCollection.model_validate_json(generated.model_dump_json())

    assert path.exists()
    assert loaded == generated
    assert restored == generated
    assert json.loads(path.read_text(encoding="utf-8"))["prompts"][0]["shot_id"] == "001-01-001"


def test_default_save_path_is_data_prompts_json(
    tmp_path: Path, monkeypatch
) -> None:
    """The default storage path is ``data/prompts.json``."""

    monkeypatch.chdir(tmp_path)
    storyboard = storyboard_with_scenes(
        [scene_with_shots([Shot(shot_id=1, type="wide", purpose="Test")])]
    )

    generator = ProductionPromptGenerator()
    generator.generate(storyboard, [])
    generator.save()

    assert (tmp_path / "data" / "prompts.json").exists()


def test_generate_files_consumes_storyboard_and_characters_json(tmp_path: Path) -> None:
    """The file workflow generates prompts without manual transformation."""

    storyboard_path = tmp_path / "storyboard.json"
    characters_path = tmp_path / "characters.json"
    storyboard = storyboard_with_scenes(
        [scene_with_shots([Shot(shot_id=1, type="wide", purpose="Open")])]
    )
    storyboard_path.write_text(storyboard.model_dump_json(), encoding="utf-8")
    characters_path.write_text(
        json.dumps(
            [record.model_dump(mode="json") for record in character_memory()],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    prompt_set = ProductionPromptGenerator().generate_files(
        storyboard_path, characters_path
    )

    assert len(prompt_set.prompts) == 1
    assert prompt_set.prompts[0].positive.character.startswith("name: Lạc Nam")


def test_camera_mapping_is_exact_for_all_supported_shots() -> None:
    """Every supported storyboard shot type maps deterministically."""

    shot_types = [
        "establishing", "wide", "medium", "close_up", "tracking",
        "point_of_view", "over_shoulder", "insert",
    ]
    expected = [
        "establishing shot", "wide shot", "medium shot", "close-up portrait",
        "tracking shot", "POV shot", "over-the-shoulder", "insert shot",
    ]
    storyboard = storyboard_with_scenes(
        [
            scene_with_shots(
                [
                    Shot(shot_id=index, type=shot_type, purpose="Test")
                    for index, shot_type in enumerate(shot_types, start=1)
                ]
            )
        ]
    )

    prompts = ProductionPromptGenerator().generate(storyboard, []).prompts

    assert [prompt.positive.camera for prompt in prompts] == expected


def test_negative_prompt_contains_required_defaults() -> None:
    """The reusable default negative list contains required quality terms."""

    storyboard = storyboard_with_scenes(
        [scene_with_shots([Shot(shot_id=1, type="wide", purpose="Test")])]
    )
    prompt = ProductionPromptGenerator().generate(storyboard, []).prompts[0]

    assert {
        "low quality", "blurry", "bad anatomy", "watermark"
    }.issubset(prompt.negative.quality)


def test_hallucination_prevention_leaves_missing_attributes_empty() -> None:
    """Absent character-memory attributes are not invented in the prompt."""

    memory = [
        CharacterRecord(
            id="lac_nam",
            name="Lạc Nam",
            aliases=[],
            role="",
            importance="",
            first_appearance=True,
            last_seen="001",
        )
    ]
    storyboard = storyboard_with_scenes(
        [scene_with_shots([Shot(shot_id=1, type="medium", purpose="Test")])]
    )

    character_text = ProductionPromptGenerator().generate(
        storyboard, memory
    ).prompts[0].positive.character

    assert character_text == "name: Lạc Nam"
    assert "hair" not in character_text
    assert "eyes" not in character_text
    assert "age" not in character_text
    assert "clothes" not in character_text


def test_identical_inputs_are_deterministic() -> None:
    """Repeated generation with identical inputs produces identical JSON."""

    storyboard = storyboard_with_scenes(
        [scene_with_shots([Shot(shot_id=1, type="wide", purpose="Test")])]
    )
    generator = ProductionPromptGenerator()

    first = generator.generate(storyboard, character_memory()).model_dump_json()
    second = generator.generate(storyboard, character_memory()).model_dump_json()

    assert first == second


def test_twelve_shots_create_exactly_twelve_prompts() -> None:
    """Prompt cardinality exactly matches storyboard shot cardinality."""

    storyboard = storyboard_with_scenes(
        [
            scene_with_shots(
                [
                    Shot(shot_id=index, type="medium", purpose="Test")
                    for index in range(1, 13)
                ]
            )
        ]
    )

    prompt_set = ProductionPromptGenerator().generate(storyboard, [])

    assert len(prompt_set.prompts) == 12


def test_prompt_model_hierarchy_validates() -> None:
    """PromptCollection, Prompt, and nested prompt models validate together."""

    prompt = Prompt(
        shot_id="001-01-001",
        positive=PositivePrompt(
            character="",
            environment="Bedroom",
            camera="wide shot",
            emotion="Confusion",
            style="cinematic anime",
        ),
        negative=NegativePrompt(quality=["low quality"]),
    )
    collection = PromptCollection(chapter_id="001", prompts=[prompt])
    restored = PromptCollection.model_validate(collection.model_dump())

    assert restored == collection
