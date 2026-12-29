"""Test what scripts/check_citations.py fails on, over throwaway kit trees.

Run via `just test-citations`. Each case writes a small git repository and runs
the script's command line on it, as `just lint` does on the kit.
"""

import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name("check_citations.py")


class CitationCase(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.kit = pathlib.Path(tmp.name)
        self.git("init", "--quiet")

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.kit), *args], check=True, capture_output=True)

    def write(self, files: dict[str, str]) -> None:
        for name, text in files.items():
            path = self.kit / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def check(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(SCRIPT), str(self.kit)], capture_output=True, text=True)

    def assert_passes(self, files: dict[str, str]) -> None:
        self.write(files)
        result = self.check()
        self.assertEqual((result.returncode, result.stderr), (0, ""))

    def assert_fails(self, files: dict[str, str], *expected: str) -> None:
        """Fail with exactly one message per entry of `expected`, each holding its entry."""
        self.write(files)
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        messages = result.stderr.splitlines()
        self.assertEqual(len(messages), len(expected), result.stderr)
        for message, part in zip(messages, expected, strict=True):
            self.assertIn(part, message)


class NamedFileTest(CitationCase):
    def test_a_backticked_path_to_no_file_fails(self) -> None:
        self.assert_fails(
            {"KIT.md": "Read `conventions/gone.md` first.\n"},
            "KIT.md:1 names a file that does not exist: conventions/gone.md",
        )

    def test_a_link_to_no_file_fails(self) -> None:
        self.assert_fails({"KIT.md": "See [the guide](conventions/gone.md#part).\n"}, "conventions/gone.md")

    def test_a_link_to_a_file_that_is_only_elsewhere_in_the_kit_fails(self) -> None:
        self.assert_fails(
            {"skills/a/SKILL.md": "Then [GATE.md](GATE.md).\n", "skills/b/GATE.md": "# Gate\n"},
            "skills/a/SKILL.md:1 names a file that does not exist: GATE.md",
        )

    def test_a_bare_name_in_a_table_that_names_no_file_fails(self) -> None:
        self.assert_fails(
            {"KIT.md": "| Before | Read |\n| --- | --- |\n| x | .fieldkit/conventions/gone.md |\n"},
            "KIT.md:3 names a file that does not exist: .fieldkit/conventions/gone.md",
        )

    def test_a_backticked_script_path_to_no_file_fails(self) -> None:
        self.assert_fails({"KIT.md": "Run `scripts/gone.sh <type>`.\n"}, "scripts/gone.sh")

    def test_a_pattern_matching_no_file_fails(self) -> None:
        self.assert_fails(
            {"KIT.md": "Run `enable-*.sh`.\n", "scripts/disable-x.sh": "\n"},
            "enable-*.sh",
        )

    def test_a_kit_path_to_no_file_in_a_fenced_block_fails(self) -> None:
        self.assert_fails(
            {"KIT.md": "```bash\nalias k=~/src/fieldkit/scripts/gone.sh\n```\n"},
            "KIT.md:2 names a file that does not exist: ~/src/fieldkit/scripts/gone.sh",
        )

    def test_a_kit_path_to_no_file_later_in_a_command_fails(self) -> None:
        self.assert_fails({"KIT.md": "Run `test -e .fieldkit/gone`.\n"}, ".fieldkit/gone")

    def test_a_name_whose_only_file_is_in_an_ignored_worktree_fails(self) -> None:
        self.assert_fails(
            {
                "KIT.md": "Read `setup.md`.\n",
                ".gitignore": ".claude/worktrees/\n",
                ".claude/worktrees/w/conventions/setup.md": "# Setup\n",
            },
            "setup.md",
        )

    def test_a_name_whose_only_file_is_deleted_from_disk_fails(self) -> None:
        self.write({"KIT.md": "Read `setup.md`.\n", "conventions/setup.md": "# Setup\n"})
        self.git("add", ".")
        (self.kit / "conventions/setup.md").unlink()
        self.assert_fails({}, "setup.md")

    def test_a_kit_path_with_arguments_passes(self) -> None:
        self.assert_passes(
            {"KIT.md": "Run `.fieldkit/scripts/new.sh <type> <description>`.\n", "scripts/new.sh": "\n"}
        )

    def test_a_name_is_found_from_the_citing_directory_the_root_or_anywhere(self) -> None:
        self.assert_passes(
            {
                "skills/a/SKILL.md": "Read `STEPS.md`, `conventions/git.md` and `setup.md`.\n",
                "skills/a/STEPS.md": "# Steps\n",
                "conventions/git.md": "# Git\n",
                "conventions/python/setup.md": "# Setup\n",
            }
        )

    def test_a_name_holding_a_placeholder_or_standing_for_the_rest_passes(self) -> None:
        self.assert_passes(
            {"KIT.md": "Put `tests/test_<module>.py` there; `grep .fieldkit/...` and .fieldkit/conventions/<file>.\n"}
        )

    def test_another_name_in_a_fenced_block_passes(self) -> None:
        self.assert_passes({"KIT.md": "```text\n`gone.md` and [x](gone.md)\n```\n"})

    def test_an_outside_link_and_an_anchor_alone_pass(self) -> None:
        self.assert_passes({"KIT.md": "[a](https://example.com/README.md) and [b](#gone).\n"})

    def test_an_allow_listed_name_passes(self) -> None:
        self.assert_passes({"conventions/python/setup.md": "Edit `pyproject.toml`.\n"})

    def test_an_allow_list_entry_covers_only_its_own_file(self) -> None:
        self.assert_fails({"KIT.md": "Edit `pyproject.toml`.\n"}, "KIT.md:1")

    def test_a_tree_with_no_instruction_files_fails(self) -> None:
        self.assert_fails({"README.md": "# Readme\n"}, "no instruction files")


if __name__ == "__main__":
    unittest.main()
