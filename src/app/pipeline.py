"""Application-layer result contracts."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class RenderResult(BaseModel):
    """Result returned by an application render orchestration run."""

    success: bool
    images: list[Path] = Field(default_factory=list)
    completed_stages: list[str] = Field(default_factory=list)
    output_path: Path | None = None
    error: str | None = None
