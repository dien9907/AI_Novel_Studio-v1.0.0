"""Gemini API adapter; provider communication only."""

from __future__ import annotations

import os

from models.capability import AgentCapability, ProviderHealth
from providers.base import ProviderError
from providers.http import post_json


class GeminiProvider:
    """Call a Gemini model without imposing business logic on agents."""

    def __init__(self, api_key: str | None = None, model: str = "gemini-2.0-flash", timeout: float = 60.0) -> None:
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = model
        self.timeout = timeout
        self.capabilities = AgentCapability(
            supports_vision=True, supports_json_mode=True,
            supports_long_context=True, supports_streaming=True,
            max_context_tokens=1_000_000, estimated_latency=1.0,
            estimated_quality=0.9, estimated_cost=0.1,
        )
        self.health = ProviderHealth()

    def complete(self, prompt: str) -> str:
        if not self.api_key:
            raise ProviderError("GEMINI_API_KEY is required for GeminiProvider")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        response = post_json(url, payload, timeout=self.timeout)
        try:
            return response["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError) as error:
            raise ProviderError("Gemini response did not contain text") from error
    name = "gemini"
