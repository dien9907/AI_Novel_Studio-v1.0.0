"""Application configuration loaded from environment variables."""

from functools import lru_cache
import os
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class Settings(BaseModel):
    """Runtime settings for the foundation application."""

    model_config = ConfigDict(extra="ignore")

    app_name: str = "AI Novel Studio"
    environment: str = "development"
    project_root: Path = Field(default_factory=lambda: Path.cwd())
    log_level: str = "INFO"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached application settings."""

    return Settings(
        app_name=os.getenv("AI_NOVEL_STUDIO_APP_NAME", "AI Novel Studio"),
        environment=os.getenv("AI_NOVEL_STUDIO_ENVIRONMENT", "development"),
        project_root=Path(
            os.getenv("AI_NOVEL_STUDIO_PROJECT_ROOT", str(Path.cwd()))
        ),
        log_level=os.getenv("AI_NOVEL_STUDIO_LOG_LEVEL", "INFO"),
    )
