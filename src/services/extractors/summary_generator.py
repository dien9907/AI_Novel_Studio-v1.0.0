"""Chapter-summary generation component."""

from __future__ import annotations

import re


class SummaryGenerator:
    """Generate the same concise chapter summary used by Task 002."""

    def generate(self, paragraphs: list[str]) -> str:
        """Generate a three-to-five-sentence summary from paragraphs."""

        sentences = self._sentences(" ".join(paragraphs))
        if not sentences:
            return "The chapter contains no narrative text. The story situation remains undefined. Further chapter content is needed for analysis."
        selected = [sentences[0], sentences[len(sentences) // 2], sentences[-1]]
        unique = list(dict.fromkeys(selected))
        while len(unique) < 3:
            unique.append("The chapter advances the narrative through this developing situation.")
        return " ".join(unique[:5])

    @staticmethod
    def _sentences(text: str) -> list[str]:
        return [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?])\s+", text)
            if sentence.strip()
        ]
