"""Location extraction component."""

from __future__ import annotations

import re

try:
    from ...models.story_analysis import LocationAnalysis
except ImportError:
    from models.story_analysis import LocationAnalysis


class LocationExtractor:
    """Extract locations introduced by common location prepositions."""

    _LOCATION_PATTERN = re.compile(
        r"\b(?:in|at|inside|near|from|toward|within|ở|tại|trong|gần)\s+"
        r"([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ' -]{1,40})",
        re.IGNORECASE,
    )

    def extract(self, text: str) -> list[LocationAnalysis]:
        """Extract locations from chapter text."""

        locations: list[LocationAnalysis] = []
        for match in self._LOCATION_PATTERN.findall(text):
            name = re.split(r"[,.!?;:]", match)[0].strip()
            name = " ".join(name.split()[:5])
            if name and name.lower() not in {item.name.lower() for item in locations}:
                locations.append(LocationAnalysis(name=name))
        return locations or [LocationAnalysis(name="Unspecified location")]
