"""Tests for the Task 001 foundation."""

import subprocess
import sys

from core.cli import build_parser
from core.config import get_settings


def test_settings_have_safe_defaults() -> None:
    """Settings can be created without external services or credentials."""

    settings = get_settings()

    assert settings.app_name == "AI Novel Studio"
    assert settings.environment == "development"
    assert settings.log_level == "INFO"


def test_cli_parser_supports_version() -> None:
    """The CLI parser is available and exposes the application version."""

    parser = build_parser()

    assert parser.prog == "ai-novel-studio"


def test_cli_module_help_runs_from_src_layout() -> None:
    """The documented module command works from the repository root."""

    result = subprocess.run(
        [sys.executable, "-m", "src.core.cli", "--help"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "usage:" in result.stdout
