import json
from pathlib import Path

from app.render_pipeline import RenderPipeline
from core.runtime_config import RuntimeConfiguration
from services.renderer_manager import RendererManager
from services.renderer_resolver import RendererResolver
from services.workflow_manager import WorkflowManager


PACKAGE_ID = "illustrious-xl-cinematic-v1"
PACKAGE_PATH = Path("renderers") / PACKAGE_ID


def test_illustrious_renderer_is_discoverable():
    packages = WorkflowManager(Path("renderers")).discover()

    assert PACKAGE_ID in [package.metadata.id for package in packages]


def test_illustrious_metadata_and_prompt_preset_are_loaded():
    package = WorkflowManager(Path("renderers")).load(PACKAGE_PATH)

    assert package.metadata.id == PACKAGE_ID
    assert package.metadata.model == "illustrious-xl"
    assert package.metadata.default_resolution == {"width": 1024, "height": 1536}
    assert package.metadata.default_steps == 30
    assert package.metadata.default_cfg == 6
    assert package.metadata.default_sampler.id == "dpmpp_2m"
    assert package.metadata.default_sampler.display_name == "DPM++ 2M"
    assert package.metadata.default_scheduler.id == "karras"
    assert package.metadata.default_scheduler.display_name == "Karras"
    assert package.prompt_preset.positive_prefix.startswith("masterpiece")
    assert "bad anatomy" in package.prompt_preset.negative_prefix


def test_illustrious_workflow_contains_required_placeholders():
    workflow = json.loads((PACKAGE_PATH / "workflow.json").read_text(encoding="utf-8"))
    serialized = json.dumps(workflow)

    for placeholder in (
        "positive_prompt", "negative_prompt", "seed", "steps", "cfg",
        "sampler", "scheduler", "width", "height",
    ):
        assert "{{" + placeholder + "}}" in serialized


def test_runtime_registration_resolves_illustrious_renderer():
    configuration = RuntimeConfiguration(Path("configs"))
    manager = RendererManager(
        WorkflowManager(configuration.renderer_directory()),
        configuration.renderer_environment(),
    )
    resolver = RendererResolver(manager, configuration)

    renderer = resolver.resolve()

    assert renderer.package.metadata.id == PACKAGE_ID


def test_runtime_uses_sampler_and_scheduler_ids():
    configuration = RuntimeConfiguration(Path("configs"))
    manager = RendererManager(
        WorkflowManager(configuration.renderer_directory()),
        configuration.renderer_environment(),
    )

    renderer = RendererResolver(manager, configuration).resolve()

    assert renderer.generator.settings.sampler == "dpmpp_2m"
    assert renderer.generator.settings.scheduler == "karras"


def test_render_pipeline_uses_registered_renderer_resolver():
    pipeline = RenderPipeline()

    renderer = pipeline.renderer_resolver.resolve()

    assert renderer.package.metadata.id == PACKAGE_ID
