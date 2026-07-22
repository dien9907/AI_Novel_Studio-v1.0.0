"""Logging setup for command-line and library usage."""

import logging


def configure_logging(level: str = "INFO") -> None:
    """Configure a simple console logger for the application."""

    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        force=True,
    )

