import json

from agents import JudgeAgent, PromptAgent, StoryAnalysisAgent, StoryboardAgent, VisualModeAgent
from models.agent import AgentContext, SceneMetadata
from models.story_analysis import ChapterInput
from providers.rule import RuleProvider
from services.context_builder import ContextBuilder
from services.prompt_store import PromptStore


def test_context_builder_keeps_structured_context():
    context = ContextBuilder.build(
        chapter=ChapterInput(chapter_id="001", title="Opening", paragraphs=["A door opened."]),
        character_memory=[{"id": "hero", "name": "Hero"}],
        scene_metadata=SceneMetadata(scene_id="001-01"),
    )

    assert context.chapter["chapter_id"] == "001"
    assert context.character_memory[0]["id"] == "hero"
    assert context.scene_metadata["visual_mode"] == "normal"


def test_story_analysis_agent_uses_rule_fallback():
    result = StoryAnalysisAgent().analyze(
        ChapterInput(chapter_id="001", title="Opening", paragraphs=["A hero entered the room."])
    )

    assert result.chapter_id == "001"
    assert result.title == "Opening"


def test_json_agent_repairs_invalid_provider_output(tmp_path):
    prompt_dir = tmp_path / "prompts"
    prompt_dir.mkdir()
    (prompt_dir / "story_analysis.md").write_text("Return StoryAnalysis.", encoding="utf-8")
    responses = iter(["not json", json.dumps({"chapter_id": "001", "title": "Okay", "summary": "s", "characters": [], "locations": [], "important_events": [], "emotional_flow": {"beginning": "a", "middle": "b", "ending": "c"}, "story_purpose": [], "scene_suggestions": []})])

    agent = StoryAnalysisAgent(
        provider=RuleProvider(lambda prompt: next(responses)),
        prompt_store=PromptStore(prompt_dir),
        max_attempts=2,
    )

    result = agent.run(AgentContext(chapter={"chapter_id": "001"}))
    assert result.title == "Okay"


def test_specialized_agents_have_validated_rule_fallbacks():
    scene = {"scene_id": "scene-1", "title": "A battle", "purpose": "combat", "location": "城", "emotion": "fear", "characters": [], "shots": []}
    metadata = VisualModeAgent().select(scene)
    judge = JudgeAgent().evaluate(rendered_image="image.png", prompt={}, storyboard={}, scene_metadata=metadata)

    assert metadata.visual_mode == "combat"
    assert judge.decision == "PASS"


def test_prompt_and_storyboard_agents_are_exposed():
    assert callable(PromptAgent().run)
    assert callable(StoryboardAgent().run)
