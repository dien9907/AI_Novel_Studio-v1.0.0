"""Tests for the Task 006 ComfyUI Image Generator MVP."""

import json
import urllib.error
from pathlib import Path
from typing import Any

import pytest

from models.image_generation import ImageGeneratorSettings
from models.prompt import NegativePrompt, PositivePrompt, Prompt, PromptCollection
from services.image_generator import (
    ComfyUIError,
    ImageDownloadError,
    ImageGenerator,
    UrllibComfyUIClient,
    WorkflowError,
)


class FakeComfyUIClient:
    """Deterministic fake for all ComfyUI API calls."""

    def __init__(self, failures: set[int] | None = None) -> None:
        self.failures = failures or set()
        self.submissions = 0
        self.payloads: list[dict[str, Any]] = []

    def post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        assert path == "/prompt"
        self.submissions += 1
        self.payloads.append(payload)
        if self.submissions in self.failures:
            raise ComfyUIError("simulated ComfyUI failure")
        return {"prompt_id": f"prompt-{self.submissions}"}

    def get_json(self, path: str) -> dict[str, Any]:
        prompt_id = path.rsplit("/", maxsplit=1)[-1]
        return {
            prompt_id: {
                "outputs": {
                    "9": {
                        "images": [
                            {
                                "filename": f"{prompt_id}.png",
                                "subfolder": "",
                                "type": "output",
                            }
                        ]
                    }
                }
            }
        }

    def get_bytes(self, path: str, query: dict[str, str]) -> bytes:
        assert path == "/view"
        assert query["filename"].endswith(".png")
        return b"\x89PNG\r\n\x1a\nfake-png-bytes"


def make_prompt(shot_id: str = "001-01-001") -> Prompt:
    """Build a deterministic prompt fixture."""

    return Prompt(
        shot_id=shot_id,
        positive=PositivePrompt(
            character="name: Lạc Nam",
            environment="Bedroom",
            camera="wide shot",
            emotion="Confusion",
            style="cinematic anime",
        ),
        negative=NegativePrompt(
            quality=["low quality", "blurry", "watermark"]
        ),
    )


def make_settings(tmp_path: Path, workflow: Path) -> ImageGeneratorSettings:
    """Build fast test settings with isolated output."""

    return ImageGeneratorSettings(
        output_directory=tmp_path / "output" / "images",
        workflow_path=workflow,
        poll_interval=0,
        generation_timeout=1,
    )


def make_workflow(path: Path) -> None:
    """Write a workflow containing the supported prompt placeholders."""

    path.write_text(
        json.dumps(
            {
                "positive_node": {"text": "{{positive_prompt}}"},
                "negative_node": {"text": "{{negative_prompt}}"},
            }
        ),
        encoding="utf-8",
    )


def test_empty_prompt_collection(tmp_path: Path) -> None:
    """An empty collection makes no ComfyUI requests."""

    client = FakeComfyUIClient()
    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    generator = ImageGenerator(make_settings(tmp_path, workflow), client)

    paths = generator.generate(PromptCollection(chapter_id="001", prompts=[]))

    assert paths == []
    assert client.submissions == 0


def test_one_prompt_creates_png_with_deterministic_name(tmp_path: Path) -> None:
    """One prompt produces one named output image."""

    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    client = FakeComfyUIClient()
    generator = ImageGenerator(make_settings(tmp_path, workflow), client)

    paths = generator.generate(
        PromptCollection(chapter_id="001", prompts=[make_prompt()])
    )

    assert paths == [tmp_path / "output" / "images" / "001-01-001.png"]
    assert paths[0].read_bytes() == b"\x89PNG\r\n\x1a\nfake-png-bytes"


def test_multiple_prompts_create_one_image_each(tmp_path: Path) -> None:
    """Every prompt is submitted and saved in input order."""

    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    prompts = PromptCollection(
        chapter_id="001",
        prompts=[make_prompt(f"001-01-00{index}") for index in range(1, 4)],
    )
    generator = ImageGenerator(make_settings(tmp_path, workflow), FakeComfyUIClient())

    paths = generator.generate(prompts)

    assert [path.name for path in paths] == [
        "001-01-001.png",
        "001-01-002.png",
        "001-01-003.png",
    ]


def test_prompt_conversion_is_deterministic(tmp_path: Path) -> None:
    """Positive and negative structured fields become ordered strings."""

    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    prompt = make_prompt()
    generator = ImageGenerator(make_settings(tmp_path, workflow), FakeComfyUIClient())

    assert generator.positive_prompt_text(prompt) == (
        "name: Lạc Nam, Bedroom, wide shot, Confusion, cinematic anime"
    )
    assert generator.negative_prompt_text(prompt) == "low quality, blurry, watermark"


def test_workflow_receives_converted_prompt_strings(tmp_path: Path) -> None:
    """The workflow receives prompt strings without other story processing."""

    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    client = FakeComfyUIClient()
    generator = ImageGenerator(make_settings(tmp_path, workflow), client)

    generator.generate(PromptCollection(chapter_id="001", prompts=[make_prompt()]))

    submitted = client.payloads[0]["prompt"]
    assert submitted["positive_node"]["text"].startswith("name: Lạc Nam")
    assert submitted["negative_node"]["text"] == "low quality, blurry, watermark"


