# AI Novel Studio

![CI](https://github.com/<OWNER>/<REPOSITORY>/actions/workflows/ci.yml/badge.svg)

Version 1.0.0

Foundation for a local Python pipeline that transforms novel content into
structured cinematic production data. Task 001 provides the project layout,
configuration, logging, CLI, tests, and development tooling only.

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

The CLI currently performs a foundation health check only. Narrative analysis,
image generation, and ComfyUI integration are intentionally not implemented.

## Story Analyzer MVP

Task 002 analyzes one structured chapter and writes `story_analysis.json`:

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

## Storyboard Planner MVP

Task 004 provides deterministic storyboard planning through the
`StoryboardPlanner` service. It consumes a validated `StoryAnalysis` and
character memory records, then saves `storyboard.json`:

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

## Production Prompt Generator MVP

Task 005 converts each storyboard shot into structured, model-independent
prompt data using only storyboard fields and character memory:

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

## Image Generator MVP

Task 006 sends structured prompts to ComfyUI and saves deterministic PNG names
under `output/images/`. Configure the endpoint, workflow, and output directory
with `COMFYUI_URL`, `WORKFLOW_PATH`, and `OUTPUT_DIRECTORY`.

```python
from pathlib import Path

from src.services.image_generator import ImageGenerator

ImageGenerator().generate_file(Path("data/prompts.json"))
```

The workflow JSON may use `{{positive_prompt}}` and `{{negative_prompt}}`
placeholders. ComfyUI is not required for the test suite; API calls are mocked.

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

This repository is prepared for the v1.0.0 release.
