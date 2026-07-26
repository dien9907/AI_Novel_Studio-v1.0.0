"""Runtime renderer lifecycle management."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from core.exceptions import RendererError
from models.renderer import RendererPackage
from services.renderer import ComfyUIRenderer, Renderer
from services.workflow_manager import WorkflowManager


class RendererManager:
    """Load, validate, and instantiate renderer packages."""

    def __init__(self, workflow_manager: WorkflowManager | None = None, environment: dict[str, list[str] | set[str]] | None = None) -> None:
        self.workflow_manager = workflow_manager or WorkflowManager()
        self.environment = environment or {}

    def load(self, renderer_path: Path | str) -> RendererPackage:
        try:
            package = self.workflow_manager.load(renderer_path)
            self.workflow_manager.validate_environment(package, self.environment)
            return package
        except Exception as error:
            if isinstance(error, RendererError):
                raise
            raise RendererError(f"Unable to load renderer: {renderer_path}: {error}") from error

    def create(self, package: RendererPackage) -> Renderer:
        return ComfyUIRenderer(package)
