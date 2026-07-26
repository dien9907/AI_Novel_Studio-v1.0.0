"""Backend-neutral renderer interface and ComfyUI adapter."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol

from core.exceptions import RendererError
from models.image_generation import ImageGeneratorSettings
from models.prompt import PromptCollection
from models.renderer import RendererPackage
from services.image_generator import ImageGenerator


class Renderer(Protocol):
    """Minimal interface required by application orchestration."""

    def generate(self, prompts: PromptCollection) -> list[Path]:
        """Generate images from structured prompts."""


class ComfyUIRenderer:
    """Adapt the existing ComfyUI generator behind the renderer interface."""

    def __init__(self, package: RendererPackage, workflow_path: Path | None = None) -> None:
        self.package = package
        try:
            resolution = package.metadata.default_resolution
            if isinstance(resolution, dict):
                width = int(resolution["width"])
                height = int(resolution["height"])
            else:
                width, height = (int(value) for value in resolution)
            self.generator = ImageGenerator(
                ImageGeneratorSettings(
                    workflow_path=workflow_path or package.root / "workflow.json",
                    steps=package.metadata.default_steps,
                    cfg=package.metadata.default_cfg,
                    sampler=self._runtime_value(package.metadata.default_sampler),
                    scheduler=self._runtime_value(package.metadata.default_scheduler),
                    width=width,
                    height=height,
                )
            )
        except Exception as error:
            raise RendererError(f"Unable to initialize renderer '{package.metadata.id}': {error}") from error

    @staticmethod
    def _runtime_value(value: Any) -> str:
        return value.id if hasattr(value, "id") else value

    def generate(self, prompts: PromptCollection) -> list[Path]:
        try:
            return self.generator.generate(prompts)
        except Exception as error:
            raise RendererError(f"Renderer '{self.package.metadata.id}' failed: {error}") from error
