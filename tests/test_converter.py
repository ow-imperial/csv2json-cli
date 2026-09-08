"""Tests for the CSV conversion helpers."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from csv2json.converter import ConversionError, convert_rows, csv_to_json, read_rows


class ConverterTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def write_csv(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_reads_header_and_rows(self) -> None:
        path = self.write_csv("rows.csv", "name,role\nAda,engineer\nGrace,admiral\n")
        rows = read_rows(path)
        self.assertEqual(rows[0]["name"], "Ada")
        self.assertEqual(rows[1]["role"], "admiral")

    def test_converts_to_json_document(self) -> None:
        path = self.write_csv("rows.csv", "name,score\nAda,10\n")
        output = self.root / "rows.json"
        text = csv_to_json(path, output)
        self.assertEqual(json.loads(text), [{"name": "Ada", "score": "10"}])
        self.assertEqual(json.loads(output.read_text(encoding="utf-8")), [{"name": "Ada", "score": "10"}])

    def test_typed_values(self) -> None:
        rows = [{"ok": "true", "count": "3", "empty": "null"}]
        self.assertEqual(convert_rows(rows, typed=True), [{"ok": True, "count": 3, "empty": None}])

    def test_rejects_duplicate_headers(self) -> None:
        path = self.write_csv("rows.csv", "name,name\nAda,engineer\n")
        with self.assertRaisesRegex(ConversionError, "duplicate column"):
            read_rows(path)

    def test_rejects_short_row(self) -> None:
        path = self.write_csv("rows.csv", "name,role\nAda\n")
        with self.assertRaisesRegex(ConversionError, "expected 2"):
            read_rows(path)

    def test_rejects_empty_file(self) -> None:
        path = self.write_csv("rows.csv", "")
        with self.assertRaisesRegex(ConversionError, "empty"):
            read_rows(path)

    def test_delimiter_option(self) -> None:
        path = self.write_csv("rows.csv", "name;role\nAda;engineer\n")
        rows = read_rows(path, delimiter=";")
        self.assertEqual(rows, [{"name": "Ada", "role": "engineer"}])


if __name__ == "__main__":
    unittest.main()
