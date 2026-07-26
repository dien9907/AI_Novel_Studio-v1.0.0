"""Benchmark result contract for data-driven renderer comparison."""

from pydantic import BaseModel, Field


class BenchmarkResult(BaseModel):
    renderer: str
    provider: str
    judge_version: str
    average_score: float = Field(ge=0, le=1)
    generation_time: float = Field(ge=0)
    memory_usage: float = Field(ge=0)
    retry_count: int = Field(ge=0)
