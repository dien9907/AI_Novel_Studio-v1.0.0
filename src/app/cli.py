"""Command-line entry point for application-level rendering."""

from __future__ import annotations

import argparse
from pathlib import Path

from app.render_pipeline import RenderPipeline


def build_parser() -> argparse.ArgumentParser:
    """Build the application command-line parser."""

    parser = argparse.ArgumentParser(prog="novel_ai")
    subparsers = parser.add_subparsers(dest="command", required=True)
    render = subparsers.add_parser("render", help="Render a novel source file")
    render.add_argument("epub_path", type=Path)
    render.add_argument("--output", type=Path, default=Path("data"))
    render.add_argument("--workflow", type=Path, default=Path("workflow.json"))
    render.add_argument("--fps", type=int, default=24)
    render.add_argument("--duration", type=float, default=2.0)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the application CLI and return a process exit code."""

    args = build_parser().parse_args(argv)
    if args.command == "render":
        result = RenderPipeline(
            output_directory=args.output,
            workflow_path=args.workflow,
            frame_rate=args.fps,
            image_duration=args.duration,
        ).render(args.epub_path)
        if result.success:
            print(result.output_path or "Render completed")
            return 0
        print(result.error or "Render failed")
        return 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
