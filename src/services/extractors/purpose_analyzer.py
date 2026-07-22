"""Story-purpose analysis component."""


class PurposeAnalyzer:
    """Identify the chapter's narrative purposes from its text."""

    def analyze(self, text: str) -> list[str]:
        """Analyze and return the chapter's narrative purposes."""

        lowered = text.lower()
        purposes: list[str] = []
        if any(word in lowered for word in ("first", "began", "arrived", "woke")):
            purposes.append("Introduce protagonist")
        if any(word in lowered for word in ("mystery", "secret", "unknown", "revealed")):
            purposes.append("Reveal mystery")
        if any(word in lowered for word in ("fight", "battle", "attack", "threat", "conflict")):
            purposes.append("Conflict escalation")
        if any(word in lowered for word in ("village", "kingdom", "world", "mountain", "city")):
            purposes.append("World building")
        return purposes or ["Character development"]
