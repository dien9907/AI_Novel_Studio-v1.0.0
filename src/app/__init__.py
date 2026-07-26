"""Application-layer orchestration for the novel rendering pipeline."""

from app.pipeline import RenderResult
from app.render_pipeline import RenderPipeline

__all__ = ["RenderPipeline", "RenderResult"]
