"""Test what scripts/register_hooks.py writes into the Claude settings.

Run via `just test-register-hooks`. Points settings_edit.SETTINGS at a scratch
file, so ~/.claude/settings.json is never read or written. The expected
matchers and files are written out here, not read from HOOKS, so a changed
matcher or a dropped hook fails the test.
"""

import contextlib
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import register_hooks
import settings_edit

KIT = "/kit"

# event, matcher (None: the group carries none), file
EXPECTED = (
    ("Stop", None, "stop-autofix.py"),
    ("PreToolUse", "Bash", "pretooluse-branch-name.py"),
    ("PreToolUse", "Bash", "pretooluse-merge-message.py"),
    ("PreToolUse", "Edit|Write|NotebookEdit", "pretooluse-worktree-edit.py"),
)


class RegisterHooksTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.settings = pathlib.Path(tmp.name) / "settings.json"
        old = settings_edit.SETTINGS, sys.argv
        settings_edit.SETTINGS, sys.argv = self.settings, ["register_hooks.py", KIT]
        self.addCleanup(lambda: (setattr(settings_edit, "SETTINGS", old[0]), setattr(sys, "argv", old[1])))

    def register(self) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            register_hooks.main()
        return out.getvalue()

    def groups(self, event: str) -> list[dict]:
        return json.loads(self.settings.read_text())["hooks"][event]

    def test_every_hook_is_registered_with_its_matcher_and_command(self) -> None:
        self.register()
        for event, matcher, file in EXPECTED:
            command = f"python3 {KIT}/hooks/{file} || true"
            found = [
                group
                for group in self.groups(event)
                if [entry["command"] for entry in group["hooks"]] == [command]
            ]
            self.assertEqual(len(found), 1, f"{event} {file}: want one group running {command!r}")
            self.assertEqual(found[0].get("matcher"), matcher, f"{file}: matcher")
            if matcher is None:
                self.assertNotIn("matcher", found[0], f"{file}: a group without a matcher has no key")
            self.assertEqual(found[0]["hooks"][0]["type"], "command", f"{file}: type")

    def test_the_registered_hooks_are_exactly_the_expected_ones(self) -> None:
        self.assertEqual(
            sorted(((h.event, h.matcher, h.file) for h in register_hooks.HOOKS), key=str),
            sorted(EXPECTED, key=str),
        )

    def test_a_second_run_changes_nothing(self) -> None:
        self.register()
        first = self.settings.read_text()
        self.assertIn("no change", self.register())
        self.assertEqual(self.settings.read_text(), first)

    def test_a_moved_kit_rewrites_the_command_in_place(self) -> None:
        self.register()
        sys.argv = ["register_hooks.py", "/moved"]
        with mock.patch("builtins.input", return_value="y"):
            self.register()
        commands = [e["command"] for g in self.groups("PreToolUse") for e in g["hooks"]]
        self.assertEqual(len(commands), 3)
        self.assertTrue(all(c.startswith("python3 /moved/hooks/") and c.endswith(" || true") for c in commands))

    def test_a_kit_path_the_shell_would_split_or_run_still_starts_each_hook(self) -> None:
        """Run as Claude Code runs it, through a shell: `|| true` would hide a hook that never started."""
        kit = self.settings.parent / "my kit; $(false) 'x'"
        (kit / "hooks").mkdir(parents=True)
        for _, _, file in EXPECTED:
            (kit / "hooks" / file).write_text(f"print({file!r})\n", encoding="utf-8")
        sys.argv = ["register_hooks.py", str(kit)]
        self.register()
        commands = [e["command"] for event in ("Stop", "PreToolUse") for g in self.groups(event) for e in g["hooks"]]
        ran = [subprocess.run(c, shell=True, capture_output=True, text=True, check=True).stdout for c in commands]
        self.assertEqual(sorted(ran), sorted(f"{file}\n" for _, _, file in EXPECTED))

    def test_an_unquoted_entry_is_rewritten_quoted_in_place(self) -> None:
        old = [{"type": "command", "command": f"python3 /my kit/hooks/{file} || true"} for _, _, file in EXPECTED]
        self.settings.write_text(json.dumps({"hooks": {"Stop": [{"hooks": old[:1]}], "PreToolUse": [{"hooks": old[1:]}]}}))
        sys.argv = ["register_hooks.py", "/my kit"]
        with mock.patch("builtins.input", return_value="y"):
            self.register()
        commands = [e["command"] for event in ("Stop", "PreToolUse") for g in self.groups(event) for e in g["hooks"]]
        self.assertEqual(commands, [f"python3 '/my kit/hooks/{file}' || true" for _, _, file in EXPECTED])

    def test_non_ascii_text_is_kept_literal_and_out_of_the_diff(self) -> None:
        seed = json.dumps({"note": "a — b"}, indent=2, ensure_ascii=False) + "\n"
        self.settings.write_text(seed, encoding="utf-8")
        with mock.patch("builtins.input", return_value="y"):
            out = self.register()
        self.assertNotIn("\\u", out)
        self.assertIn("—".encode(), self.settings.read_bytes())
        self.assertNotIn(b"\\u2014", self.settings.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
