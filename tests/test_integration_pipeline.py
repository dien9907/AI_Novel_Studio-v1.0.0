"""End-to-end orchestration test for the completed MVP pipeline."""

from pathlib import Path
from unittest.mock import Mock

from src.models.story_analysis import ChapterInput
from src.services.character_memory import CharacterMemory
from src.services.image_generator import ImageGenerator
from src.services.prompt_generator import ProductionPromptGenerator
from src.services.story_analyzer import StoryAnalyzer
from src.services.storyboard_planner import StoryboardPlanner
from src.services.video_generator import VideoGenerator


def test_story_to_video_pipeline_with_generation_boundaries(tmp_path: Path) -> None:
    """Every completed stage passes its typed output to the next stage."""

    analysis = StoryAnalyzer().analyze(
        ChapterInput(
            chapter_id="001",
            title="The First Signal",
            paragraphs=[
                "Luna woke in the village and found a strange signal.",
                "The mystery frightened her, but Luna chose to investigate.",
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
    image_generator.generate.return_value = [tmp_path / "001-01-001.png"]
    video_generator = Mock(spec=VideoGenerator)
    video_generator.generate_chapter.return_value = tmp_path / "chapter_001.mp4"

    image_paths = image_generator.generate(prompts)
    video_path = video_generator.generate_chapter(prompts.chapter_id)

    assert analysis.chapter_id == "001"
    assert memory.find("luna") is not None
    assert storyboard.chapter_id == "001"
    assert len(prompts.prompts) == sum(len(scene.shots) for scene in storyboard.scenes)
    assert image_paths == [tmp_path / "001-01-001.png"]
    assert video_path == tmp_path / "chapter_001.mp4"
    image_generator.generate.assert_called_once_with(prompts)
    video_generator.generate_chapter.assert_called_once_with("001")
