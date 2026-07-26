"""DeepSeek-compatible API adapter."""

from __future__ import annotations

import os

from models.capability import AgentCapability, ProviderHealth
from providers.base import ProviderError
from providers.http import post_json


class DeepSeekProvider:
    """Communicate with the DeepSeek chat completion endpoint."""

    def __init__(self, api_key: str | None = None, model: str = "deepseek-chat", base_url: str = "https://api.deepseek.com", timeout: float = 60.0) -> None:
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.capabilities = AgentCapability(
            supports_json_mode=True, supports_long_context=True,
            supports_streaming=True, max_context_tokens=128000,
            estimated_latency=1.5, estimated_quality=0.85,
            estimated_cost=0.1,
        )
        self.health = ProviderHealth()

    def complete(self, prompt: str) -> str:
        if not self.api_key:
            raise ProviderError("DEEPSEEK_API_KEY is required for DeepSeekProvider")
        response = post_json(f"{self.base_url}/chat/completions", {"model": self.model, "messages": [{"role": "user", "content": prompt}], "response_format": {"type": "json_object"}}, headers={"Authorization": f"Bearer {self.api_key}"}, timeout=self.timeout)
        try:
            return response["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise ProviderError("DeepSeek response did not contain text") from error
    name = "deepseek"
