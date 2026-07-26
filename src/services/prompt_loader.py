"""Versioned immutable prompt asset loader."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping


class PromptLoader:
    """Load versioned prompts without overwriting older assets."""

    def __init__(self, prompts_directory: Path | str = Path("prompts"), versions: Mapping[str, str] | None = None) -> None:
        self.prompts_directory = Path(prompts_directory)
        self.versions = dict(versions or {})

    def load(self, prompt_name: str, version: str | None = None) -> str:
        selected = version or self.versions.get(prompt_name, "v1")
        versioned = self.prompts_directory / prompt_name / f"{selected}.md"
        if versioned.exists():
            return versioned.read_text(encoding="utf-8")
        # Compatibility with v1 flat prompt assets.
        legacy = self.prompts_directory / f"{prompt_name}.md"
        try:
            return legacy.read_text(encoding="utf-8")
        except OSError as error:
            raise FileNotFoundError(f"Prompt asset does not exist: {versioned}") from error

    def available_versions(self, prompt_name: str) -> list[str]:
        directory = self.prompts_directory / prompt_name
        if not directory.is_dir():
            return []
        return sorted(path.stem for path in directory.glob("v*.md"))
