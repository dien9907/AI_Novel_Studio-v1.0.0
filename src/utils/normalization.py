"""Reusable text normalization helpers."""

from __future__ import annotations

import re
import unicodedata


def normalize_name(name: str) -> str:
    """Normalize a character name for accent- and case-insensitive matching.

    Args:
        name: Character name to normalize.

    Returns:
        Lowercase, accent-free, whitespace-normalized name.
    """

    decomposed = unicodedata.normalize("NFKD", name)
    without_marks = "".join(
        character for character in decomposed if not unicodedata.combining(character)
    )
    return " ".join(without_marks.casefold().split())


def name_to_id(name: str) -> str:
    """Create a stable JSON-friendly identifier from a character name."""

    normalized = normalize_name(name)
    identifier = re.sub(r"[^a-z0-9]+", "_", normalized).strip("_")
    return identifier or "character"
