"""Character extraction component."""

from __future__ import annotations

import re

try:
    from ...models.story_analysis import CharacterAnalysis
except ImportError:
    from models.story_analysis import CharacterAnalysis


class CharacterExtractor:
    """Extract character names and basic chapter-level metadata from text."""

    _NAME_PATTERN = re.compile(
        r"\b[A-ZÀ-Ý][A-Za-zÀ-ÿ'-]+(?:\s+[A-ZÀ-Ý][A-Za-zÀ-ÿ'-]+){0,2}\b"
    )
    _STOP_NAMES = {
        "The", "This", "That", "When", "After", "Before", "Chapter",
        "Then", "But", "And", "In", "At", "He", "She", "They",
    }

    def extract(self, text: str) -> list[CharacterAnalysis]:
        """Extract characters from chapter text."""

        names: list[str] = []
        for match in self._NAME_PATTERN.findall(text):
            candidate = match.strip()
            if candidate not in self._STOP_NAMES and candidate not in names:
                names.append(candidate)
        if not names and text:
            names.append("Unnamed protagonist")
        return [
            CharacterAnalysis(
                name=name,
                role="protagonist" if index == 0 else "supporting character",
                importance="major" if index == 0 else "supporting",
                first_appearance=True,
            )
            for index, name in enumerate(names)
        ]
