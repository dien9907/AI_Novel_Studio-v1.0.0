import json

import pytest

from models.agent import JudgeResult
from models.capability import AgentCapability
from models.renderer import RendererMetadata
from providers.qwen import QwenProvider
from providers.rule import RuleProvider
from services.agent_selection import AgentSelectionPolicy, AgentSelector
from services.agent_session import AgentSession
from services.judge_engine import JudgeDecisionEngine, JudgeThresholds
from services.production_memory import ProductionMemory
from services.prompt_loader import PromptLoader
from services.provider_health import ProviderHealthTracker
from services.visual_mode_library import VisualModeLibrary
from services.workflow_manager import WorkflowManager, WorkflowPackageError


class Candidate:
    def __init__(self, name, quality, latency, local):
        self.name = name
        self.capabilities = AgentCapability(
            estimated_quality=quality,
            estimated_latency=latency,
            supports_local_execution=local,
            supports_long_context=True,
        )


def test_selector_uses_declared_capabilities_and_policy():
    fast = Candidate("fast", 0.7, 0.1, False)
    quality = Candidate("quality", 0.95, 2.0, False)

    assert AgentSelector().select([fast, quality], AgentSelectionPolicy.quality_first).name == "quality"
    assert AgentSelector().select([fast, quality], AgentSelectionPolicy.speed_first).name == "fast"


def test_agent_capability_is_static_and_qwen_is_exposed():
    provider = QwenProvider()
    assert provider.capabilities.supports_local_execution is True
    assert provider.name == "ollama"


def test_agent_session_reuses_context_only_when_supported():
    provider = Candidate("long", 0.5, 1, False)
    session = AgentSession()
    session.remember("one", "two")

    assert "ASSISTANT: two" in session.prepare(provider, "next")
    provider.capabilities.supports_long_context = False
    assert session.prepare(provider, "next") == "next"


def test_prompt_loader_supports_versions_and_legacy_assets(tmp_path):
    versioned = tmp_path / "story_analysis"
    versioned.mkdir()
    (versioned / "v1.md").write_text("one", encoding="utf-8")
    (versioned / "v2.md").write_text("two", encoding="utf-8")
    loader = PromptLoader(tmp_path)

    assert loader.load("story_analysis", "v2") == "two"
    assert loader.available_versions("story_analysis") == ["v1", "v2"]


def test_judge_decision_is_deterministic():
    engine = JudgeDecisionEngine(JudgeThresholds())
    result = JudgeResult(
        overall_score=0.75, character_score=1, scene_score=1, camera_score=1,
        emotion_score=1, continuity_score=1, technical_score=1,
        prompt_coverage_score=1, decision="PASS",
    )
    assert engine.decide(result) == "REGENERATE_PROMPT"


def test_production_memory_is_deterministic_and_persistent(tmp_path):
    memory = ProductionMemory(tmp_path / "memory.json")
    memory.record_judge_failure({"scene": "1", "issue": "drift"})
    memory.record_successful_prompt({"shot": "1"})
    memory.record_renderer("renderer-v1")
    memory.record_retry({"scene": "1", "attempt": 1})
    memory.record_visual_mode({"scene": "1", "mode": "combat"})
    memory.record_character_drift({"scene": "1", "character": "hero"})
    memory.save()

    restored = ProductionMemory(tmp_path / "memory.json")
    restored.load()
    assert restored.context()["renderer_history"] == ["renderer-v1"]
    assert restored.context()["judge_failures"][0]["issue"] == "drift"


def test_provider_health_temporarily_marks_provider_unavailable():
    tracker = ProviderHealthTracker(failure_threshold=2)
    tracker.record_error("qwen")
    health = tracker.record_error("qwen", timeout=True)
    assert health.availability is False
    assert health.timeout_count == 1


def test_visual_mode_library_is_data_driven():
    preset = VisualModeLibrary().load("combat")
    assert preset.name == "combat"
    assert preset.motion == "dynamic"


def test_renderer_environment_validation_reports_missing_dependencies():
    metadata = {"required_checkpoints": ["model.safetensors"]}

    with pytest.raises(WorkflowPackageError, match="checkpoint"):
        WorkflowManager().validate_environment(metadata, {"checkpoints": []})
