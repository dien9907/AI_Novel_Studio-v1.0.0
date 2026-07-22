"""Orchestration of the existing novel-to-video pipeline."""

from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Any

try:
    from ..models.image_generation import ImageGeneratorSettings
    from ..models.video_generation import VideoGeneratorSettings
    from ..services.character_memory import CharacterMemory
    from ..services.image_generator import ImageGenerator
    from ..services.prompt_generator import ProductionPromptGenerator
    from ..services.story_analyzer import StoryAnalyzer
    from ..services.storyboard_planner import StoryboardPlanner
    from ..services.video_generator import VideoGenerator
    from .pipeline import RenderResult
except ImportError:
    from src.models.image_generation import ImageGeneratorSettings
    from src.models.video_generation import VideoGeneratorSettings
    from src.services.character_memory import CharacterMemory
    from src.services.image_generator import ImageGenerator
    from src.services.prompt_generator import ProductionPromptGenerator
    from src.services.story_analyzer import StoryAnalyzer
    from src.services.storyboard_planner import StoryboardPlanner
    from src.services.video_generator import VideoGenerator
    from src.app.pipeline import RenderResult

logger = logging.getLogger(__name__)


class RenderPipeline:
    """Coordinate existing pipeline services without owning business logic."""

    def __init__(
        self,
        story_analyzer: Any | None = None,
        character_memory: Any | None = None,
        storyboard_planner: Any | None = None,
        prompt_generator: Any | None = None,
        image_generator: Any | None = None,
        video_generator: Any | None = None,
        output_directory: Path | str = Path("data"),
        workflow_path: Path | str = Path("workflow.json"),
        frame_rate: int = 24,
        image_duration: float = 2.0,
    ) -> None:
        """Initialize the pipeline with optional stage implementations."""

        self.story_analyzer = story_analyzer or StoryAnalyzer()
        self.character_memory = character_memory or CharacterMemory()
        self.storyboard_planner = storyboard_planner or StoryboardPlanner()
        self.prompt_generator = prompt_generator or ProductionPromptGenerator()
        self.image_generator = image_generator
        self.video_generator = video_generator
        self.output_directory = Path(output_directory)
        self.workflow_path = Path(workflow_path)
        self.frame_rate = frame_rate
        self.image_duration = image_duration

    def render(self, epub_path: Path | str) -> RenderResult:
        """Run each existing stage in order and return its outcome."""

        source = Path(epub_path)
        completed: list[str] = []
        analysis_path = self.output_directory / "story_analysis.json"
        try:
            analysis = self._run_stage(
                "story_analyzer",
                "character_memory",
                lambda: self.story_analyzer.analyze_file(source, analysis_path),
                analysis_path,
            )
            completed.append("story_analyzer")

            self._run_stage(
                "character_memory",
                "storyboard_planner",
                lambda: self.character_memory.update(analysis),
                getattr(self.character_memory, "storage_path", None),
            )
            completed.append("character_memory")

            storyboard = self._run_stage(
                "storyboard_planner",
                "prompt_generator",
                lambda: self.storyboard_planner.plan(analysis, self.character_memory),
                getattr(self.storyboard_planner, "storage_path", None),
            )
            completed.append("storyboard_planner")

            prompts = self._run_stage(
                "prompt_generator",
                "image_generator",
                lambda: self.prompt_generator.generate(storyboard, self.character_memory),
                getattr(self.prompt_generator, "storage_path", None),
            )
            completed.append("prompt_generator")

            self._run_stage(
                "image_generator",
                "video_generator",
                lambda: self._generate_images(prompts),
                None,
            )
            completed.append("image_generator")

            output_path = self._run_stage(
                "video_generator",
                None,
                lambda: self._generate_video(analysis.chapter_id),
                None,
            )
            completed.append("video_generator")
            return RenderResult(
                success=True,
                completed_stages=completed,
                output_path=output_path,
            )
        except Exception as error:
            failed_stage = self._next_stage(completed)
            logger.exception("Render pipeline failed at stage: %s", failed_stage)
            return RenderResult(
                success=False,
                completed_stages=completed,
                error=f"Render failed at {failed_stage}: {error}",
            )

    def _generate_images(self, prompts: Any) -> Any:
        if self.image_generator is None:
            self.image_generator = ImageGenerator(
                ImageGeneratorSettings(workflow_path=self.workflow_path)
            )
        return self.image_generator.generate(prompts)

    def _generate_video(self, chapter_id: str) -> Any:
        if self.video_generator is None:
            self.video_generator = VideoGenerator(
                VideoGeneratorSettings(
                    image_directory=Path("output/images"),
                    output_directory=self.output_directory / "videos",
                    frame_rate=self.frame_rate,
                    image_duration=self.image_duration,
                )
            )
        return self.video_generator.generate_chapter(chapter_id)

    @staticmethod
    def _run_stage(
        current_stage: str,
        next_stage: str | None,
        action: Any,
        output_path: Path | str | None,
    ) -> Any:
        """Run one stage while emitting consistent lifecycle logs."""

        started = time.perf_counter()
        logger.info(
            "START current_stage=%s next_stage=%s output_path=%s",
            current_stage,
            next_stage or "none",
            output_path or "pending",
        )
        try:
            result = action()
        except Exception:
            logger.exception(
                "END current_stage=%s next_stage=%s duration=%.3fs "
                "output_path=%s status=failed",
                current_stage,
                next_stage or "none",
                time.perf_counter() - started,
                output_path or "unavailable",
            )
            raise
        logger.info(
            "END current_stage=%s next_stage=%s duration=%.3fs output_path=%s",
            current_stage,
            next_stage or "none",
            time.perf_counter() - started,
            output_path or RenderPipeline._output_path(result),
        )
        return result

    @staticmethod
    def _output_path(result: Any) -> str:
        if isinstance(result, (str, Path)):
            return str(result)
        if isinstance(result, list) and result:
            return ",".join(str(path) for path in result)
        return "none"

    @staticmethod
    def _next_stage(completed: list[str]) -> str:
        stages = [
            "story_analyzer",
            "character_memory",
            "storyboard_planner",
            "prompt_generator",
            "image_generator",
            "video_generator",
        ]
        return stages[len(completed)] if len(completed) < len(stages) else "unknown"
