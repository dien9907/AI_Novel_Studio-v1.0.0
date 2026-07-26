"""Orchestration of the existing novel-to-video pipeline."""

from __future__ import annotations

import logging
import json
import time
from pathlib import Path
from typing import Any

from agents.registry import AgentRegistry
from app.pipeline import RenderResult
from core.exceptions import PipelineError
from core.runtime_config import RuntimeConfiguration
from models.judge import JudgeAssessment
from models.story_analysis import ChapterInput
from models.video_generation import VideoGeneratorSettings
from services.character_memory import CharacterMemory
from services.epub_importer import EpubImporter
from services.judge_engine import JudgeDecisionEngine, JudgeThresholds
from services.provider_registry import ProviderRegistry
from services.renderer_manager import RendererManager
from services.renderer_resolver import RendererResolver
from services.video_generator import VideoGenerator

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
        epub_importer: Any | None = None,
        renderer: Any | None = None,
        agent_registry: AgentRegistry | None = None,
        judge_decision_engine: JudgeDecisionEngine | None = None,
        runtime_configuration: RuntimeConfiguration | None = None,
        renderer_manager: RendererManager | None = None,
        renderer_resolver: RendererResolver | None = None,
    ) -> None:
        """Initialize the pipeline with optional stage implementations."""

        self.epub_importer = epub_importer or EpubImporter()
        self.character_memory = character_memory or CharacterMemory()
        self.renderer = renderer or image_generator
        self.video_generator = video_generator
        self.output_directory = Path(output_directory)
        self.workflow_path = Path(workflow_path)
        self.frame_rate = frame_rate
        self.image_duration = image_duration
        self.runtime_configuration = runtime_configuration or RuntimeConfiguration()
        self._legacy_stages = any(
            stage is not None
            for stage in (story_analyzer, storyboard_planner, prompt_generator, image_generator)
        )
        self.agent_registry = agent_registry or AgentRegistry(
            self.runtime_configuration,
            ProviderRegistry(self.runtime_configuration),
        )
        if not self._legacy_stages:
            self.story_analysis_agent = self.agent_registry.create("story_analysis")
            self.storyboard_agent = self.agent_registry.create("storyboard")
            self.prompt_agent = self.agent_registry.create("prompt_generation")
            self.judge_agent = self.agent_registry.create("judge")
        else:
            self.story_analyzer = story_analyzer
            self.storyboard_planner = storyboard_planner
            self.prompt_generator = prompt_generator
        thresholds = self.runtime_configuration.judge_thresholds()
        self.judge_decision_engine = judge_decision_engine or JudgeDecisionEngine(
            thresholds=JudgeThresholds(**thresholds)
        )
        self.renderer_manager = renderer_manager or RendererManager(
            environment=self.runtime_configuration.renderer_environment()
        )
        self.renderer_resolver = renderer_resolver or RendererResolver(
            self.renderer_manager, self.runtime_configuration
        )

    def render(self, epub_path: Path | str) -> RenderResult:
        """Run each existing stage in order and return its outcome."""

        source = Path(epub_path)
        completed: list[str] = []
        rendered_images: list[Path] = []
        analysis_path = self.output_directory / "story_analysis.json"
        source_path = source
        try:
            if source.suffix.lower() == ".epub":
                chapter_path = self.output_directory / "chapter.json"
                source_path = self._run_stage(
                    "epub_importer",
                    "story_analyzer",
                    lambda: self.epub_importer.import_file(source, chapter_path),
                    chapter_path,
                )
                completed.append("epub_importer")
            analysis = self._run_stage("story_analyzer", "character_memory", lambda: self._analyze(source_path, analysis_path), analysis_path)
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
                lambda: self._plan_storyboard(analysis),
                getattr(getattr(self, "storyboard_planner", None), "storage_path", None),
            )
            completed.append("storyboard_planner")

            prompts = self._run_stage(
                "prompt_generator",
                "image_generator",
                lambda: self._generate_prompts(storyboard),
                getattr(getattr(self, "prompt_generator", None), "storage_path", None),
            )
            completed.append("prompt_generator")

            rendered_images = self._run_stage(
                "image_generator",
                "judge",
                lambda: self._generate_images(prompts),
                None,
            )
            if not rendered_images:
                logger.error("Image generation produced zero images; stopping pipeline")
                raise PipelineError("Image generation produced zero images")
            completed.append("image_generator")

            if not self._legacy_stages:
                assessment = self._run_stage(
                    "judge",
                    "decision_engine",
                    lambda: self._assess(rendered_images, prompts, storyboard),
                    None,
                )
                completed.append("judge")
                decision = self._run_stage(
                    "decision_engine",
                    "video_generator",
                    lambda: self.judge_decision_engine.decide(assessment),
                    None,
                )
                if decision != "PASS":
                    if decision == "MANUAL_REVIEW":
                        raise RuntimeError("Judge decision requires manual review")
                    if decision == "REGENERATE_PROMPT":
                        prompts = self._run_stage("prompt_generator", "image_generator", lambda: self._generate_prompts(storyboard), None)
                    rendered_images = self._run_stage("image_generator", "judge", lambda: self._generate_images(prompts), None)
                    if not rendered_images:
                        logger.error("Image generation produced zero images; stopping pipeline")
                        raise PipelineError("Image generation produced zero images")
                    assessment = self._run_stage("judge", "decision_engine", lambda: self._assess(rendered_images, prompts, storyboard), None)
                    decision = self._run_stage("decision_engine", "video_generator", lambda: self.judge_decision_engine.decide(assessment), None)
                    if decision != "PASS":
                        raise RuntimeError(f"Judge decision: {decision}")
                completed.append("decision_engine")

            output_path = self._run_stage(
                "video_generator",
                None,
                lambda: self._generate_video(analysis.chapter_id, rendered_images),
                None,
            )
            completed.append("video_generator")
            return RenderResult(
                success=True,
                images=rendered_images,
                completed_stages=completed,
                output_path=output_path,
            )
        except Exception as error:
            failed_stage = self._next_stage(completed, source.suffix.lower() == ".epub")
            return RenderResult(
                success=False,
                images=rendered_images,
                completed_stages=completed,
                error=f"Render failed at {failed_stage}: {error}",
            )

    def _generate_images(self, prompts: Any) -> Any:
        if self.renderer is None:
            self.renderer = self.renderer_resolver.resolve()
        return self.renderer.generate(prompts)

    def _analyze(self, source_path: Path, output_path: Path) -> Any:
        if self._legacy_stages:
            return self.story_analyzer.analyze_file(source_path, output_path)
        chapter = ChapterInput.model_validate(json.loads(source_path.read_text(encoding="utf-8")))
        analysis = self.story_analysis_agent.analyze(chapter)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(analysis.model_dump_json(indent=2) + "\n", encoding="utf-8")
        return analysis

    def _plan_storyboard(self, analysis: Any) -> Any:
        if self._legacy_stages:
            return self.storyboard_planner.plan(analysis, self.character_memory)
        return self.storyboard_agent.plan(analysis, self.character_memory)

    def _generate_prompts(self, storyboard: Any) -> Any:
        if self._legacy_stages:
            return self.prompt_generator.generate(storyboard, self.character_memory)
        return self.prompt_agent.generate(storyboard, self.character_memory)

    def _assess(self, rendered: Any, prompts: Any, storyboard: Any) -> JudgeAssessment:
        return self.judge_agent.evaluate(
            rendered_image=[str(path) for path in rendered] if isinstance(rendered, list) else rendered,
            prompt=prompts.model_dump(mode="json") if hasattr(prompts, "model_dump") else prompts,
            storyboard=storyboard.model_dump(mode="json") if hasattr(storyboard, "model_dump") else storyboard,
            character_memory=[record.model_dump(mode="json") for record in self.character_memory.load()],
        )

    def _generate_video(self, chapter_id: str, images: list[Path]) -> Any:
        if self.video_generator is None:
            self.video_generator = VideoGenerator(
                VideoGeneratorSettings(
                    image_directory=Path("output/images"),
                    output_directory=self.output_directory / "videos",
                    frame_rate=self.frame_rate,
                    image_duration=self.image_duration,
                )
            )
        return self.video_generator.generate_images(images, chapter_id)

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
                "output_path=%s status=failed result=error",
                current_stage,
                next_stage or "none",
                time.perf_counter() - started,
                output_path or "unavailable",
            )
            raise
        logger.info(
            "END current_stage=%s next_stage=%s duration=%.3fs output_path=%s status=success result=complete",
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
    def _next_stage(completed: list[str], has_importer: bool = False) -> str:
        if has_importer and "epub_importer" not in completed:
            return "epub_importer"
        stages = [
            "story_analyzer",
            "character_memory",
            "storyboard_planner",
            "prompt_generator",
            "image_generator",
            "video_generator",
        ]
        completed_pipeline_stages = len(completed) - (1 if has_importer and "epub_importer" in completed else 0)
        return stages[completed_pipeline_stages] if completed_pipeline_stages < len(stages) else "unknown"
