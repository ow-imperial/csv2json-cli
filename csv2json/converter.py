"""CSV to JSON conversion helpers."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable, Sequence


class ConversionError(ValueError):
    """Raised when a CSV file cannot be converted safely."""


def _clean_headers(headers: Sequence[str]) -> list[str]:
    cleaned = [header.strip() for header in headers]
    if not cleaned:
        raise ConversionError("CSV header is empty")
    if any(not header for header in cleaned):
        raise ConversionError("CSV header contains an empty column")
    seen: set[str] = set()
    duplicates: list[str] = []
    for header in cleaned:
        if header in seen:
            duplicates.append(header)
        seen.add(header)
    if duplicates:
        raise ConversionError(f"duplicate column: {duplicates[0]}")
    return cleaned


def _infer(value: str) -> Any:
    text = value.strip()
    lowered = text.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if lowered in {"null", "none"}:
        return None
    if text and (text.isdigit() or (text.startswith("-") and text[1:].isdigit())):
        return int(text)
    try:
        number = float(text)
    except ValueError:
        return value
    if number != number or number in {float("inf"), float("-inf")}:
        return value
    return number


def read_rows(path: Path, delimiter: str = ",", encoding: str = "utf-8-sig") -> list[dict[str, str]]:
    """Read a CSV file into a list of dictionaries keyed by header names."""
    if not delimiter:
        raise ConversionError("delimiter must not be empty")
    with path.open("r", encoding=encoding, newline="") as handle:
        reader = csv.reader(handle, delimiter=delimiter)
        try:
            headers = _clean_headers(next(reader))
        except StopIteration:
            raise ConversionError("CSV file is empty") from None
        rows: list[dict[str, str]] = []
        for line_number, values in enumerate(reader, start=2):
            if not values:
                continue
            if len(values) != len(headers):
                raise ConversionError(
                    f"row {line_number} has {len(values)} fields; expected {len(headers)}"
                )
            rows.append(dict(zip(headers, values)))
        return rows


def convert_rows(rows: Iterable[dict[str, str]], typed: bool = False) -> list[dict[str, Any]]:
    """Convert parsed rows into JSON-ready dictionaries."""
    converted: list[dict[str, Any]] = []
    for row in rows:
        converted.append(
            {key: _infer(value) if typed else value for key, value in row.items()}
        )
    return converted


def csv_to_json(
    input_path: Path,
    output_path: Path | None = None,
    delimiter: str = ",",
    typed: bool = False,
    indent: int = 2,
) -> str:
    """Convert a CSV file and optionally write the JSON document to disk."""
    rows = read_rows(input_path, delimiter=delimiter)
    payload = convert_rows(rows, typed=typed)
    text = json.dumps(payload, indent=indent, ensure_ascii=False)
    if output_path is not None:
        output_path.write_text(text + "\n", encoding="utf-8")
    return text
