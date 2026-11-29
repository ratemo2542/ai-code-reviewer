"""Command-line interface."""

import argparse
import sys
from pathlib import Path

from ai_code_reviewer.report import meets_threshold, render_json, render_text
from ai_code_reviewer.scanner import review_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-reviewer",
        description="Review Python source locally without executing or uploading it.",
    )
    parser.add_argument("path", type=Path, help="Python file or directory to scan")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--output", type=Path, help="Write report to a file instead of stdout")
    parser.add_argument(
        "--fail-on",
        choices=("low", "medium", "high", "critical"),
        default="critical",
        help="Exit with code 1 if any finding meets this severity",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        findings = review_path(args.path)
        report = render_json(findings) if args.format == "json" else render_text(findings)
        if args.output:
            args.output.write_text(report + "\n", encoding="utf-8")
        else:
            print(report)
        return 1 if meets_threshold(findings, args.fail_on) else 0
    except (OSError, ValueError) as exc:
        print(f"ai-reviewer: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
