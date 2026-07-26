# Configuration

Configuration is split into focused files:

- `configs/providers.yaml` — enabled provider identities
- `configs/renderers.yaml` — renderer package directory
- `configs/visual_modes.yaml` — visual-mode asset directory
- `configs/pipeline.yaml` — prompt versions and agent selection policies

Prompt assets are versioned under `prompts/<agent>/vN.md`. Older versions are
never overwritten. `PromptLoader` can select a configured version and falls
back to the v1 flat assets for compatibility.
