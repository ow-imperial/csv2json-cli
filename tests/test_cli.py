"""Tests for the csv2json command line interface."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from csv2json.cli import main


class CliTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.csv_path = self.root / "rows.csv"
        self.csv_path.write_text("name,score\nAda,10\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_prints_json_to_stdout(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main([str(self.csv_path)])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout.getvalue()), [{"name": "Ada", "score": "10"}])

    def test_writes_output_file(self) -> None:
        output = self.root / "rows.json"
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main([str(self.csv_path), "--out", str(output)])
        self.assertEqual(code, 0)
        self.assertTrue(output.exists())
        self.assertIn("wrote", stderr.getvalue())

    def test_typed_flag(self) -> None:
        typed_path = self.root / "typed.csv"
        typed_path.write_text("active,count\n true,3\n", encoding="utf-8")
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main([str(typed_path), "--typed"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout.getvalue()), [{"active": True, "count": 3}])

    def test_missing_file(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main([str(self.root / "missing.csv")])
        self.assertEqual(code, 1)
        self.assertIn("file not found", stderr.getvalue())

    def test_bad_indent(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main([str(self.csv_path), "--indent", "12"])
        self.assertEqual(code, 2)
        self.assertIn("--indent", stderr.getvalue())

    def test_delimiter_flag(self) -> None:
        path = self.root / "semi.csv"
        path.write_text("name;score\nAda;10\n", encoding="utf-8")
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main([str(path), "--delimiter", ";"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout.getvalue()), [{"name": "Ada", "score": "10"}])


if __name__ == "__main__":
    unittest.main()
