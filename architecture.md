# Architecture

## Pipeline

```text
chapter_001.json
        |
        v
  StoryAnalyzer
        |
        v
story_analysis.json ----> CharacterMemory <---- characters.json
        |                        |
        +-----------+------------+
                    v
             StoryboardPlanner
                    |
                    v
             storyboard.json
                    |
                    v
          ProductionPromptGenerator <---- characters.json
                    |
                    v
               prompts.json
                    |
                    v
              ImageGenerator ----> ComfyUI ----> output/images/*.png
                    |
                    v
              VideoGenerator ----> FFmpeg ----> output/videos/*.mp4
```

## Directory layout

```text
src/
  core/          Application configuration, logging, and CLI.
  models/        Pydantic data contracts for pipeline stages.
  services/      Story analysis, memory, planning, generation, and assembly.
  repositories/  Reserved persistence boundaries.
  pipelines/     Reserved higher-level workflow composition.
  integrations/  External integration boundaries.
  utils/         Shared normalization and utility functions.
tests/           Unit, acceptance, and integration tests.
data/            Persistent JSON artifacts.
output/          Generated images and videos.
```

## Module responsibilities

- `StoryAnalyzer` extracts structured narrative information from one chapter.
- `CharacterMemory` persists character identity and continuity across chapters.
- `StoryboardPlanner` converts analysis into scenes and deterministic shots.
- `ProductionPromptGenerator` transforms storyboard data into model-independent prompt data.
- `ImageGenerator` submits prompts to ComfyUI and stores returned PNGs.
- `VideoGenerator` assembles existing PNGs into an FFmpeg MP4 with simple cuts.

Each stage communicates through Pydantic models or JSON files. Image and video
generation do not perform story analysis or prompt enrichment.

## Extension points

- Replace individual story extractors through `StoryAnalyzer` constructor dependencies.
- Add storage implementations around the existing service storage paths.
- Replace ComfyUI transport through `ComfyUIClientProtocol`.
- Replace FFmpeg execution through the injectable video command runner.
- Add future pipeline composition in `src/pipelines/` without changing stage contracts.
