"""Specialized scene-dependent visual mode agent."""

from __future__ import annotations

from typing import Any

from models.agent import AgentContext, SceneMetadata
from services.agent_runner import JsonAgentRunner
from services.context_builder import ContextBuilder
from services.prompt_loader import PromptLoader
from services.visual_mode_library import VisualModeLibrary


class VisualModeAgent:
    """Select scene feeling without changing the renderer's art style."""

    def __init__(self, provider: Any | None = None, prompt_store: PromptLoader | None = None, library: VisualModeLibrary | None = None, max_attempts: int = 2) -> None:
        self.runner = JsonAgentRunner(
            provider, "visual_mode", SceneMetadata, prompt_store, max_attempts,
            rule_fallback=lambda context: self._rule_select(context),
        ) if provider else None
        self.library = library or VisualModeLibrary()

    def run(self, context: AgentContext) -> SceneMetadata:
        if self.runner:
            return self.runner.run(context)
        scene = context.scene_metadata or context.chapter
        text = " ".join(str(scene.get(key, "")) for key in ("title", "purpose", "emotion")).lower()
        mode = "normal"
        if any(word in text for word in ("fight", "battle", "combat", "attack")):
            mode = "combat"
        elif any(word in text for word in ("dream", "nightmare")):
            mode = "dream"
        elif any(word in text for word in ("love", "romance", "kiss")):
            mode = "romance"
        elif any(word in text for word in ("memory", "flashback", "remember")):
            mode = "flashback"
        preset = self.library.load(mode)
        return SceneMetadata(
            scene_id=str(scene.get("scene_id", "scene-unknown")),
            visual_mode=preset.name,
            camera_intensity=preset.camera_intensity,
            motion=preset.motion,
            lighting=preset.lighting,
            contrast=preset.contrast,
            effects=preset.effects,
            composition=", ".join(preset.composition_hints),
        )

    def _rule_select(self, context: AgentContext) -> SceneMetadata:
        original = self.runner
        self.runner = None
        try:
            return self.run(context)
        finally:
            self.runner = original

    def select(self, scene: Any, **context: Any) -> SceneMetadata:
        return self.run(ContextBuilder.build(chapter=scene, scene_metadata=scene, **context))
