"""Command-line entry point for the project foundation."""

import argparse
from pathlib import Path

from .config import get_settings
from .logging import configure_logging

try:
    from ..services.story_analyzer import StoryAnalyzer
except ImportError:
    from services.story_analyzer import StoryAnalyzer


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""

    parser = argparse.ArgumentParser(
        prog="ai-novel-studio",
        description="AI Novel Studio project foundation.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0",
    )
    subparsers = parser.add_subparsers(dest="command")
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze one chapter JSON file.",
    )
    analyze_parser.add_argument("input", type=Path, help="Chapter JSON input path.")
    analyze_parser.add_argument(
        "--output",
        type=Path,
        default=Path("story_analysis.json"),
        help="Analysis JSON output path.",
    )
    return parser


def main() -> int:
    """Run the foundation CLI and return a process exit code."""

    args = build_parser().parse_args()
    settings = get_settings()
    configure_logging(settings.log_level)
    if args.command == "analyze":
        StoryAnalyzer().analyze_file(args.input, args.output)
        print(f"Story analysis written to {args.output}")
        return 0
    print(f"{settings.app_name} foundation is ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
