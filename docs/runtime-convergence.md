# Runtime Convergence Summary

The architecture lock establishes one production execution path:

```text
Configuration → Registry → Selection Policy → PromptLoader → Renderer
→ Judge → Decision Engine → Pipeline
```

Migration changes:

- The default `RenderPipeline` obtains story, storyboard, prompt, and judge
  execution through `AgentRegistry`.
- The default judge stage is followed by `JudgeDecisionEngine`; the agent does
  not choose pipeline decisions.
- Renderer resolution always uses `RendererManager.load()`, including package
  and environment dependency validation, before renderer creation.
- Judge thresholds are loaded from `configs/pipeline.yaml`.
- Application boundary exceptions include `PipelineError`, `AgentError`, and
  `ProviderError` alongside `RendererError` and `JudgeError`.

The older numbered planning documents are archived references and are not
runtime contracts. Current behavior is documented in `architecture.md` and
`05_PIPELINE.md`.
