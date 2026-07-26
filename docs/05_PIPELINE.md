# Current Runtime Pipeline (Architecture Lock)

```text
EPUB/JSON → RuntimeConfiguration
         → AgentRegistry → selected Provider → PromptLoader-backed Agent
         → CharacterMemory
         → RendererManager → RendererResolver → package/environment validation
         → Renderer
         → JudgeAgent → JudgeDecisionEngine
         → PASS → VideoGenerator
```

`RenderPipeline` has no default construction path for the legacy story
services. Renderer validation completes before any backend request. The judge
returns only an assessment; the decision engine owns pipeline flow and retry or
manual-review outcomes.

Compatibility stage injection remains available to isolated tests and does not
form part of the production runtime contract.
