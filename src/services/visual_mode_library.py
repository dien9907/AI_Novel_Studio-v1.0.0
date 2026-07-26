"""Load visual modes as editable data assets."""

from __future__ import annotations

from pathlib import Path

import yaml

from models.visual_mode import VisualModePreset


class VisualModeLibrary:
    def __init__(self, directory: Path | str = Path("visual_modes")) -> None:
        self.directory = Path(directory)

    def load(self, name: str) -> VisualModePreset:
        path = self.directory / f"{name}.yaml"
        try:
            return VisualModePreset.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")) or {})
        except (OSError, yaml.YAMLError, ValueError) as error:
            raise ValueError(f"Invalid visual mode preset: {path}") from error

    def available(self) -> list[str]:
        return sorted(path.stem for path in self.directory.glob("*.yaml")) if self.directory.is_dir() else []
