"""Build structured, bounded context for specialized AI agents."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from models.agent import AgentContext


class ContextBuilder:
    """Create agent context from validated application objects."""

    @staticmethod
    def build(
        *,
        chapter: Any = None,
        character_memory: Any = None,
        previous_scene: Any = None,
        previous_character_state: Any = None,
        world_information: Any = None,
        scene_metadata: Any = None,
        storyboard: Any = None,
        prompt: Any = None,
        rendered_image: Any = None,
        production_memory: Any = None,
    ) -> AgentContext:
        return AgentContext(
            chapter=ContextBuilder._dump(chapter) or {},
            character_memory=ContextBuilder._records(character_memory),
            previous_scene=ContextBuilder._dump(previous_scene),
            previous_character_state=ContextBuilder._dump(previous_character_state),
            scene_metadata=ContextBuilder._dump(scene_metadata),
            storyboard=ContextBuilder._dump(storyboard),
            prompt=ContextBuilder._dump(prompt),
            rendered_image=ContextBuilder._dump(rendered_image),
            world_information={
                **(ContextBuilder._dump(world_information) or {}),
                **({"production_memory": ContextBuilder._dump(production_memory)} if production_memory is not None else {}),
            },
        )

    @staticmethod
    def _dump(value: Any) -> dict[str, Any] | None:
        if value is None:
            return None
        if isinstance(value, BaseModel):
            return value.model_dump(mode="json")
        if isinstance(value, dict):
            return value
        if hasattr(value, "__dict__"):
            return dict(value.__dict__)
        return {"value": value}

    @staticmethod
    def _records(value: Any) -> list[dict[str, Any]]:
        if value is None:
            return []
        if hasattr(value, "load"):
            value = value.load()
        if not isinstance(value, (list, tuple)):
            value = [value]
        return [ContextBuilder._dump(item) or {} for item in value]
