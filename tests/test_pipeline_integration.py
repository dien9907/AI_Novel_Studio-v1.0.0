"""End-to-end pipeline acceptance test with generation boundaries mocked."""

from pathlib import Path
from unittest.mock import Mock

from src.models.story_analysis import ChapterInput
from src.services.character_memory import CharacterMemory
from src.services.image_generator import ImageGenerator
from src.services.prompt_generator import ProductionPromptGenerator
from src.services.story_analyzer import StoryAnalyzer
from src.services.storyboard_planner import StoryboardPlanner
from src.services.video_generator import VideoGenerator


def test_complete_pipeline_produces_video_path(tmp_path: Path) -> None:
    """Run all completed stages and mock only image/video generation."""

    analysis = StoryAnalyzer().analyze(
        ChapterInput(
            chapter_id="001",
            title="Pipeline test",
            paragraphs=[
                "Luna woke in the village and found a strange signal.",
                "Luna followed the signal despite the danger.",
            ],
        )
    )
    memory = CharacterMemory(tmp_path / "characters.json")
    memory.update(analysis)
    storyboard = StoryboardPlanner(tmp_path / "storyboard.json").plan(analysis, memory)
    prompts = ProductionPromptGenerator(tmp_path / "prompts.json").generate(
        storyboard, memory
    )

    image_generator = Mock(spec=ImageGenerator)
    image_paths = [tmp_path / f"{prompt.shot_id}.png" for prompt in prompts.prompts]
    image_generator.generate.return_value = image_paths
    video_generator = Mock(spec=VideoGenerator)
    video_path = tmp_path / "chapter_001.mp4"
    video_generator.generate_chapter.return_value = video_path

    generated_images = image_generator.generate(prompts)
    generated_video = video_generator.generate_chapter(prompts.chapter_id)

    shot_count = sum(len(scene.shots) for scene in storyboard.scenes)
    assert len(prompts.prompts) == shot_count
    assert len(generated_images) == len(prompts.prompts)
    assert generated_video == video_path
    image_generator.generate.assert_called_once_with(prompts)
    video_generator.generate_chapter.assert_called_once_with("001")
