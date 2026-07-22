"""Tests for application-layer render orchestration."""

from pathlib import Path
from types import SimpleNamespace

from src.app.cli import build_parser
from src.app.render_pipeline import RenderPipeline


class Stage:
    """Small configurable fake stage used to verify orchestration order."""

    def __init__(self, name, calls, failure=None):
        self.name = name
        self.calls = calls
        self.failure = failure

    def _call(self, value=None):
        self.calls.append(self.name)
        if self.failure:
            raise RuntimeError(self.failure)
        return value

    def analyze_file(self, source, output):
        return self._call(SimpleNamespace(chapter_id="001"))

    def update(self, analysis):
        self._call()

    def plan(self, analysis, memory):
        return self._call(SimpleNamespace())

    def generate(self, storyboard, memory=None):
        return self._call(SimpleNamespace())

    def generate_chapter(self, chapter_id):
        return self._call(Path("output/videos/chapter_001.mp4"))

    def load(self):
        return []


def make_pipeline(calls, failure=None):
    return RenderPipeline(
        story_analyzer=Stage("story_analyzer", calls, failure if failure == "story_analyzer" else None),
        character_memory=Stage("character_memory", calls, failure if failure == "character_memory" else None),
        storyboard_planner=Stage("storyboard_planner", calls, failure if failure == "storyboard_planner" else None),
        prompt_generator=Stage("prompt_generator", calls, failure if failure == "prompt_generator" else None),
        image_generator=Stage("image_generator", calls, failure if failure == "image_generator" else None),
        video_generator=Stage("video_generator", calls, failure if failure == "video_generator" else None),
    )


def test_render_pipeline_executes_stages_in_order(tmp_path):
    calls = []
    result = make_pipeline(calls).render(tmp_path / "novel.epub")

    assert result.success is True
    assert calls == [
        "story_analyzer",
        "character_memory",
        "storyboard_planner",
        "prompt_generator",
        "image_generator",
        "video_generator",
    ]
    assert result.output_path == Path("output/videos/chapter_001.mp4")


def test_render_pipeline_stops_and_returns_descriptive_error(tmp_path):
    calls = []
    result = make_pipeline(calls, failure="prompt_generator").render(
        tmp_path / "novel.epub"
    )

    assert result.success is False
    assert calls == [
        "story_analyzer",
        "character_memory",
        "storyboard_planner",
        "prompt_generator",
    ]
    assert result.completed_stages == [
        "story_analyzer",
        "character_memory",
        "storyboard_planner",
    ]
    assert "prompt_generator" in result.error
    assert "Render failed at prompt_generator" in result.error


def test_cli_accepts_render_options():
    args = build_parser().parse_args(
        [
            "render",
            "novel.epub",
            "--output",
            "out",
            "--workflow",
            "wf.json",
            "--fps",
            "30",
            "--duration",
            "1.5",
        ]
    )

    assert args.command == "render"
    assert args.epub_path == Path("novel.epub")
    assert args.output == Path("out")
    assert args.workflow == Path("wf.json")
    assert args.fps == 30
    assert args.duration == 1.5
