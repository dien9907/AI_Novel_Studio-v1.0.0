# Illustrious XL Cinematic

## Purpose

The first production Novel AI Studio renderer package for Illustrious XL
images with a Chinese manhua and cinematic-anime direction.

The included workflow is an exported ComfyUI API workflow configured for the
Illustrious XL checkpoint and detail-slider LoRA. Novel AI Studio replaces its
prompt, sampling, seed, and resolution placeholders before submission.

## Supported genres

Chinese manhua, cinematic anime, fantasy, action, and romance.

## Requirements

- Checkpoint: `Illustrious-XL-v2.0.safetensors`
- LoRA: `StS-Illustrious-Detail-Slider-v1_0.safetensors`
- VAE: none required
- Embeddings: none required
- Custom nodes: none required

## Installation

1. Install ComfyUI and make the checkpoint and LoRA available in its models directories.
2. Copy this package into the configured renderer directory.
3. Ensure the workflow dependencies are available to ComfyUI.

## Configuration

`configs/renderers.yaml` selects this package:

```yaml
renderers:
  directory: renderers
  id: illustrious-xl-cinematic-v1
  environment:
    required_checkpoints:
      - Illustrious-XL-v2.0.safetensors
    required_loras:
      - StS-Illustrious-Detail-Slider-v1_0.safetensors
```

The runtime validates the package and declared dependencies before contacting
ComfyUI.

## Troubleshooting

- **Renderer not found:** confirm the package directory and configured ID match `illustrious-xl-cinematic-v1`.
- **Missing checkpoint or LoRA:** install the declared files and expose them in the renderer environment configuration.
- **Invalid workflow:** verify the exported ComfyUI API workflow and its supported placeholders.
