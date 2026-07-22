"""Deterministic storyboard planning service."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Iterable

from pydantic import ValidationError

try:
    from ..models.character_memory import CharacterRecord
    from ..models.story_analysis import StoryAnalysis
    from ..models.storyboard import Shot, Storyboard, StoryboardScene
    from ..utils.normalization import name_to_id, normalize_name
except ImportError:
    from models.character_memory import CharacterRecord
    from models.story_analysis import StoryAnalysis
    from models.storyboard import Shot, Storyboard, StoryboardScene
    from utils.normalization import name_to_id, normalize_name

logger = logging.getLogger(__name__)


class StoryboardPlanner:
    """Convert story analysis and character memory into a storyboard."""

    def __init__(self, storage_path: Path = Path("data/storyboard.json")) -> None:
        """Initialize a planner with its storyboard storage path."""

        self.storage_path = Path(storage_path)
        self._storyboard: Storyboard | None = None

    def plan(
        self,
        analysis: StoryAnalysis,
        character_memory: Iterable[CharacterRecord] | Any,
    ) -> Storyboard:
        """Create a deterministic storyboard from analysis and character memory.

        Args:
            analysis: Story analysis containing scene suggestions.
            character_memory: Character records or a ``CharacterMemory`` object.

        Returns:
            A planned storyboard. Call :meth:`save` to persist it.
        """

        records = self._records(character_memory)
        scenes = [
            self._plan_scene(analysis, suggestion, index, records)
            for index, suggestion in enumerate(analysis.scene_suggestions, start=1)
        ]
        self._storyboard = Storyboard(chapter_id=analysis.chapter_id, scenes=scenes)
        logger.info("Planned %d storyboard scenes", len(scenes))
        return self._storyboard

    def save(self) -> Path:
        """Save the current storyboard as JSON."""

        if self._storyboard is None:
            raise ValueError("No storyboard has been planned")
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(
            self._storyboard.model_dump_json(indent=2) + "\n",
            encoding="utf-8",
        )
        logger.info("Saved storyboard to %s", self.storage_path)
        return self.storage_path

    def load(self) -> Storyboard:
        """Load and return the storyboard from JSON storage."""

        try:
            payload: Any = json.loads(self.storage_path.read_text(encoding="utf-8"))
            self._storyboard = Storyboard.model_validate(payload)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"Storyboard does not exist: {self.storage_path}"
            ) from None
        except (json.JSONDecodeError, ValidationError) as error:
            raise ValueError(f"Invalid storyboard: {self.storage_path}") from error
        return self._storyboard

    def plan_files(
        self,
        analysis_path: Path,
        characters_path: Path,
    ) -> Storyboard:
        """Read the two input JSON files and create a storyboard."""

        analysis_payload = json.loads(analysis_path.read_text(encoding="utf-8"))
        character_payload = json.loads(characters_path.read_text(encoding="utf-8"))
        analysis = StoryAnalysis.model_validate(analysis_payload)
        if isinstance(character_payload, dict):
            character_payload = character_payload.get("characters", [])
        records = [CharacterRecord.model_validate(item) for item in character_payload]
        return self.plan(analysis, records)

    def _plan_scene(
        self,
        analysis: StoryAnalysis,
        suggestion: Any,
        index: int,
        records: list[CharacterRecord],
    ) -> StoryboardScene:
        character_ids = [self._character_id(name, records) for name in suggestion.participating_characters]
        purpose = suggestion.purpose
        emotion = suggestion.emotion
        return StoryboardScene(
            scene_id=f"{analysis.chapter_id}-{index:02d}",
            title=suggestion.title,
            purpose=purpose,
            location=suggestion.location,
            characters=character_ids,
            emotion=emotion,
            pacing=self._pacing(emotion),
            shots=self._shots(purpose, emotion),
        )

    @staticmethod
    def _records(character_memory: Iterable[CharacterRecord] | Any) -> list[CharacterRecord]:
        if hasattr(character_memory, "load") and hasattr(character_memory, "find"):
            return list(character_memory.load())
        return list(character_memory)

    @staticmethod
    def _character_id(name: str, records: list[CharacterRecord]) -> str:
        target = normalize_name(name)
        for record in records:
            if target == normalize_name(record.name) or any(
                target == normalize_name(alias) for alias in record.aliases
            ):
                return record.id
        return name_to_id(name)

    @staticmethod
    def _shots(purpose: str, emotion: str) -> list[Shot]:
        lowered_purpose = purpose.lower()
        lowered_emotion = emotion.lower()
        if "introduce protagonist" in lowered_purpose:
            shot_types = [
                ("establishing", "Establish the scene location"),
                ("wide", "Establish scene and protagonist context"),
                ("medium", "Introduce the protagonist"),
                ("close_up", "Show the protagonist's emotion"),
            ]
        elif "fear" in lowered_emotion:
            shot_types = [
                ("close_up", "Emphasize fear"),
                ("point_of_view", "Show the threatening viewpoint"),
            ]
        else:
            shot_types = [
                ("establishing", "Establish the scene location"),
                ("medium", "Show the central action"),
                ("close_up", "Capture the emotional beat"),
            ]
        return [Shot(shot_id=index, type=shot_type, purpose=shot_purpose) for index, (shot_type, shot_purpose) in enumerate(shot_types, start=1)]

    @staticmethod
    def _pacing(emotion: str) -> str:
        return "fast" if "fear" in emotion.lower() else "moderate"
