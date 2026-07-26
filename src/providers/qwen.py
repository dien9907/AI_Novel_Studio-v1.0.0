"""Qwen provider backed by a local Ollama installation."""

from __future__ import annotations

from providers.ollama import OllamaProvider


class QwenProvider(OllamaProvider):
    """Use a locally hosted Qwen model through Ollama."""

    def __init__(self, model: str = "qwen2.5", base_url: str | None = None, timeout: float = 120.0) -> None:
        super().__init__(model=model, base_url=base_url, timeout=timeout)
