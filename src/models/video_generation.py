"""Pydantic models for video-generation configuration and results."""

from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel, Field


class VideoGeneratorSettings(BaseModel):
    """Configuration used by :class:`VideoGenerator`."""

    output_directory: Path = Path("output/videos")
    image_directory: Path = Path("output/images")
    frame_rate: int = Field(default=24, gt=0)
    image_duration: float = Field(default=2.0, gt=0)
    ffmpeg_path: str = "ffmpeg"

    @classmethod
    def from_env(cls) -> "VideoGeneratorSettings":
        """Load video-generation settings from environment variables."""

        return cls(
            output_directory=Path(os.getenv("OUTPUT_DIRECTORY", "output/videos")),
            image_directory=Path(os.getenv("IMAGE_DIRECTORY", "output/images")),
            frame_rate=int(os.getenv("FRAME_RATE", "24")),
            image_duration=float(os.getenv("IMAGE_DURATION", "2.0")),
            ffmpeg_path=os.getenv("FFMPEG_PATH", "ffmpeg"),
        )


class VideoGenerationResult(BaseModel):
    """Metadata returned after a video is assembled."""

    output_path: Path
    image_count: int = Field(ge=0)
    frame_rate: int = Field(gt=0)
    image_duration: float = Field(gt=0)
