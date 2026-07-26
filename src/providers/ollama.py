"""Local Ollama adapter for Qwen and other locally hosted models."""

from __future__ import annotations

import os

from models.capability import AgentCapability, ProviderHealth
from providers.http import post_json


class OllamaProvider:
    """Use an Ollama model such as Qwen through its local HTTP API."""

    def __init__(self, model: str = "qwen2.5", base_url: str | None = None, timeout: float = 120.0) -> None:
        self.model = model
        self.base_url = (base_url or os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")).rstrip("/")
        self.timeout = timeout
        self.capabilities = AgentCapability(
            supports_json_mode=True, supports_long_context=True,
            supports_local_execution=True, max_context_tokens=128000,
            estimated_latency=2.0, estimated_quality=0.75,
        )
        self.health = ProviderHealth()

    def complete(self, prompt: str) -> str:
        response = post_json(f"{self.base_url}/api/generate", {"model": self.model, "prompt": prompt, "stream": False}, timeout=self.timeout)
        return str(response.get("response", ""))
    name = "ollama"
