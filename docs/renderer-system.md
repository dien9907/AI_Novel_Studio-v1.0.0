# Renderer System

Renderer packages live under `renderers/<immutable-id>/`. `WorkflowManager`
discovers and validates package data, including declared checkpoints, LoRAs,
VAEs, embeddings, and custom nodes. `validate_environment` produces a
human-readable failure before rendering when a declared dependency is absent.

The renderer metadata also declares capabilities and defaults. Renderer
selection is configuration-driven through `RendererResolver`; no provider or
renderer path is hardcoded into the pipeline. `WorkflowResolver` remains the
package-level resolver used by the renderer infrastructure.
