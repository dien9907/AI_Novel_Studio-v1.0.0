"""Configuration-driven renderer resolution."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from models.renderer import RendererPackage
from services.workflow_manager import WorkflowManager, WorkflowPackageError


class WorkflowResolver:
    """Resolve the renderer selected by application configuration."""

    def __init__(self, workflow_manager: WorkflowManager | None = None) -> None:
        self.workflow_manager = workflow_manager or WorkflowManager()

    def resolve(self, configuration: Path | str | dict[str, Any]) -> RendererPackage:
        """Load the renderer identified by a config mapping or YAML file."""

        config = self._load_configuration(configuration)
        renderer = config.get("renderer")
        renderer_id = renderer.get("id") if isinstance(renderer, dict) else renderer
        if not isinstance(renderer_id, str) or not renderer_id.strip():
            raise WorkflowPackageError("Configuration must define renderer.id")
        return self.workflow_manager.resolve(renderer_id)

    @staticmethod
    def _load_configuration(configuration: Path | str | dict[str, Any]) -> dict[str, Any]:
        if isinstance(configuration, dict):
            return configuration
        path = Path(configuration)
        try:
            payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError) as error:
            raise WorkflowPackageError(f"Unable to load renderer configuration: {path}") from error
        if not isinstance(payload, dict):
            raise WorkflowPackageError(f"Renderer configuration must be an object: {path}")
        return payload
