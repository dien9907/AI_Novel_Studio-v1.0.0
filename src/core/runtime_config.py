"""Authoritative loading of split runtime YAML configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from core.exceptions import PipelineError


class RuntimeConfigurationError(PipelineError):
    """Raised when runtime configuration is missing or malformed."""


class RuntimeConfiguration:
    """Load providers, renderers, visual modes, and pipeline configuration."""

    FILES = ("providers.yaml", "renderers.yaml", "visual_modes.yaml", "pipeline.yaml")

    def __init__(self, config_directory: Path | str = Path("configs")) -> None:
        self.config_directory = Path(config_directory)
        self.providers = self._load("providers.yaml")
        self.renderers = self._load("renderers.yaml")
        self.visual_modes = self._load("visual_modes.yaml")
        self.pipeline = self._load("pipeline.yaml")

    def prompt_versions(self) -> dict[str, str]:
        return dict(self.pipeline.get("pipeline", {}).get("prompt_versions", {}))

    def agent_policies(self) -> dict[str, str]:
        return dict(self.pipeline.get("pipeline", {}).get("agent_policies", {}))

    def judge_thresholds(self) -> dict[str, float]:
        thresholds = self.pipeline.get("pipeline", {}).get("judge_thresholds", {})
        if not isinstance(thresholds, dict):
            raise RuntimeConfigurationError("pipeline.yaml: judge_thresholds must be a mapping")
        return {str(key): float(value) for key, value in thresholds.items()}

    def provider_entries(self) -> list[dict[str, Any]]:
        entries = self.providers.get("providers", [])
        if not isinstance(entries, list):
            raise RuntimeConfigurationError("providers.yaml: providers must be a list")
        return [entry for entry in entries if isinstance(entry, dict) and entry.get("enabled", True)]

    def renderer_directory(self) -> Path:
        return Path(self.renderers.get("renderers", {}).get("directory", "renderers"))

    def renderer_environment(self) -> dict[str, list[str]]:
        environment = self.renderers.get("renderers", {}).get("environment", {})
        if not isinstance(environment, dict):
            raise RuntimeConfigurationError("renderers.yaml: environment must be a mapping")
        return {
            str(name): [str(item) for item in values]
            for name, values in environment.items()
            if isinstance(values, (list, tuple, set))
        }

    def visual_mode_directory(self) -> Path:
        return Path(self.visual_modes.get("visual_modes", {}).get("directory", "visual_modes"))

    def prompt_directory(self) -> Path:
        return Path(self.pipeline.get("pipeline", {}).get("prompts_directory", "prompts"))

    def _load(self, filename: str) -> dict[str, Any]:
        path = self.config_directory / filename
        try:
            payload = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as error:
            raise RuntimeConfigurationError(f"Unable to load runtime configuration: {path}") from error
        if payload is None:
            payload = {}
        if not isinstance(payload, dict):
            raise RuntimeConfigurationError(f"Runtime configuration must be a mapping: {path}")
        return payload
