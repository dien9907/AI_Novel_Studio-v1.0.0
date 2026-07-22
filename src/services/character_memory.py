"""Persistent character memory service."""

from __future__ import annotations

import json
import logging
from pathlib import Path

try:
    from ..models.character_memory import CharacterRecord
    from ..models.story_analysis import StoryAnalysis
    from ..utils.normalization import name_to_id, normalize_name
except ImportError:
    from models.character_memory import CharacterRecord
    from models.story_analysis import StoryAnalysis
    from utils.normalization import name_to_id, normalize_name

logger = logging.getLogger(__name__)


class CharacterMemory:
    """Load, merge, and persist character records from story analyses."""

    def __init__(self, storage_path: Path = Path("data/characters.json")) -> None:
        """Initialize memory and load existing records when available."""

        self.storage_path = Path(storage_path)
        self._characters: list[CharacterRecord] = []
        self.load()

    def load(self) -> list[CharacterRecord]:
        """Load character records from JSON, or return an empty database."""

        if not self.storage_path.exists():
            self._characters = []
            logger.info("Character database does not exist: %s", self.storage_path)
            return self._characters

        payload = json.loads(self.storage_path.read_text(encoding="utf-8"))
        if not isinstance(payload, list):
            raise ValueError("Character database must contain a JSON array")
        self._characters = [CharacterRecord.model_validate(item) for item in payload]
        logger.info("Loaded %d characters", len(self._characters))
        return self._characters

    def save(self) -> Path:
        """Persist current character records to the configured JSON path."""

        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(
            json.dumps(
                [character.model_dump(mode="json") for character in self._characters],
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        logger.info("Saved %d characters", len(self._characters))
        return self.storage_path

    def find(self, name: str) -> CharacterRecord | None:
        """Find a character by accent- and case-insensitive normalized name."""

        target = normalize_name(name)
        for character in self._characters:
            names = [character.name, *character.aliases]
            if any(normalize_name(candidate) == target for candidate in names):
                return character
        return None

    def update(self, analysis: StoryAnalysis) -> list[CharacterRecord]:
        """Merge characters from one story analysis and save the database.

        Existing IDs and first-appearance values are preserved. Mutable
        classification fields are updated, aliases are accumulated, and
        ``last_seen`` is always set to the current chapter ID.
        """

        for analyzed in analysis.characters:
            character = self.find(analyzed.name)
            if character is None:
                character = CharacterRecord(
                    id=name_to_id(analyzed.name),
                    name=analyzed.name,
                    role=analyzed.role,
                    importance=analyzed.importance,
                    first_appearance=analyzed.first_appearance,
                    last_seen=analysis.chapter_id,
                )
                self._characters.append(character)
                logger.info("Added character: %s", analyzed.name)
                continue

            character.role = analyzed.role
            character.importance = analyzed.importance
            character.last_seen = analysis.chapter_id
            if normalize_name(analyzed.name) != normalize_name(character.name):
                if analyzed.name not in character.aliases:
                    character.aliases.append(analyzed.name)
            logger.info("Updated character: %s", character.name)

        self.save()
        return self._characters

