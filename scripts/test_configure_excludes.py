"""Test what scripts/configure_excludes.py writes into the Claude settings.

Run via `just test-configure-excludes`. Points settings_edit.SETTINGS at a
scratch file, so ~/.claude/settings.json is never read or written. The expected
pattern is written out here, not read from the script, so a changed pattern
fails the test.
"""

import contextlib
import io
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import configure_excludes
import settings_edit

PATTERN = "**/.fieldkit/CLAUDE.md"
# The line telling a consumer on the old import what to change it to.
WARNING = "change that line to @.fieldkit/KIT.md"


class ConfigureExcludesTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.settings = pathlib.Path(tmp.name) / "settings.json"
        old = settings_edit.SETTINGS
        settings_edit.SETTINGS = self.settings
        self.addCleanup(setattr, settings_edit, "SETTINGS", old)

    def seed(self, data: dict) -> str:
        text = json.dumps(data, indent=2) + "\n"
        self.settings.write_text(text, encoding="utf-8")
        return text

    def configure(self, *, reply: str | None = None) -> str:
        """Run the script, failing on a question unless `reply` answers it."""
        out = io.StringIO()
        asked = AssertionError("asked before a change that replaces nothing")
        answer = {"side_effect": asked} if reply is None else {"return_value": reply}
        with contextlib.redirect_stdout(out), mock.patch("builtins.input", **answer):
            configure_excludes.main()
        return out.getvalue()

    def written(self) -> dict:
        return json.loads(self.settings.read_text(encoding="utf-8"))

    def test_a_missing_file_is_created_with_the_pattern(self) -> None:
        self.assertIn(WARNING, self.configure())
        self.assertEqual(self.written(), {"claudeMdExcludes": [PATTERN]})

    def test_a_missing_or_null_key_is_filled_and_other_settings_kept(self) -> None:
        for held in ({}, {"claudeMdExcludes": None}):
            with self.subTest(held=held):
                self.seed({"model": "opus", **held})
                self.configure()
                self.assertEqual(self.written(), {"model": "opus", "claudeMdExcludes": [PATTERN]})

    def test_the_users_own_entries_stay_ahead_of_the_pattern(self) -> None:
        self.seed({"claudeMdExcludes": ["**/vendor/CLAUDE.md"]})
        self.assertIn(WARNING, self.configure())
        self.assertEqual(self.written(), {"claudeMdExcludes": ["**/vendor/CLAUDE.md", PATTERN]})

    def test_a_list_already_holding_the_pattern_is_left_alone(self) -> None:
        text = self.seed({"claudeMdExcludes": [PATTERN, "**/vendor/CLAUDE.md"]})
        out = self.configure()
        self.assertIn("no change", out)
        self.assertNotIn(WARNING, out)
        self.assertEqual(self.settings.read_text(encoding="utf-8"), text)

    def test_a_value_that_is_not_a_list_is_replaced_only_on_a_yes(self) -> None:
        text = self.seed({"claudeMdExcludes": "**/vendor/CLAUDE.md"})
        out = self.configure(reply="n")
        self.assertIn("Skipped", out)
        self.assertIn(WARNING, out)
        self.assertEqual(self.settings.read_text(encoding="utf-8"), text)
        self.configure(reply="y")
        self.assertEqual(self.written(), {"claudeMdExcludes": [PATTERN]})


if __name__ == "__main__":
    unittest.main(verbosity=2)
