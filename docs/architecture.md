# Current Runtime Architecture (Architecture Lock)

The default production runtime uses one authoritative path:

```text
RuntimeConfiguration
  → ProviderRegistry / AgentSelectionPolicy
  → AgentRegistry
  → PromptLoader-backed agents
  → RendererManager / RendererResolver validation
  → Renderer
  → JudgeAgent → JudgeDecisionEngine
  → PASS → VideoGenerator
```

Providers communicate with models only. Agents communicate through validated
models and structured context. Legacy deterministic services remain available
only as compatibility fallbacks for isolated tests; the default pipeline does
not construct them directly.
