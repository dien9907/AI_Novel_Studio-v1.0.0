"""Bounded reusable context sessions for consecutive agent calls."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentSession:
    """Maintain bounded conversation context when a provider supports it."""

    lifetime_seconds: float = 900.0
    max_messages: int = 12
    created_at: float = field(default_factory=time.monotonic)
    messages: list[str] = field(default_factory=list)

    def active(self) -> bool:
        return (time.monotonic() - self.created_at) <= self.lifetime_seconds

    def prepare(self, provider: Any, prompt: str) -> str:
        if not self.active() or not getattr(provider.capabilities, "supports_long_context", False):
            return prompt
        history = "\n\n".join(self.messages[-self.max_messages :])
        return f"SESSION CONTEXT:\n{history}\n\n{prompt}" if history else prompt

    def remember(self, prompt: str, response: str) -> None:
        if self.active():
            self.messages.extend([f"USER: {prompt}", f"ASSISTANT: {response}"])
            del self.messages[:-self.max_messages]
