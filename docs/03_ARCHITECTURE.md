# Current Architecture

Novel AI Studio is a layered runtime orchestrator:

```text
CLI → Application → Agents → Services → Models → Utilities
                         ↘ Providers
                         ↘ Renderer abstractions
```

The application loads split runtime configuration, creates providers through
`ProviderRegistry`, creates agents through `AgentRegistry`, and resolves image
renderers through `RendererManager` and `RendererResolver`.

Agents communicate through validated models and structured `AgentContext`.
Deterministic services remain the fallback implementation. Providers perform
model communication only. Renderer packages own backend workflows; the
application depends on the renderer interface rather than ComfyUI internals.

Character memory remains deterministic. Judge scoring is separate from
`JudgeDecisionEngine`, which owns the pipeline decision.
