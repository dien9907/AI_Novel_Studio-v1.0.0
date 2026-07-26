"""Deterministic persistent memory for production outcomes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from models.production_memory import ProductionMemoryState


class ProductionMemory:
    def __init__(self, storage_path: Path | str = Path("data/production_memory.json")) -> None:
        self.storage_path = Path(storage_path)
        self.state = ProductionMemoryState()

    def record_judge_failure(self, failure: dict[str, Any]) -> None:
        self.state.judge_failures.append(dict(failure))

    def record_successful_prompt(self, prompt: dict[str, Any]) -> None:
        self.state.successful_prompts.append(dict(prompt))

    def record_renderer(self, renderer: str) -> None:
        self.state.renderer_history.append(renderer)

    def record_retry(self, retry: dict[str, Any]) -> None:
        self.state.retry_history.append(dict(retry))

    def record_visual_mode(self, mode: dict[str, Any]) -> None:
        self.state.visual_mode_history.append(dict(mode))

    def record_character_drift(self, drift: dict[str, Any]) -> None:
        self.state.character_drift_history.append(dict(drift))

    def context(self) -> dict[str, Any]:
        return self.state.model_dump(mode="json")

    def save(self) -> Path:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(json.dumps(self.context(), indent=2) + "\n", encoding="utf-8")
        return self.storage_path

    def load(self) -> ProductionMemoryState:
        self.state = ProductionMemoryState.model_validate(json.loads(self.storage_path.read_text(encoding="utf-8")))
        return self.state
