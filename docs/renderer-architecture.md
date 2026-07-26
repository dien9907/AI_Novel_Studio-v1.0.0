# Renderer Package Architecture

Novel AI Studio orchestrates rendering but does not own a particular model or
workflow. Renderer definitions live under `renderers/`, with one immutable
directory per renderer ID.

## Package contents

Each package contains `workflow.json`, `metadata.yaml`, `prompt_preset.yaml`,
and `README.md`. `benchmark.json` and `preview.png` are optional artifacts.
The workflow is the renderer's exported backend workflow and is never authored
by the application.

`metadata.yaml` declares model identity, defaults, supported visual modes,
recommended genres, version, author, and explicit capabilities (`lora`,
`ip_adapter`, `controlnet`, and `hires_fix`). `prompt_preset.yaml` owns
renderer-specific prefixes, suffixes, quality tags, and style tags.

## Loading and resolution

`WorkflowManager` discovers package directories, validates required files and
metadata, rejects unknown workflow placeholders, and loads package data into a
`RendererPackage` object. `WorkflowResolver` reads configuration such as:

```yaml
renderer:
  id: illustrious-xl-v1
```

and delegates package lookup to the manager. Renderer paths are not hardcoded
in the resolver.

Supported variables include `positive_prompt`, `negative_prompt`, `seed`,
`width`, `height`, `steps`, `cfg`, `sampler`, `scheduler`, and future
extensions for `checkpoint`, `lora`, `reference_image`, `control_image`, and
`ip_adapter`.

## Backend abstraction

The package contract does not assume ComfyUI. A future backend adapter can
consume the loaded workflow for ComfyUI, SwarmUI, InvokeAI, or another system.
The manager and resolver remain responsible only for package data and
selection; backend execution remains outside this infrastructure layer.

Renderer IDs are immutable. To publish a changed renderer, create a new ID
and package rather than overwriting an existing package.
