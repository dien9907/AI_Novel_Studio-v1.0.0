"""Deterministic production prompt generation service."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Iterable

from pydantic import ValidationError

try:
    from ..models.character_memory import CharacterRecord
    from ..models.prompt import NegativePrompt, PositivePrompt, Prompt, PromptCollection
    from ..models.storyboard import Shot, Storyboard, StoryboardScene
except ImportError:
    from models.character_memory import CharacterRecord
    from models.prompt import NegativePrompt, PositivePrompt, Prompt, PromptCollection
    from models.storyboard import Shot, Storyboard, StoryboardScene

logger = logging.getLogger(__name__)


class ProductionPromptGenerator:
    """Convert storyboard shots and character memory into prompt data."""

    DEFAULT_STYLE = "cinematic anime"
    DEFAULT_NEGATIVE_QUALITY = (
        "low quality",
        "blurry",
        "bad anatomy",
        "extra fingers",
        "duplicate",
        "watermark",
        "text",
    )
    CAMERA_DESCRIPTIONS = {
        "establishing": "establishing shot",
        "wide": "wide shot",
        "medium": "medium shot",
        "close_up": "close-up portrait",
        "over_shoulder": "over-the-shoulder",
        "point_of_view": "POV shot",
        "tracking": "tracking shot",
        "insert": "insert shot",
    }

    def __init__(
        self,
        storage_path: Path = Path("data/prompts.json"),
        style: str = DEFAULT_STYLE,
        negative_quality: Iterable[str] = DEFAULT_NEGATIVE_QUALITY,
    ) -> None:
        """Initialize the generator with configurable style and negative terms."""

        self.storage_path = Path(storage_path)
        self.style = style
        self.negative_quality = list(negative_quality)
        self._prompt_set: PromptCollection | None = None

    def generate(
        self,
        storyboard: Storyboard,
        character_memory: Iterable[CharacterRecord] | Any,
    ) -> PromptCollection:
        """Generate one structured prompt for every storyboard shot.

        Character text is composed only from fields present in character memory.
        Unknown character IDs produce an empty character field.
        """

        records = self._records(character_memory)
        prompts = [
            self._prompt_for_shot(scene, shot, records)
            for scene in storyboard.scenes
            for shot in scene.shots
        ]
        self._prompt_set = PromptCollection(chapter_id=storyboard.chapter_id, prompts=prompts)
        logger.info("Generated %d production prompts", len(prompts))
        return self._prompt_set

    def save(self) -> Path:
        """Save the current prompt set as JSON."""

        if self._prompt_set is None:
            raise ValueError("No prompts have been generated")
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(
            self._prompt_set.model_dump_json(indent=2) + "\n",
            encoding="utf-8",
        )
        logger.info("Saved prompts to %s", self.storage_path)
        return self.storage_path

    def load(self) -> PromptCollection:
        """Load and return the prompt set from JSON storage."""

        try:
            payload: Any = json.loads(self.storage_path.read_text(encoding="utf-8"))
            self._prompt_set = PromptCollection.model_validate(payload)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Prompts do not exist: {self.storage_path}"
            ) from None
        except (json.JSONDecodeError, ValidationError) as error:
            raise ValueError(f"Invalid prompts: {self.storage_path}") from error
        return self._prompt_set

    def generate_files(
        self,
        storyboard_path: Path,
        characters_path: Path,
    ) -> PromptCollection:
        """Load storyboard and character JSON files, then generate prompts."""

        storyboard_payload = json.loads(storyboard_path.read_text(encoding="utf-8"))
        character_payload = json.loads(characters_path.read_text(encoding="utf-8"))
        storyboard = Storyboard.model_validate(storyboard_payload)
        if isinstance(character_payload, dict):
            character_payload = character_payload.get("characters", [])
        records = [CharacterRecord.model_validate(item) for item in character_payload]
        return self.generate(storyboard, records)

    def _prompt_for_shot(
        self,
        scene: StoryboardScene,
        shot: Shot,
        records: list[CharacterRecord],
    ) -> Prompt:
        return Prompt(
            shot_id=f"{scene.scene_id}-{shot.shot_id:03d}",
            positive=PositivePrompt(
                character=self._character_description(scene.characters, records),
                environment=scene.location,
                camera=self.CAMERA_DESCRIPTIONS[shot.type],
                emotion=scene.emotion,
                style=self.style,
            ),
            negative=NegativePrompt(quality=list(self.negative_quality)),
        )

    @staticmethod
    def _records(character_memory: Iterable[CharacterRecord] | Any) -> list[CharacterRecord]:
        if hasattr(character_memory, "load") and hasattr(character_memory, "find"):
            return list(character_memory.load())
        return list(character_memory)

    @staticmethod
    def _character_description(
        character_ids: list[str], records: list[CharacterRecord]
    ) -> str:
        descriptions = [
            ProductionPromptGenerator._describe_record(record)
            for character_id in character_ids
            for record in records
            if record.id == character_id
        ]
        return "; ".join(descriptions)

    @staticmethod
    def _describe_record(record: CharacterRecord) -> str:
        fields: list[str] = [f"name: {record.name}"]
        if record.role:
            fields.append(f"role: {record.role}")
        if record.importance:
            fields.append(f"importance: {record.importance}")
        if record.appearance is not None:
            for field_name, value in record.appearance.model_dump().items():
                if value not in (None, ""):
                    fields.append(f"{field_name}: {value}")
        for field_name, values in (
            ("personality", record.personality),
            ("relationships", record.relationships),
            ("notes", record.notes),
        ):
            if values:
                fields.append(f"{field_name}: {', '.join(values)}")
        return ", ".join(fields)
