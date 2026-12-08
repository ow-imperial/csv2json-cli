"""CLI error handling tests."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from csv2json.cli import main


class CliErrorTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_duplicate_header_exits_one(self) -> None:
        path = self.root / "duplicate.csv"
        path.write_text("name,name\nAda,engineer\n", encoding="utf-8")
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main([str(path)])
        self.assertEqual(code, 1)
        self.assertIn("duplicate column", stderr.getvalue())

    def test_malformed_row_exits_one(self) -> None:
        path = self.root / "short.csv"
        path.write_text("name,role\nAda\n", encoding="utf-8")
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main([str(path)])
        self.assertEqual(code, 1)
        self.assertIn("expected 2", stderr.getvalue())

    def test_empty_file_exits_one(self) -> None:
        path = self.root / "empty.csv"
        path.write_text("", encoding="utf-8")
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main([str(path)])
        self.assertEqual(code, 1)
        self.assertIn("empty", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
