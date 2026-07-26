"""Pydantic models for image-generation configuration and results."""

import os
from pathlib import Path

from pydantic import BaseModel, Field


class ImageGeneratorSettings(BaseModel):
    """Configuration for the ComfyUI image-generation backend."""

    comfyui_url: str = "http://127.0.0.1:8188"
    output_directory: Path = Path("output/images")
    workflow_path: Path = Path("workflow.json")
    request_timeout: float = Field(default=30.0, gt=0)
    poll_interval: float = Field(default=1.0, ge=0)
    generation_timeout: float = Field(default=120.0, gt=0)
    seed: int = 0
    steps: int = Field(default=30, gt=0)
    cfg: float = Field(default=6.0, ge=0)
    sampler: str = "DPM++ 2M"
    scheduler: str = "Karras"
    width: int = Field(default=1024, gt=0)
    height: int = Field(default=1536, gt=0)

    @classmethod
    def from_env(cls) -> "ImageGeneratorSettings":
        """Load image-generator settings from environment variables."""

        return cls(
            comfyui_url=os.getenv("COMFYUI_URL", "http://127.0.0.1:8188"),
            output_directory=Path(os.getenv("OUTPUT_DIRECTORY", "output/images")),
            workflow_path=Path(os.getenv("WORKFLOW_PATH", "workflow.json")),
        )


class ImageGenerationResult(BaseModel):
    """Result metadata for one generated image attempt."""

    shot_id: str
    output_path: Path | None = None
    success: bool
    error: str | None = None
