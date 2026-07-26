"""Application-boundary exception types."""


class PipelineError(RuntimeError):
    """Raised when application orchestration cannot complete."""


class AgentError(PipelineError):
    """Raised when an agent cannot produce a valid result."""


class ProviderError(PipelineError):
    """Raised when a configured provider cannot complete a request."""


class RendererError(PipelineError):
    """Raised when renderer resolution, validation, or execution fails."""


class JudgeError(PipelineError):
    """Raised when judge output cannot be produced or validated."""
