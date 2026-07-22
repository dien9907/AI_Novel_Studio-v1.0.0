"""Acceptance tests for the FFmpeg video generator."""

import json
import subprocess
from pathlib import Path

import pytest

from src.models.video_generation import VideoGeneratorSettings
from src.services.video_generator import VideoGenerationError, VideoGenerator

PNG = b"\x89PNG\r\n\x1a\n" + b"valid test image"


def write_png(path: Path) -> Path:
    path.write_bytes(PNG)
    return path


def fake_runner(calls: list[list[str]], manifests: list[str] | None = None):
    def run(command, **kwargs):
        calls.append(command)
        if manifests is not None:
            manifest_path = Path(command[command.index("-i") + 1])
            manifests.append(manifest_path.read_text(encoding="utf-8"))
        return subprocess.CompletedProcess(command, 0, "", "")

    return run


def test_empty_directory_returns_none(tmp_path):
    calls = []
    result = VideoGenerator(runner=fake_runner(calls)).generate(tmp_path)
    assert result is None
    assert calls == []


def test_one_image_creates_expected_output_and_command(tmp_path):
    image = write_png(tmp_path / "001-01-001.png")
    output = tmp_path / "videos"
    calls = []

    result = VideoGenerator(
        VideoGeneratorSettings(output_directory=output), fake_runner(calls)
    ).generate(tmp_path)

    assert result == output / "chapter_001.mp4"
    assert output.is_dir()
    assert calls[0][0:6] == ["ffmpeg", "-y", "-f", "concat", "-safe", "0"]
    assert image.name not in calls[0]


def test_multiple_images_are_sorted_by_shot_id(tmp_path):
    write_png(tmp_path / "001-01-003.png")
    write_png(tmp_path / "001-01-001.png")
    write_png(tmp_path / "001-01-002.png")
    calls = []
    manifests = []
    generator = VideoGenerator(
        VideoGeneratorSettings(output_directory=tmp_path / "videos"),
        fake_runner(calls, manifests),
    )

    result = generator.generate_images(
        [
            tmp_path / "001-01-003.png",
            tmp_path / "001-01-001.png",
            tmp_path / "001-01-002.png",
        ]
    )

    assert result == tmp_path / "videos" / "chapter_001.mp4"
    manifest = manifests[0]
    assert manifest.index("001-01-001.png") < manifest.index("001-01-002.png")
    assert manifest.index("001-01-002.png") < manifest.index("001-01-003.png")


def test_missing_and_corrupt_images_are_skipped(tmp_path):
    valid = write_png(tmp_path / "001-01-001.png")
    corrupt = tmp_path / "001-01-002.png"
    corrupt.write_text("not an image", encoding="utf-8")
    calls = []

    result = VideoGenerator(runner=fake_runner(calls)).generate_images(
        [tmp_path / "missing.png", corrupt, valid]
    )

    assert result == Path("output/videos/chapter_001.mp4")
    assert len(calls) == 1


def test_generate_chapter_uses_configured_image_directory(tmp_path):
    images = tmp_path / "images"
    images.mkdir()
    write_png(images / "001-01-001.png")
    calls = []
    settings = VideoGeneratorSettings(
        image_directory=images, output_directory=tmp_path / "videos"
    )

    result = VideoGenerator(settings, fake_runner(calls)).generate_chapter(
        "chapter_001"
    )

    assert result == tmp_path / "videos" / "chapter_001.mp4"
    assert len(calls) == 1


def test_configuration_loads_from_environment(monkeypatch):
    monkeypatch.setenv("OUTPUT_DIRECTORY", "custom/videos")
    monkeypatch.setenv("IMAGE_DIRECTORY", "custom/images")
    monkeypatch.setenv("FRAME_RATE", "30")
    monkeypatch.setenv("IMAGE_DURATION", "1.5")
    monkeypatch.setenv("FFMPEG_PATH", "custom-ffmpeg")

    settings = VideoGeneratorSettings.from_env()

    assert settings.output_directory == Path("custom/videos")
    assert settings.image_directory == Path("custom/images")
    assert settings.frame_rate == 30
    assert settings.image_duration == 1.5
    assert settings.ffmpeg_path == "custom-ffmpeg"


def test_ffmpeg_failure_raises_runtime_error(tmp_path):
    image = write_png(tmp_path / "001-01-001.png")

    def failing_runner(command, **kwargs):
        raise subprocess.CalledProcessError(1, command, stderr="failed")

    with pytest.raises(RuntimeError, match="FFmpeg failed"):
        VideoGenerator(runner=failing_runner).generate_images([image])


def test_missing_ffmpeg_is_reported(monkeypatch, tmp_path):
    image = write_png(tmp_path / "001-01-001.png")
    monkeypatch.setattr("src.services.video_generator.shutil.which", lambda name: None)
    generator = VideoGenerator(
        VideoGeneratorSettings(output_directory=tmp_path / "videos")
    )

    with pytest.raises(VideoGenerationError, match="FFmpeg executable was not found"):
        generator.generate_images([image])


def test_build_ffmpeg_command_is_deterministic(tmp_path):
    generator = VideoGenerator(runner=fake_runner([]))
    manifest = tmp_path / "images.txt"
    output = tmp_path / "chapter_001.mp4"

    command = generator.build_ffmpeg_command(manifest, output)

    assert command == [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(manifest),
        "-r",
        "24",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        str(output),
    ]


def test_manifest_controls_image_order(tmp_path):
    write_png(tmp_path / "001-01-001.png")
    write_png(tmp_path / "001-01-002.png")
    write_png(tmp_path / "001-01-003.png")
    (tmp_path / "manifest.json").write_text(
        json.dumps({"images": ["001-01-003.png", "001-01-001.png"]}),
        encoding="utf-8",
    )
    manifests = []

    VideoGenerator(
        VideoGeneratorSettings(output_directory=tmp_path / "videos"),
        fake_runner([], manifests),
    ).generate(tmp_path)

    assert manifests[0].index("001-01-003.png") < manifests[0].index("001-01-001.png")
    assert manifests[0].index("001-01-001.png") < manifests[0].index("001-01-002.png")
