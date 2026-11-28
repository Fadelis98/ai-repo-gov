from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from normalize_markdown_logs import normalize_text
from reorder_markdown_logs import parse_sort_datetime, reorder_text


class MarkdownLogTests(unittest.TestCase):
    def test_both_scripts_recognize_supported_stamps(self) -> None:
        for stamp in (
            "2026-09-21 18:05",
            "2026-09-21 18:05:42",
            "2026-09-21T18:05",
            "2026-09-21T18:05:42+08:00",
            "2026-09-21T10:05Z",
            "2026-09-21",
        ):
            for separator in ("|", "\u2014"):
                with self.subTest(stamp=stamp, separator=separator):
                    text = f"# Log\n\n## {stamp} {separator} Entry\n\nBody\n"
                    self.assertEqual(normalize_text(text, 2, 3), (text, 1))
                    self.assertEqual(reorder_text(text, 2, False, False), (text, 1))

    def test_minutes_define_block_boundaries_and_reverse_chronology(self) -> None:
        preamble = "# Log\n\n> Scope and maintenance.\n\n"
        early = "## 2026-09-21 09:05 | Early\n\nEarly body\n\n"
        late = "## 2026-09-21 18:05 | Late\n\nLate body\n"
        normalized, count = normalize_text(preamble + early + late, 2, 3)
        self.assertEqual(count, 2)
        self.assertEqual(normalized, preamble + early + late)
        reordered, count = reorder_text(normalized, 2, False, False)
        self.assertEqual(count, 2)
        self.assertEqual(reordered, preamble + late + "\n" + early.rstrip("\n") + "\n")

    def test_normalization_preserves_time_and_fenced_examples(self) -> None:
        text = (
            "# Log\n\n"
            "```markdown\n## 2026-09-21 00:00 | Header example\n```\n\n"
            "# 2026-09-21 18:05 | Actual\n\n## Detail\n\n"
            "~~~markdown\n## 2026-09-22 19:00 | Body example\n~~~\n"
        )
        expected = text.replace("# 2026-09-21 18:05", "## 2026-09-21 18:05").replace(
            "\n## Detail\n", "\n### Detail\n"
        )
        self.assertEqual(normalize_text(text, 2, 3), (expected, 1))
        self.assertEqual(reorder_text(expected, 2, False, False), (expected, 1))

    def test_legacy_date_is_preserved_without_invented_time(self) -> None:
        text = "## 2026-09-20 | Legacy\n\nOld body\n\n## 2026-09-21 00:01 | New\n\nNew body\n"
        normalized, count = normalize_text(text, 2, 3)
        self.assertEqual((normalized, count), (text, 2))
        reordered, count = reorder_text(text, 2, False, False)
        self.assertEqual(count, 2)
        self.assertTrue(reordered.startswith("## 2026-09-21 00:01"))
        self.assertIn("## 2026-09-20 | Legacy", reordered)
        self.assertNotIn("2026-09-20 00:00", reordered)

    def test_equal_minute_entries_keep_order_unless_explicitly_reversed(self) -> None:
        text = "## 2026-09-21 18:05 | First\n\nFirst body\n\n## 2026-09-21 18:05 | Second\n\nSecond body\n"
        self.assertEqual(reorder_text(text, 2, False, False), (text, 2))
        reversed_text, count = reorder_text(text, 2, True, False)
        self.assertEqual(count, 2)
        self.assertTrue(reversed_text.startswith("## 2026-09-21 18:05 | Second"))

    def test_timezone_offsets_compare_as_instants(self) -> None:
        self.assertEqual(
            parse_sort_datetime("2026-09-21 18:05+08:00"),
            parse_sort_datetime("2026-09-21T10:05:00Z"),
        )

    def test_inline_repair_accepts_minute_headings(self) -> None:
        text = "## 2026-09-21 09:05 | Early\n\nBody## 2026-09-21 18:05 | Late\n\nLater\n"
        repaired, count = reorder_text(text, 2, False, True)
        self.assertEqual(count, 2)
        self.assertTrue(repaired.startswith("## 2026-09-21 18:05 | Late"))
        self.assertIn("\nBody\n", repaired)

    def test_cli_check_does_not_write_and_repeated_writes_are_idempotent(self) -> None:
        scripts = Path(__file__).parent
        cases = (
            ("normalize_markdown_logs.py", "# 2026-09-21 18:05 | Entry\n\n## Detail\n"),
            ("reorder_markdown_logs.py", "## 2026-09-21 09:05 | Early\n\nBody\n\n## 2026-09-21 18:05 | Late\n\nBody\n"),
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "log.md"
            for script, original in cases:
                with self.subTest(script=script):
                    path.write_text(original, encoding="utf-8")
                    command = [sys.executable, "-B", str(scripts / script)]
                    checked = subprocess.run(command + ["--check", str(path)], capture_output=True, text=True)
                    self.assertEqual(checked.returncode, 1, checked.stderr)
                    self.assertEqual(path.read_text(encoding="utf-8"), original)
                    written = subprocess.run(command + [str(path)], capture_output=True, text=True)
                    self.assertEqual(written.returncode, 0, written.stderr)
                    checked = subprocess.run(command + ["--check", str(path)], capture_output=True, text=True)
                    self.assertEqual(checked.returncode, 0, checked.stderr)


if __name__ == "__main__":
    unittest.main()