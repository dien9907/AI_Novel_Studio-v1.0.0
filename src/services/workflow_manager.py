"""Discovery, validation, and loading of renderer packages."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from models.renderer import PromptPreset, RendererMetadata, RendererPackage


class WorkflowPackageError(ValueError):
    """Raised when a renderer package is missing or invalid."""


class WorkflowManager:
    """Discover and load self-contained renderer packages."""

    REQUIRED_FILES = ("workflow.json", "metadata.yaml", "prompt_preset.yaml", "README.md")
    SUPPORTED_PLACEHOLDERS = frozenset(
        {
            "positive_prompt", "negative_prompt", "seed", "width", "height",
            "steps", "cfg", "sampler", "scheduler", "checkpoint", "lora",
            "reference_image", "control_image", "ip_adapter",
        }
    )
    _PLACEHOLDER_PATTERN = re.compile(r"{{\s*([a-zA-Z0-9_]+)\s*}}")

    def __init__(self, renderers_directory: Path | str = Path("renderers")) -> None:
        self.renderers_directory = Path(renderers_directory)

    def discover(self) -> list[RendererPackage]:
        """Load every valid renderer package in deterministic path order."""

        if not self.renderers_directory.exists():
            return []
        return [
            self.load(path)
            for path in sorted(self.renderers_directory.iterdir(), key=lambda item: item.name)
            if path.is_dir()
        ]

    def resolve(self, renderer_id: str) -> RendererPackage:
        """Load a renderer by its immutable metadata ID."""

        for package in self.discover():
            if package.metadata.id == renderer_id:
                return package
        raise WorkflowPackageError(f"Renderer not found: {renderer_id}")

    def load(self, package_path: Path | str) -> RendererPackage:
        """Validate and load one renderer package from disk."""

        root = Path(package_path)
        self.validate_package(root)
        try:
            metadata = RendererMetadata.model_validate(self._metadata_payload(root / "metadata.yaml"))
            workflow = json.loads((root / "workflow.json").read_text(encoding="utf-8"))
            prompt_preset = PromptPreset.model_validate(self._read_yaml(root / "prompt_preset.yaml"))
            benchmark_path = root / "benchmark.json"
            benchmark = json.loads(benchmark_path.read_text(encoding="utf-8")) if benchmark_path.exists() else None
        except (OSError, json.JSONDecodeError, yaml.YAMLError, ValidationError, TypeError) as error:
            raise WorkflowPackageError(f"Invalid renderer package: {root}") from error
        if not isinstance(workflow, dict):
            raise WorkflowPackageError(f"Workflow root must be an object: {root / 'workflow.json'}")
        if metadata.id != root.name:
            raise WorkflowPackageError(f"Renderer ID '{metadata.id}' must match package directory '{root.name}'")
        return RendererPackage(
            root=root,
            metadata=metadata,
            workflow=workflow,
            prompt_preset=prompt_preset,
            benchmark=benchmark,
            preview_path=(root / "preview.png") if (root / "preview.png").exists() else None,
            readme_path=root / "README.md",
        )

    def validate_package(self, package_path: Path | str) -> None:
        """Validate package structure and all required files."""

        root = Path(package_path)
        if not root.is_dir():
            raise WorkflowPackageError(f"Renderer package directory does not exist: {root}")
        missing = [name for name in self.REQUIRED_FILES if not (root / name).is_file()]
        if missing:
            raise WorkflowPackageError(f"Renderer package is missing required files: {', '.join(missing)}")
        try:
            metadata = RendererMetadata.model_validate(self._metadata_payload(root / "metadata.yaml"))
            workflow = json.loads((root / "workflow.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, yaml.YAMLError, ValidationError, TypeError) as error:
            raise WorkflowPackageError(f"Invalid renderer package: {root}") from error
        if not isinstance(workflow, dict):
            raise WorkflowPackageError(f"Workflow root must be an object: {root / 'workflow.json'}")
        self._validate_placeholders(workflow, root / "workflow.json")
        if metadata.id != root.name:
            raise WorkflowPackageError(f"Renderer ID '{metadata.id}' must match package directory '{root.name}'")

    def validate_environment(self, package: Any, environment: dict[str, list[str] | set[str]]) -> None:
        """Reject a renderer when declared runtime dependencies are unavailable."""

        metadata = package.metadata if hasattr(package, "metadata") else package
        raw = self._raw_metadata(package)
        requirements = raw.get("requirements", raw)
        missing: list[str] = []
        for field_name, label in (
            ("required_checkpoints", "checkpoint"),
            ("required_loras", "LoRA"),
            ("required_vaes", "VAE"),
            ("required_embeddings", "embedding"),
            ("required_custom_nodes", "custom node"),
        ):
            available = set(environment.get(field_name, environment.get(label, [])))
            declared = list(requirements.get(field_name, []))
            for item in declared:
                if item not in available:
                    missing.append(f"{label} '{item}'")
        if missing:
            raise WorkflowPackageError(
                f"Renderer environment is missing required dependencies: {', '.join(missing)}"
            )

    @staticmethod
    def _raw_metadata(package: Any) -> dict[str, Any]:
        if isinstance(package, dict):
            return package
        root = getattr(package, "root", None)
        if root is not None:
            return WorkflowManager._read_yaml(Path(root) / "metadata.yaml")
        return {}

    @staticmethod
    def _read_yaml(path: Path) -> Any:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    @classmethod
    def _metadata_payload(cls, path: Path) -> dict[str, Any]:
        payload = cls._read_yaml(path)
        if not isinstance(payload, dict):
            raise TypeError("metadata must be a mapping")
        # Runtime requirements are infrastructure data and are intentionally
        # kept outside the established RendererMetadata object contract.
        return {
            key: value
            for key, value in payload.items()
            if key not in {
                "requirements", "required_checkpoints", "required_loras",
                "required_vaes", "required_embeddings", "required_custom_nodes",
            }
        }

    def _validate_placeholders(self, workflow: Any, path: Path) -> None:
        placeholders = set(self._PLACEHOLDER_PATTERN.findall(json.dumps(workflow, ensure_ascii=False)))
        unknown = sorted(placeholders - self.SUPPORTED_PLACEHOLDERS)
        if unknown:
            formatted = ", ".join("{{" + item + "}}" for item in unknown)
            raise WorkflowPackageError(f"Unsupported workflow placeholders in {path}: {formatted}")
