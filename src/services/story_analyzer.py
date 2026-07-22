"""Orchestration service for chapter story analysis."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

try:
    from ..models.story_analysis import ChapterInput, StoryAnalysis
    from .extractors import (
        CharacterExtractor,
        EmotionAnalyzer,
        EventExtractor,
        LocationExtractor,
        PurposeAnalyzer,
        SceneSplitter,
        SummaryGenerator,
    )
except ImportError:
    from models.story_analysis import ChapterInput, StoryAnalysis
    from services.extractors import (
        CharacterExtractor,
        EmotionAnalyzer,
        EventExtractor,
        LocationExtractor,
        PurposeAnalyzer,
        SceneSplitter,
        SummaryGenerator,
    )


class StoryAnalyzer:
    """Coordinate replaceable analysis components into one story analysis."""

    def __init__(
        self,
        character_extractor: CharacterExtractor | None = None,
        location_extractor: LocationExtractor | None = None,
        event_extractor: EventExtractor | None = None,
        emotion_analyzer: EmotionAnalyzer | None = None,
        purpose_analyzer: PurposeAnalyzer | None = None,
        scene_splitter: SceneSplitter | None = None,
        summary_generator: SummaryGenerator | None = None,
    ) -> None:
        """Create an analyzer with optional replaceable components."""

        self.character_extractor = character_extractor or CharacterExtractor()
        self.location_extractor = location_extractor or LocationExtractor()
        self.event_extractor = event_extractor or EventExtractor()
        self.emotion_analyzer = emotion_analyzer or EmotionAnalyzer()
        self.purpose_analyzer = purpose_analyzer or PurposeAnalyzer()
        self.scene_splitter = scene_splitter or SceneSplitter(self.emotion_analyzer)
        self.summary_generator = summary_generator or SummaryGenerator()

    def analyze(self, chapter: ChapterInput) -> StoryAnalysis:
        """Orchestrate component analysis for one validated chapter."""

        paragraphs = chapter.text_paragraphs()
        text = " ".join(paragraphs)
        characters = self.character_extractor.extract(text)
        locations = self.location_extractor.extract(text)
        return StoryAnalysis(
            chapter_id=chapter.chapter_id,
            title=chapter.title,
            summary=self.summary_generator.generate(paragraphs),
            characters=characters,
            locations=locations,
            important_events=self.event_extractor.extract(paragraphs),
            emotional_flow=self.emotion_analyzer.analyze(text),
            story_purpose=self.purpose_analyzer.analyze(text),
            scene_suggestions=self.scene_splitter.split(paragraphs, characters, locations),
        )

    def analyze_file(self, input_path: Path, output_path: Path) -> StoryAnalysis:
        """Read, analyze, and serialize one chapter JSON file."""

        try:
            payload: Any = json.loads(input_path.read_text(encoding="utf-8"))
            chapter = ChapterInput.model_validate(payload)
        except (json.JSONDecodeError, ValidationError) as error:
            raise ValueError(f"Invalid chapter input: {input_path}") from error

        analysis = self.analyze(chapter)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            analysis.model_dump_json(indent=2) + "\n",
            encoding="utf-8",
        )
        return analysis
