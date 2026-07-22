"""FFmpeg-based video assembly service."""

from __future__ import annotations

import logging
import json
import shutil
import subprocess
import tempfile
import time
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path

from ..models.video_generation import VideoGenerationResult, VideoGeneratorSettings

logger = logging.getLogger(__name__)

CommandRunner = Callable[..., subprocess.CompletedProcess[str]]


class VideoGenerationError(RuntimeError):
    """Raised when FFmpeg cannot be used to assemble a video."""


class VideoGenerator:
    """Assemble generated images into a simple-cut MP4 video with FFmpeg."""

    def __init__(
        self,
        settings: VideoGeneratorSettings | None = None,
        runner: CommandRunner | None = None,
    ) -> None:
        """Initialize the generator with optional settings and FFmpeg runner."""

        self.settings = settings or VideoGeneratorSettings.from_env()
        self._runner_injected = runner is not None
        self._runner = runner or subprocess.run

    def generate(self, image_directory: Path | str) -> Path | None:
        """Generate a chapter video from valid images in a directory."""

        directory = Path(image_directory)
        paths = self._ordered_paths(
            sorted(directory.glob("*.png"), key=lambda path: path.stem),
            directory / "manifest.json",
        )
        chapter_id = self._chapter_id(paths[0].stem) if paths else "001"
        return self._generate_images(paths, chapter_id, preserve_order=True)

    def generate_images(
        self,
        image_paths: Iterable[Path | str],
        chapter_id: str | None = None,
    ) -> Path | None:
        """Generate a video from image paths, skipping missing or corrupt images."""

        candidates = sorted(
            (Path(path) for path in image_paths), key=lambda path: path.stem
        )
        return self._generate_images(candidates, chapter_id, preserve_order=True)

    def _generate_images(
        self,
        candidates: list[Path],
        chapter_id: str | None,
        preserve_order: bool,
    ) -> Path | None:
        if not preserve_order:
            candidates = sorted(candidates, key=lambda path: path.stem)
        valid_paths = [path for path in candidates if self._is_valid_image(path)]
        if not valid_paths:
            logger.warning("No valid images available for video generation")
            return None

        self._validate_ffmpeg()
        resolved_chapter = chapter_id or self._chapter_id(valid_paths[0].stem)
        output_path = self.settings.output_directory / f"chapter_{resolved_chapter}.mp4"
        self.settings.output_directory.mkdir(parents=True, exist_ok=True)
        started = time.monotonic()
        logger.info("Video generation started for chapter %s", resolved_chapter)
        logger.info("Image count: %d", len(valid_paths))

        try:
            with tempfile.TemporaryDirectory(
                prefix="video_", dir=self.settings.output_directory
            ) as temp_dir:
                manifest = Path(temp_dir) / "images.txt"
                manifest.write_text(self._manifest(valid_paths), encoding="utf-8")
                command = self.build_ffmpeg_command(manifest, output_path)
                self._runner(command, check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as error:
            logger.error("FFmpeg failed while generating %s", output_path)
            raise VideoGenerationError(
                f"FFmpeg failed while generating {output_path}"
            ) from error
        except OSError as error:
            logger.error("Unable to start FFmpeg while generating %s", output_path)
            raise VideoGenerationError(f"Unable to run FFmpeg: {error}") from error

        elapsed = time.monotonic() - started
        logger.info("Video output path: %s", output_path)
        logger.info(
            "Video generation completed chapter=%s images=%d output=%s "
            "duration=%.2f seconds",
            resolved_chapter,
            len(valid_paths),
            output_path.name,
            elapsed,
        )
        return output_path

    def generate_chapter(self, chapter_id: str) -> Path | None:
        """Generate a video from images belonging to a chapter."""

        normalized = self._normalize_chapter_id(chapter_id)
        paths = sorted(
            self.settings.image_directory.glob(f"{normalized}-*.png"),
            key=lambda path: path.stem,
        )
        paths = self._ordered_paths(
            paths, self.settings.image_directory / "manifest.json"
        )
        return self._generate_images(paths, normalized, preserve_order=True)

    def _validate_ffmpeg(self) -> None:
        if self._runner_injected:
            return
        executable = self.settings.ffmpeg_path
        available = (
            Path(executable).is_file()
            if Path(executable).parent != Path(".")
            else shutil.which(executable) is not None
        )
        if not available:
            raise VideoGenerationError(
                f"FFmpeg executable was not found: {self.settings.ffmpeg_path}"
            )

    def build_ffmpeg_command(self, manifest: Path, output_path: Path) -> list[str]:
        """Build the deterministic FFmpeg command for a concat manifest."""

        return [
            self.settings.ffmpeg_path,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(manifest),
            "-r",
            str(self.settings.frame_rate),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(output_path),
        ]

    def _command(self, manifest: Path, output_path: Path) -> list[str]:
        """Build an FFmpeg command for backwards compatibility."""

        return self.build_ffmpeg_command(manifest, output_path)

    @staticmethod
    def _ordered_paths(paths: list[Path], manifest_path: Path) -> list[Path]:
        if not manifest_path.is_file():
            return paths
        try:
            payload = json.loads(manifest_path.read_text(encoding="utf-8"))
            entries = (
                payload.get("images", []) if isinstance(payload, dict) else payload
            )
            if not isinstance(entries, list):
                raise ValueError("manifest images must be a list")
            by_key = {path.name: path for path in paths}
            by_key.update({path.stem: path for path in paths})
            ordered: list[Path] = []
            for entry in entries:
                path = by_key.get(str(entry))
                if path is not None and path not in ordered:
                    ordered.append(path)
            ordered.extend(path for path in paths if path not in ordered)
            return ordered
        except (OSError, json.JSONDecodeError, ValueError) as error:
            logger.warning("Unable to read image manifest %s: %s", manifest_path, error)
            return paths

    def _manifest(self, paths: Sequence[Path]) -> str:
        lines: list[str] = []
        for path in paths:
            escaped = path.resolve().as_posix().replace("'", "'\\''")
            lines.extend(
                (f"file '{escaped}'", f"duration {self.settings.image_duration}")
            )
        lines.append(f"file '{paths[-1].resolve().as_posix()}'")
        return "\n".join(lines) + "\n"

    @staticmethod
    def _is_valid_image(path: Path) -> bool:
        if not path.is_file():
            logger.warning("Skipping missing image: %s", path)
            return False
        try:
            signature = path.read_bytes()[:8]
        except OSError:
            logger.warning("Skipping unreadable image: %s", path)
            return False
        if signature != b"\x89PNG\r\n\x1a\n":
            logger.warning("Skipping corrupted image: %s", path)
            return False
        return True

    @staticmethod
    def _chapter_id(stem: str) -> str:
        return stem.split("-", 1)[0]

    @staticmethod
    def _normalize_chapter_id(chapter_id: str) -> str:
        value = str(chapter_id)
        return value.removeprefix("chapter_")
