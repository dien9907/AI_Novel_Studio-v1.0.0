"""Schemas and value objects for renderer packages."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class RendererCapabilities(BaseModel):
    """Capabilities explicitly declared by a renderer package."""

    model_config = ConfigDict(extra="forbid")

    lora: bool = False
    ip_adapter: bool = False
    controlnet: bool = False
    hires_fix: bool = False


class RendererRequirements(BaseModel):
    """Runtime assets and nodes required by a renderer."""

    required_checkpoints: list[str] = Field(default_factory=list)
    required_loras: list[str] = Field(default_factory=list)
    required_vaes: list[str] = Field(default_factory=list)
    required_embeddings: list[str] = Field(default_factory=list)
    required_custom_nodes: list[str] = Field(default_factory=list)


class RendererParameter(BaseModel):
    """A renderer parameter with a runtime ID and friendly display name."""

    id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)


class RendererMetadata(BaseModel):
    """Validated contents of a renderer's ``metadata.yaml``."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    description: str = ""
    model: str = Field(min_length=1)
    recommended_genres: list[str] = Field(default_factory=list)
    supported_visual_modes: list[str] = Field(default_factory=list)
    default_resolution: dict[str, int] | list[int]
    default_steps: int = Field(gt=0)
    default_cfg: float = Field(ge=0)
    default_sampler: RendererParameter | str
    default_scheduler: RendererParameter | str
    supports: RendererCapabilities = Field(default_factory=RendererCapabilities)
    version: str = Field(min_length=1)
    author: str = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)


class PromptPreset(BaseModel):
    """Renderer-owned prompt additions loaded from ``prompt_preset.yaml``."""

    model_config = ConfigDict(extra="allow")

    positive_prefix: str = ""
    positive_suffix: str = ""
    negative_prefix: str = ""
    negative_suffix: str = ""
    quality_tags: list[str] = Field(default_factory=list)
    style_tags: list[str] = Field(default_factory=list)


class RendererPackage(BaseModel):
    """A fully loaded, validated renderer package."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    root: Path
    metadata: RendererMetadata
    workflow: dict[str, Any]
    prompt_preset: PromptPreset
    benchmark: dict[str, Any] | None = None
    preview_path: Path | None = None
    readme_path: Path
