"""CLI entry point for nwf-to-powerautomate."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from nwf_to_powerautomate.exceptions import MigrationError
from nwf_to_powerautomate.logging_config import configure_logging
from nwf_to_powerautomate.pipeline.convert_pipeline import ConvertPipeline
from nwf_to_powerautomate.utils import ensure_directory

LOGGER = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="nwf_to_powerautomate",
        description="Nintex .nwf to Power Automate scaffold migration toolkit",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    convert_parser = subparsers.add_parser("convert", help="Convert an input .nwf file")
    convert_parser.add_argument("--input", required=True, help="Path to input .nwf file")
    convert_parser.add_argument("--output", required=True, help="Directory for generated artifacts")
    convert_parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    convert_parser.add_argument(
        "--report-only",
        action="store_true",
        help="Generate only intermediate and report artifacts (skip scaffold generation)",
    )
    convert_parser.add_argument(
        "--fail-on-unsupported",
        action="store_true",
        help="Fail if unsupported actions/constructs are detected",
    )
    convert_parser.add_argument(
        "--workflow-name",
        default=None,
        help="Override detected workflow name in generated artifacts",
    )
    return parser


def run_convert(args: argparse.Namespace) -> int:
    configure_logging(args.verbose)

    input_path = Path(args.input)
    output_path = ensure_directory(Path(args.output))

    if not input_path.exists() or not input_path.is_file():
        raise MigrationError(f"Input file not found: {input_path}")

    pipeline = ConvertPipeline()
    result = pipeline.run(
        input_path=input_path,
        output_dir=output_path,
        report_only=args.report_only,
        fail_on_unsupported=args.fail_on_unsupported,
        workflow_name_override=args.workflow_name,
    )

    print("Conversion completed. Generated artifacts:")
    print(f"- Intermediate JSON: {result.intermediate_json_path}")
    print(f"- Migration report JSON: {result.report_json_path}")
    print(f"- Migration report Markdown: {result.report_markdown_path}")
    if result.scaffold_json_path:
        print(f"- Power Automate scaffold JSON: {result.scaffold_json_path}")
    print(f"- ZIP package: {result.package_zip_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "convert":
            return run_convert(args)
    except MigrationError as exc:
        LOGGER.error("Migration failed: %s", exc)
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # pragma: no cover
        LOGGER.exception("Unexpected failure")
        print(f"UNEXPECTED ERROR: {exc}", file=sys.stderr)
        return 99

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
