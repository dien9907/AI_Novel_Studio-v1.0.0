import json

import pytest

from models.renderer import RendererPackage
from services.workflow_manager import WorkflowManager, WorkflowPackageError
from services.workflow_resolver import WorkflowResolver


METADATA = """\
id: test-renderer-v1
display_name: Test Renderer
description: Renderer used by infrastructure tests
model: test-model
recommended_genres: [fantasy]
supported_visual_modes: [normal, combat]
default_resolution:
  width: 1024
  height: 1024
default_steps: 20
default_cfg: 7.0
default_sampler: euler
default_scheduler: normal
supports:
  lora: true
  ip_adapter: false
  controlnet: false
  hires_fix: true
version: 1.0.0
author: Test Author
tags: [test]
"""


def make_package(root, *, workflow=None, include=None):
    package = root / "test-renderer-v1"
    package.mkdir(parents=True)
    files = {
        "workflow.json": json.dumps(workflow or {"positive": "{{positive_prompt}}", "seed": "{{seed}}"}),
        "metadata.yaml": METADATA,
        "prompt_preset.yaml": "positive_prefix: cinematic\nquality_tags: [detailed]\n",
        "README.md": "# Test renderer\n",
    }
    for name, content in files.items():
        if include is None or name in include:
            (package / name).write_text(content, encoding="utf-8")
    return package


def test_manager_discovers_and_loads_renderer_package(tmp_path):
    package = make_package(tmp_path / "renderers")

    renderer = WorkflowManager(tmp_path / "renderers").load(package)

    assert isinstance(renderer, RendererPackage)
    assert renderer.metadata.id == "test-renderer-v1"
    assert renderer.metadata.supports.lora is True
    assert renderer.prompt_preset.positive_prefix == "cinematic"
    assert renderer.workflow["positive"] == "{{positive_prompt}}"


def test_manager_discovers_in_sorted_order(tmp_path):
    renderers = tmp_path / "renderers"
    first = make_package(renderers)
    second = renderers / "test-renderer-v2"
    second.mkdir()
    for name in ("workflow.json", "metadata.yaml", "prompt_preset.yaml", "README.md"):
        source = first / name
        content = source.read_text(encoding="utf-8").replace("test-renderer-v1", "test-renderer-v2")
        (second / name).write_text(content, encoding="utf-8")

    packages = WorkflowManager(renderers).discover()

    assert [item.metadata.id for item in packages] == ["test-renderer-v1", "test-renderer-v2"]


def test_manager_rejects_missing_required_file(tmp_path):
    package = make_package(tmp_path / "renderers", include={"workflow.json", "metadata.yaml", "README.md"})

    with pytest.raises(WorkflowPackageError, match="prompt_preset.yaml"):
        WorkflowManager().validate_package(package)


def test_manager_rejects_unknown_workflow_placeholder(tmp_path):
    package = make_package(tmp_path / "renderers", workflow={"value": "{{unknown}}"})

    with pytest.raises(WorkflowPackageError, match="unknown"):
        WorkflowManager().validate_package(package)


def test_resolver_loads_renderer_from_mapping_and_yaml(tmp_path):
    renderers = tmp_path / "renderers"
    make_package(renderers)
    manager = WorkflowManager(renderers)
    resolver = WorkflowResolver(manager)
    config = tmp_path / "config.yaml"
    config.write_text("renderer:\n  id: test-renderer-v1\n", encoding="utf-8")

    assert resolver.resolve({"renderer": {"id": "test-renderer-v1"}}).metadata.id == "test-renderer-v1"
    assert resolver.resolve(config).metadata.id == "test-renderer-v1"


def test_resolver_requires_renderer_id(tmp_path):
    with pytest.raises(WorkflowPackageError, match="renderer.id"):
        WorkflowResolver(WorkflowManager(tmp_path / "renderers")).resolve({})
