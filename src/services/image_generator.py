"""ComfyUI-backed image generation service."""

from __future__ import annotations

import json
import logging
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Protocol

from pydantic import ValidationError

from models.image_generation import ImageGeneratorSettings, ImageGenerationResult
from models.prompt import Prompt, PromptCollection

logger = logging.getLogger(__name__)
PNG_SIGNATURE = b"\x89PNG"


class ImageGeneratorError(RuntimeError):
    """Base class for recoverable image-generation failures."""


class ComfyUIError(ImageGeneratorError):
    """Raised when a ComfyUI request or response fails."""


class WorkflowError(ImageGeneratorError, ValueError):
    """Raised when the configured workflow is missing or invalid."""


class ImageDownloadError(ImageGeneratorError):
    """Raised when ComfyUI returns invalid image data."""


class ConfigurationError(ImageGeneratorError, ValueError):
    """Raised when runtime configuration cannot be used."""


class ComfyUIClientProtocol(Protocol):
    """HTTP operations required by :class:`ImageGenerator`."""

    def post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Send JSON to ComfyUI and return its JSON response."""

    def get_json(self, path: str) -> dict[str, Any]:
        """Fetch JSON from ComfyUI."""

    def get_bytes(self, path: str, query: dict[str, str]) -> bytes:
        """Download bytes from ComfyUI."""


class UrllibComfyUIClient:
    """Small standard-library HTTP client for the ComfyUI API."""

    def __init__(self, base_url: str, timeout: float = 30.0) -> None:
        """Initialize the client with a ComfyUI base URL."""

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        """POST JSON and decode the JSON response."""

        request = urllib.request.Request(
            self._url(path),
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        return self._read_json(request)

    def get_json(self, path: str) -> dict[str, Any]:
        """GET JSON and decode the response."""

        return self._read_json(urllib.request.Request(self._url(path)))

    def get_bytes(self, path: str, query: dict[str, str]) -> bytes:
        """GET binary content from a ComfyUI endpoint."""

        query_string = urllib.parse.urlencode(query)
        url = f"{self._url(path)}?{query_string}" if query_string else self._url(path)
        return self._request(
            lambda: urllib.request.urlopen(url, timeout=self.timeout).read()
        )

    def _read_json(self, request: urllib.request.Request) -> dict[str, Any]:
        try:
            body = self._request(
                lambda: urllib.request.urlopen(request, timeout=self.timeout).read()
            )
            return json.loads(body.decode("utf-8"))
        except json.JSONDecodeError as error:
            raise ComfyUIError("ComfyUI returned invalid JSON") from error

    @staticmethod
    def _retryable(error: Exception) -> bool:
        return isinstance(
            error,
            (urllib.error.URLError, TimeoutError, ConnectionError),
        ) and not isinstance(error, urllib.error.HTTPError)

    def _request(self, operation: Any) -> bytes:
        last_error: Exception | None = None
        for attempt in range(4):
            try:
                return operation()
            except Exception as error:
                if not self._retryable(error):
                    raise ComfyUIError("ComfyUI request failed") from error
                last_error = error
                if attempt < 3:
                    time.sleep(0.5 * (2**attempt))
        raise ComfyUIError("ComfyUI request failed after 3 retries") from last_error

    def _url(self, path: str) -> str:
        return f"{self.base_url}/{path.lstrip('/')}"


class ImageGenerator:
    """Generate one PNG image per structured prompt through ComfyUI."""

    def __init__(
        self,
        settings: ImageGeneratorSettings | None = None,
        client: ComfyUIClientProtocol | None = None,
    ) -> None:
        """Initialize the generator from settings and an optional test client."""

        self.settings = settings or ImageGeneratorSettings.from_env()
        self.client = client or UrllibComfyUIClient(
            self.settings.comfyui_url,
            self.settings.request_timeout,
        )
        self._workflow_template = self._load_workflow()

    def generate(self, prompt_collection: PromptCollection) -> list[Path]:
        """Generate images for all prompts, continuing after individual failures."""

        shot_ids = [prompt.shot_id for prompt in prompt_collection.prompts]
        if len(shot_ids) != len(set(shot_ids)):
            raise ConfigurationError("Prompt collection contains duplicate shot IDs")
        logger.info(
            "Starting image generation for %d prompts", len(prompt_collection.prompts)
        )
        output_paths: list[Path] = []
        for prompt in prompt_collection.prompts:
            try:
                output_path = self.generate_prompt(prompt)
            except ImageGeneratorError:
                logger.exception(
                    "Image generation failed for prompt %s", prompt.shot_id
                )
                continue
            output_paths.append(output_path)
        return output_paths

    def generate_file(self, prompts_path: Path) -> list[Path]:
        """Load a prompt collection JSON file and generate its images."""

        try:
            payload = json.loads(prompts_path.read_text(encoding="utf-8"))
            prompt_collection = PromptCollection.model_validate(payload)
        except (json.JSONDecodeError, ValidationError) as error:
            raise ValueError(f"Invalid prompt collection: {prompts_path}") from error
        return self.generate(prompt_collection)

    def generate_prompt(self, prompt: Prompt) -> Path:
        """Submit one prompt to ComfyUI, wait, download, and save its PNG."""

        positive = self.positive_prompt_text(prompt)
        negative = self.negative_prompt_text(prompt)
        workflow = self._workflow(positive, negative)
        logger.info("Generating image for prompt %s", prompt.shot_id)
        try:
            response = self.client.post_json("/prompt", {"prompt": workflow})
        except ImageGeneratorError:
            raise
        except Exception as error:
            raise ComfyUIError("ComfyUI prompt submission failed") from error
        prompt_id = response.get("prompt_id")
        if not prompt_id:
            raise ComfyUIError("ComfyUI response did not contain prompt_id")
        image = self._wait_for_image(str(prompt_id))
        try:
            image_bytes = self.client.get_bytes(
                "/view",
                {
                    "filename": str(image["filename"]),
                    "subfolder": str(image.get("subfolder", "")),
                    "type": str(image.get("type", "output")),
                },
            )
        except ImageGeneratorError as error:
            raise ImageDownloadError("Unable to download image from ComfyUI") from error
        except Exception as error:
            raise ImageDownloadError("Unable to download image from ComfyUI") from error
        if not image_bytes.startswith(PNG_SIGNATURE):
            raise ImageDownloadError("ComfyUI returned invalid PNG data")
        self.settings.output_directory.mkdir(parents=True, exist_ok=True)
        output_path = self.settings.output_directory / f"{prompt.shot_id}.png"
        output_path.write_bytes(image_bytes)
        logger.info("Generated image for %s: %s", prompt.shot_id, output_path)
        return output_path

    @staticmethod
    def positive_prompt_text(prompt: Prompt) -> str:
        """Convert positive prompt fields into deterministic ordered text."""

        positive = prompt.positive
        return ", ".join(
            field
            for field in (
                positive.character,
                positive.environment,
                positive.camera,
                positive.emotion,
                positive.style,
            )
            if field
        )

    @staticmethod
    def negative_prompt_text(prompt: Prompt) -> str:
        """Join the structured negative quality terms in their given order."""

        return ", ".join(prompt.negative.quality)

    def _workflow(self, positive: str, negative: str) -> dict[str, Any]:
        replacements = {
            "positive_prompt": positive,
            "negative_prompt": negative,
            "seed": self.settings.seed,
            "steps": self.settings.steps,
            "cfg": self.settings.cfg,
            "sampler": self.settings.sampler,
            "scheduler": self.settings.scheduler,
            "width": self.settings.width,
            "height": self.settings.height,
        }
        workflow = self._replace_placeholders(self._workflow_template, replacements)
        unresolved = sorted(
            placeholder
            for placeholder in (
                "positive_prompt", "negative_prompt", "seed", "steps", "cfg",
                "sampler", "scheduler", "width", "height", "filename",
            )
            if f"{{{{{placeholder}}}}}" in json.dumps(workflow)
        )
        if unresolved:
            raise WorkflowError(
                "Workflow contains unresolved placeholders: "
                + ", ".join(f"{{{{{item}}}}}" for item in unresolved)
            )
        return workflow

    def _load_workflow(self) -> dict[str, Any]:
        try:
            payload = json.loads(
                self.settings.workflow_path.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as error:
            raise WorkflowError(
                f"Unable to load workflow: {self.settings.workflow_path}"
            ) from error
        serialized = json.dumps(payload)
        if (
            "{{positive_prompt}}" not in serialized
            or "{{negative_prompt}}" not in serialized
        ):
            raise WorkflowError(
                "Workflow must contain {{positive_prompt}} and {{negative_prompt}}"
            )
        if not isinstance(payload, dict):
            raise WorkflowError("Workflow root must be a JSON object")
        return payload

    def _wait_for_image(self, prompt_id: str) -> dict[str, Any]:
        deadline = time.monotonic() + self.settings.generation_timeout
        while time.monotonic() < deadline:
            history = self.client.get_json(f"/history/{prompt_id}")
            record = history.get(prompt_id, history)
            for output in record.get("outputs", {}).values():
                images = output.get("images", [])
                if images:
                    return images[0]
            time.sleep(self.settings.poll_interval)
        raise ComfyUIError(f"ComfyUI generation timed out: {prompt_id}")

    @classmethod
    def _replace_placeholders(
        cls,
        value: Any,
        replacements: dict[str, Any],
    ) -> Any:
        if isinstance(value, dict):
            return {
                key: cls._replace_placeholders(item, replacements)
                for key, item in value.items()
            }
        if isinstance(value, list):
            return [
                cls._replace_placeholders(item, replacements) for item in value
            ]
        if isinstance(value, str) and value.startswith("{{") and value.endswith("}}"):
            placeholder = value[2:-2].strip()
            if placeholder in replacements:
                return replacements[placeholder]
        return value
