"""Provider capability and health contracts."""

from pydantic import BaseModel, Field


class AgentCapability(BaseModel):
    """Static capabilities declared by a provider implementation."""

    supports_text: bool = True
    supports_image: bool = False
    supports_vision: bool = False
    supports_json_mode: bool = False
    supports_long_context: bool = False
    supports_streaming: bool = False
    supports_function_calling: bool = False
    supports_local_execution: bool = False
    max_context_tokens: int = Field(default=0, ge=0)
    estimated_latency: float = Field(default=0, ge=0)
    estimated_quality: float = Field(default=0, ge=0, le=1)
    estimated_cost: float = Field(default=0, ge=0)


class ProviderHealth(BaseModel):
    """Deterministic runtime health counters for provider selection."""

    availability: bool = True
    error_count: int = 0
    timeout_count: int = 0
    average_latency: float = 0
    last_successful_request: str | None = None
