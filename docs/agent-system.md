# Agent System

Agents have one responsibility: story analysis, storyboard planning, prompt
generation, visual-mode selection, or judging. They receive `AgentContext`,
never raw EPUB data. `JsonAgentRunner` parses provider output and validates it
with Pydantic; invalid output receives a bounded repair attempt.

Providers declare static `AgentCapability` values. `AgentSelector` applies a
named policy (`quality_first`, `speed_first`, `local_first`, `cloud_first`, or
`balanced`) and excludes unhealthy providers when possible. The deterministic
rule provider remains the backward-compatible fallback.

`AgentSession` can reuse bounded context for providers that declare long-context
support. Providers without that capability simply receive the current prompt.

Runtime construction is performed by `AgentRegistry`, which obtains providers
from `ProviderRegistry` and prompt versions from `PromptLoader`. Agents do not
construct providers directly.
