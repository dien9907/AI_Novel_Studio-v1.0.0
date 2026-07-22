"""Emotional-flow analysis component."""

from __future__ import annotations

import re

try:
    from ...models.story_analysis import EmotionalFlow
except ImportError:
    from models.story_analysis import EmotionalFlow


class EmotionAnalyzer:
    """Identify the broad emotional state at three points in a chapter."""

    _EMOTION_KEYWORDS: dict[str, tuple[str, ...]] = {
        "Confusion": ("confus", "uncertain", "mystery", "strange", "lost"),
        "Pain": ("pain", "hurt", "wound", "cry", "grief", "blood"),
        "Fear": ("fear", "afraid", "terror", "danger", "threat"),
        "Anger": ("anger", "angry", "rage", "fury"),
        "Hope": ("hope", "relief", "trust"),
        "Determination": ("determined", "resolve", "decide", "must", "will"),
        "Calm": ("calm", "peace", "quiet", "rest"),
    }

    def analyze(self, text: str) -> EmotionalFlow:
        """Analyze beginning, middle, and ending emotional states."""

        sentences = self._sentences(text)
        chunks = [
            sentences[0:1],
            sentences[len(sentences) // 2 : len(sentences) // 2 + 1],
            sentences[-1:],
        ]
        labels = [self.classify(" ".join(chunk)) for chunk in chunks]
        return EmotionalFlow(beginning=labels[0], middle=labels[1], ending=labels[2])

    def classify(self, text: str) -> str:
        """Classify one text fragment using the existing emotion rules."""

        lowered = text.lower()
        for label, keywords in self._EMOTION_KEYWORDS.items():
            if any(keyword in lowered for keyword in keywords):
                return label
        return "Neutral tension"

    @staticmethod
    def _sentences(text: str) -> list[str]:
        return [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?])\s+", text)
            if sentence.strip()
        ]
