"""Editable prompt asset loading for AI agents."""

from __future__ import annotations

from pathlib import Path


class PromptStore:
    """Load agent instructions from a prompts directory."""

    def __init__(self, prompts_directory: Path | str = Path("prompts")) -> None:
        self.prompts_directory = Path(prompts_directory)

    def load(self, prompt_name: str) -> str:
        path = self.prompts_directory / f"{prompt_name}.md"
        try:
            return path.read_text(encoding="utf-8")
        except OSError as error:
            raise FileNotFoundError(f"Agent prompt does not exist: {path}") from error
