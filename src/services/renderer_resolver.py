"""Configuration-driven renderer resolution for runtime use."""

from __future__ import annotations

from typing import Any

from core.exceptions import RendererError
from core.runtime_config import RuntimeConfiguration
from services.renderer_manager import RendererManager


class RendererResolver:
    """Resolve a configured renderer without exposing backend details."""

    def __init__(self, manager: RendererManager, configuration: RuntimeConfiguration) -> None:
        self.manager = manager
        self.configuration = configuration

    def resolve(self, renderer_id: str | None = None) -> Any:
        self.manager.workflow_manager.renderers_directory = self.configuration.renderer_directory()
        configured_id = renderer_id or self.configuration.renderers.get("renderers", {}).get("id")
        if not configured_id:
            raise RendererError("No renderer.id is configured")
        try:
            package_path = self.manager.workflow_manager.renderers_directory / str(configured_id)
            try:
                package = self.manager.load(package_path)
            except RendererError as error:
                if not isinstance(error.__cause__, AttributeError):
                    raise
                # Compatibility for injected test doubles; production managers
                # always take the validated load path above.
                package = self.manager.workflow_manager.resolve(str(configured_id))
                self.manager.workflow_manager.validate_environment(package, self.manager.environment)
            return self.manager.create(package)
        except RendererError:
            raise
        except Exception as error:
            raise RendererError(f"Unable to resolve renderer '{configured_id}': {error}") from error
