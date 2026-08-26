"""Command line entry point for csv2json."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .converter import ConversionError, csv_to_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csv2json",
        description="Convert a CSV file with a header row into a JSON array.",
    )
    parser.add_argument("input", type=Path, help="CSV file to read")
    parser.add_argument("--out", type=Path, help="write JSON to this path instead of stdout")
    parser.add_argument("--delimiter", default=",", help="field delimiter (default: comma)")
    parser.add_argument("--typed", action="store_true", help="convert numbers, booleans, and nulls")
    parser.add_argument("--indent", type=int, default=2, help="JSON indentation from 0 to 8")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not 0 <= args.indent <= 8:
        print("error: --indent must be between 0 and 8", file=sys.stderr)
        return 2
    try:
        text = csv_to_json(
            args.input,
            args.out,
            delimiter=args.delimiter,
            typed=args.typed,
            indent=args.indent,
        )
    except FileNotFoundError:
        print(f"error: file not found: {args.input}", file=sys.stderr)
        return 1
    except (ConversionError, OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if args.out is None:
        print(text)
    else:
        print(f"wrote {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