def test_generation_continues_after_one_prompt_fails(tmp_path: Path) -> None:
    """A failed image does not stop later prompts from being generated."""

    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    client = FakeComfyUIClient(failures={1})
    generator = ImageGenerator(make_settings(tmp_path, workflow), client)
    prompts = PromptCollection(
        chapter_id="001",
        prompts=[make_prompt("001-01-001"), make_prompt("001-01-002")],
    )

    paths = generator.generate(prompts)

    assert [path.name for path in paths] == ["001-01-002.png"]
    assert (tmp_path / "output" / "images" / "001-01-002.png").exists()


def test_comfyui_filename_is_not_exposed_and_shot_id_owns_output_name(tmp_path: Path) -> None:
    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    client = FakeComfyUIClient()
    generator = ImageGenerator(make_settings(tmp_path, workflow), client)

    paths = generator.generate(
        PromptCollection(chapter_id="chapter_001", prompts=[make_prompt("chapter_001-001")])
    )

    assert paths == [tmp_path / "output" / "images" / "chapter_001-001.png"]
    assert not (tmp_path / "output" / "images" / "prompt-1.png").exists()


def test_duplicate_shot_ids_are_rejected(tmp_path: Path) -> None:
    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    generator = ImageGenerator(make_settings(tmp_path, workflow), FakeComfyUIClient())
    prompts = PromptCollection(
        chapter_id="chapter_001",
        prompts=[make_prompt("chapter_001-001"), make_prompt("chapter_001-001")],
    )

    with pytest.raises(ValueError, match="duplicate shot IDs"):
        generator.generate(prompts)


def test_output_directory_is_created(tmp_path: Path) -> None:
    """Image output directories are created on successful generation."""

    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    output_directory = tmp_path / "nested" / "images"
    settings = make_settings(tmp_path, workflow)
    settings.output_directory = output_directory
    generator = ImageGenerator(settings, FakeComfyUIClient())

    generator.generate(PromptCollection(chapter_id="001", prompts=[make_prompt()]))

    assert output_directory.is_dir()


def test_configuration_loads_from_environment(monkeypatch) -> None:
    """COMFYUI_URL, OUTPUT_DIRECTORY, and WORKFLOW_PATH are supported."""

    monkeypatch.setenv("COMFYUI_URL", "http://comfyui:8188")
    monkeypatch.setenv("OUTPUT_DIRECTORY", "custom/images")
    monkeypatch.setenv("WORKFLOW_PATH", "custom/workflow.json")

    settings = ImageGeneratorSettings.from_env()

    assert settings.comfyui_url == "http://comfyui:8188"
    assert settings.output_directory == Path("custom/images")
    assert settings.workflow_path == Path("custom/workflow.json")


def test_generate_file_loads_prompt_collection(tmp_path: Path) -> None:
    """The file API consumes prompts.json directly."""

    workflow = tmp_path / "workflow.json"
    prompts_path = tmp_path / "prompts.json"
    make_workflow(workflow)
    prompts_path.write_text(
        PromptCollection(chapter_id="001", prompts=[make_prompt()]).model_dump_json(),
        encoding="utf-8",
    )
    generator = ImageGenerator(make_settings(tmp_path, workflow), FakeComfyUIClient())

    paths = generator.generate_file(prompts_path)

    assert len(paths) == 1
    assert paths[0].name == "001-01-001.png"


def test_workflow_is_cached_and_validated_once(tmp_path: Path) -> None:
    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    generator = ImageGenerator(make_settings(tmp_path, workflow), FakeComfyUIClient())
    workflow.write_text("not valid JSON", encoding="utf-8")

    rendered = generator._workflow("positive", "negative")

    assert rendered["positive_node"]["text"] == "positive"
    assert rendered["negative_node"]["text"] == "negative"


def test_workflow_missing_placeholder_raises_value_error(tmp_path: Path) -> None:
    workflow = tmp_path / "workflow.json"
    workflow.write_text(json.dumps({"text": "{{positive_prompt}}"}), encoding="utf-8")

    with pytest.raises(WorkflowError, match="negative_prompt"):
        ImageGenerator(make_settings(tmp_path, workflow), FakeComfyUIClient())


def test_http_retry_retries_network_failures(monkeypatch) -> None:
    client = UrllibComfyUIClient("http://comfyui")
    attempts = 0
    sleeps: list[float] = []

    def request():
        nonlocal attempts
        attempts += 1
        if attempts < 4:
            raise ConnectionError("temporary failure")
        return b"{}"

    monkeypatch.setattr("src.services.image_generator.time.sleep", sleeps.append)

    assert client._request(request) == b"{}"
    assert attempts == 4
    assert sleeps == [0.5, 1.0, 2.0]


def test_http_4xx_is_not_retried(monkeypatch) -> None:
    client = UrllibComfyUIClient("http://comfyui")
    attempts = 0
    sleeps: list[float] = []

    def request():
        nonlocal attempts
        attempts += 1
        raise urllib.error.HTTPError(
            "http://comfyui/prompt", 400, "bad request", {}, None
        )

    monkeypatch.setattr("src.services.image_generator.time.sleep", sleeps.append)

    with pytest.raises(ComfyUIError):
        client._request(request)
    assert attempts == 1
    assert sleeps == []


def test_png_validation_rejects_invalid_download(tmp_path: Path) -> None:
    workflow = tmp_path / "workflow.json"
    make_workflow(workflow)
    client = FakeComfyUIClient()
    generator = ImageGenerator(make_settings(tmp_path, workflow), client)
    client.get_bytes = lambda path, query: b"not-png"

    with pytest.raises(ImageDownloadError, match="invalid PNG"):
        generator.generate_prompt(make_prompt())
