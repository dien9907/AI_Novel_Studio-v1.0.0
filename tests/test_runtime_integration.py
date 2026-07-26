import json
from pathlib import Path

from app.render_pipeline import RenderPipeline
from agents import AgentRegistry, JudgeAgent
from core.runtime_config import RuntimeConfiguration
from models.agent import AgentContext
from models.judge import JudgeAssessment
from models.prompt import PromptCollection
from models.story_analysis import EmotionalFlow, StoryAnalysis
from models.storyboard import Storyboard
from services.agent_selection import AgentSelectionPolicy
from services.judge_engine import JudgeDecisionEngine
from services.prompt_loader import PromptLoader
from services.provider_registry import ProviderRegistry
from services.renderer_manager import RendererManager
from services.renderer_resolver import RendererResolver


def write_runtime_config(root: Path) -> RuntimeConfiguration:
    config = root / "configs"
    config.mkdir()
    (config / "providers.yaml").write_text(
        "providers:\n  - id: rule\n    enabled: true\n", encoding="utf-8"
    )
    (config / "renderers.yaml").write_text(
        "renderers:\n  directory: renderers\n", encoding="utf-8"
    )
    (config / "visual_modes.yaml").write_text(
        "visual_modes:\n  directory: visual_modes\n", encoding="utf-8"
    )
    (config / "pipeline.yaml").write_text(
        "pipeline:\n  prompts_directory: prompts\n  prompt_versions:\n    judge: v1\n  agent_policies:\n    judge: quality_first\n", encoding="utf-8"
    )
    return RuntimeConfiguration(config)


def test_runtime_configuration_drives_provider_registry_and_agent_creation(tmp_path):
    configuration = write_runtime_config(tmp_path)
    providers = ProviderRegistry(configuration)
    agents = AgentRegistry(configuration, providers)

    assert providers.get("rule").name == "rule"
    judge = agents.create("judge")
    assert isinstance(judge, JudgeAgent)
    assert isinstance(judge.runner.prompt_store, PromptLoader)
    assert providers.select("judge").name == "rule"


def test_renderer_resolver_uses_configured_manager(tmp_path):
    configuration = write_runtime_config(tmp_path)

    class FakeWorkflowManager:
        renderers_directory = Path("unused")

        def resolve(self, renderer_id):
            assert renderer_id == "renderer-v1"
            return object()

        def validate_environment(self, package, environment):
            return None

    class FakeManager(RendererManager):
        def __init__(self):
            self.workflow_manager = FakeWorkflowManager()
            self.environment = {}

        def create(self, package):
            return "renderer-instance"

    configuration.renderers["renderers"]["id"] = "renderer-v1"
    resolver = RendererResolver(FakeManager(), configuration)

    assert resolver.resolve() == "renderer-instance"
    assert resolver.manager.workflow_manager.renderers_directory == Path("renderers")


def test_judge_agent_produces_assessment_and_engine_owns_decision():
    assessment = JudgeAgent().run(AgentContext())

    assert isinstance(assessment, JudgeAssessment)
    assert "decision" not in assessment.model_dump()
    assert JudgeDecisionEngine().decide(assessment) == "PASS"


def test_default_pipeline_uses_registry_renderer_and_judge_boundaries(tmp_path):
    configuration = write_runtime_config(tmp_path)
    configuration.renderers["renderers"]["id"] = "runtime-renderer"

    class FakeAgent:
        def __init__(self, value):
            self.value = value

        def analyze(self, chapter):
            return self.value

        def plan(self, analysis, memory):
            return self.value

        def generate(self, storyboard, memory):
            return self.value

        def evaluate(self, **kwargs):
            return self.value

    analysis = StoryAnalysis(
        chapter_id="chapter-1", title="Chapter", summary="Summary",
        characters=[], locations=[], important_events=[],
        emotional_flow=EmotionalFlow(beginning="calm", middle="calm", ending="calm"),
        story_purpose=[], scene_suggestions=[],
    )

    class FakeRegistry:
        def __init__(self):
            self.created = []
            self.values = {
                "story_analysis": FakeAgent(analysis),
                "storyboard": FakeAgent(Storyboard(chapter_id="chapter-1", scenes=[])),
                "prompt_generation": FakeAgent(PromptCollection(chapter_id="chapter-1", prompts=[])),
                "judge": FakeAgent(JudgeAgent().run(AgentContext())),
            }

        def create(self, name):
            self.created.append(name)
            return self.values[name]

    class FakeRenderer:
        def generate(self, prompts):
            return [tmp_path / "rendered.png"]

    class FakeManager(RendererManager):
        def __init__(self):
            self.loaded = 0
            self.created = 0
            self.workflow_manager = type("Workflow", (), {"renderers_directory": Path("renderers")})()
            self.environment = {}

        def load(self, path):
            self.loaded += 1
            return object()

        def create(self, package):
            self.created += 1
            return FakeRenderer()

    class FakeVideo:
        def generate_images(self, images, chapter_id):
            return tmp_path / "video.mp4"

    registry = FakeRegistry()
    manager = FakeManager()
    source = tmp_path / "chapter.json"
    source.write_text(json.dumps({"chapter_id": "chapter-1", "title": "Chapter", "paragraphs": ["Text"]}), encoding="utf-8")

    result = RenderPipeline(
        runtime_configuration=configuration,
        agent_registry=registry,
        renderer_manager=manager,
        character_memory=type("Memory", (), {"load": lambda self: [], "update": lambda self, analysis: []})(),
        video_generator=FakeVideo(),
        output_directory=tmp_path / "output",
    ).render(source)

    assert result.success is True
    assert registry.created == ["story_analysis", "storyboard", "prompt_generation", "judge"]
    assert manager.loaded == 1
    assert manager.created == 1
    assert "judge" in result.completed_stages
    assert "decision_engine" in result.completed_stages
