# AI Novel Studio

![CI](https://github.com/<OWNER>/<REPOSITORY>/actions/workflows/ci.yml/badge.svg)

Version 2.0.0

Local orchestration pipeline that transforms novel content into structured
cinematic production data. Runtime configuration, provider selection, renderer
resolution, versioned prompts, validation, and deterministic fallbacks are
active.

## Requirements

- Python 3.11+

## Installation

Create and activate a virtual environment, then install the project with its
development tools:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Running

```powershell
ai-novel-studio
```

The CLI supports chapter analysis and rendering. Rendering is selected through
the renderer abstraction; ComfyUI remains a backend implementation.

## Runtime architecture

Runtime configuration is loaded from `configs/providers.yaml`,
`configs/renderers.yaml`, `configs/visual_modes.yaml`, and
`configs/pipeline.yaml`. Agents are created through the provider registry and
use versioned prompt assets through `PromptLoader`.

Renderer packages are resolved by `RendererManager` and `RendererResolver`.
Judge scoring is separate from deterministic decisions through
`JudgeDecisionEngine`.

## Compatibility service APIs

The deterministic service APIs below remain available for isolated compatibility
use. They are not the production render path; production execution enters
through `RenderPipeline` and `AgentRegistry`.

Direct chapter analysis remains available for compatibility tooling:

```powershell
python -m src.core.cli analyze chapter_001.json
```

Use a custom output path when needed:

```powershell
python -m src.core.cli analyze chapter_001.json --output output/story_analysis.json
```

The analyzer returns chapter summary, characters, locations, important events,
emotional flow, story purpose, and cinematic scene suggestions. It does not
generate prompts, images, or storyboards.

## Compatibility storyboard API

`StoryboardPlanner` is retained as an internal deterministic compatibility
service. Production storyboard execution uses the registered storyboard agent.

```python
from pathlib import Path

from src.services.storyboard_planner import StoryboardPlanner

planner = StoryboardPlanner(Path("data/storyboard.json"))
planner.plan_files(
    Path("story_analysis.json"),
    Path("data/characters.json"),
)
planner.save()
```

The planner creates scenes, supported shot types, camera purposes, and pacing.
It does not generate prompts, images, or videos.

## Compatibility prompt API

`ProductionPromptGenerator` remains available for compatibility tests. The
production prompt agent loads templates through `PromptLoader`.

```python
from pathlib import Path

from src.services.prompt_generator import ProductionPromptGenerator

generator = ProductionPromptGenerator(Path("data/prompts.json"))
generator.generate_files(
    Path("data/storyboard.json"),
    Path("data/characters.json"),
)
generator.save()
```

The generator does not call AI models or image-generation systems.

## Renderer backend

ComfyUI is an implementation behind the renderer interface. Production code
resolves and validates renderer packages through `RendererManager` and
`RendererResolver` before any backend request.

```python
from pathlib import Path

from src.app.render_pipeline import RenderPipeline

RenderPipeline().render(Path("novel.epub"))
```

Workflow packages may use supported placeholders such as
`{{positive_prompt}}` and `{{negative_prompt}}`. Backend calls are mocked in
the test suite.

## Tests and code quality

```powershell
python -m pytest
ruff check .
ruff format --check .
```

## Project overview

The `src/` layout separates responsibilities into `core`, `models`,
`services`, `repositories`, `pipelines`, `integrations`, and `utils`.
Configuration and logging live in `src/core`; tests live in `tests/`; project
documentation lives in `docs/`; and future novel project data belongs in
`projects/`.

## Release

This repository is prepared for the v2.0.0 runtime convergence architecture
lock. Provider credentials and a validated renderer package are deployment
prerequisites for real rendering.
