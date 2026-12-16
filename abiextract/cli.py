"""Command line entry point for ABI selector extraction."""

import argparse
import json
import sys
from pathlib import Path

from .abi import AbiError, extract

EXIT_OK = 0
EXIT_BAD_INPUT = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="abiextract",
        description="Extract function selectors and event topics from an ABI file.",
    )
    parser.add_argument("abi", type=Path, help="path to the ABI JSON document")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--selectors", action="store_true", help="print only function selectors")
    mode.add_argument("--topics", action="store_true", help="print only event topics")
    parser.add_argument("--json", action="store_true", help="dump the full report as JSON")
    parser.add_argument("--sort", action="store_true", help="sort output lines before printing")
    return parser


def load_document(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise AbiError(f"no such file: {path}") from None
    except json.JSONDecodeError as exc:
        raise AbiError(f"bad JSON at line {exc.lineno}: {exc.msg}") from None


def format_report(report: dict, selectors: bool, topics: bool, sort: bool = False) -> str:
    show_functions = selectors or not topics
    show_events = topics or not selectors
    lines = []
    if show_functions:
        lines.extend(f"{item['selector']}  {item['signature']}" for item in report["functions"])
    if show_events:
        lines.extend(f"{item['topic']}  {item['signature']}" for item in report["events"])
    if sort:
        lines.sort()
    return "\n".join(lines)


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = extract(load_document(args.abi))
    except AbiError as exc:
        print(f"abiextract: {exc}", file=sys.stderr)
        return EXIT_BAD_INPUT
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
        return EXIT_OK
    body = format_report(report, args.selectors, args.topics, args.sort)
    print(body if body else "abiextract: nothing to print")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
