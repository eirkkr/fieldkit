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


class CitedBesideTest(CitationCase):
    """A quoted name with the file beside it, in KIT.md."""

    TARGET = "# Guide\n\n## Other\n"

    def test_a_heading_moved_to_another_file_fails_in_every_form(self) -> None:
        forms = (
            'See "Rules" in `conventions/a.md`.',
            'See "Rules" of `conventions/a.md`.',
            'See "Rules" (`conventions/a.md`).',
            'See "Rules" ([a](conventions/a.md)).',
            'See "Rules" step 2 in `conventions/a.md`.',
            'See `conventions/a.md`, "Rules".',
            'See `conventions/a.md` "Rules".',
            "See `conventions/a.md`'s \"Rules\".",
            'See [a](conventions/a.md), "Rules".',
            'See conventions/a.md, "Rules".',
            'See "Rules" in .fieldkit/conventions/a.md.',
            'See "Other" and "Rules" in `conventions/a.md`.',
            'See `conventions/a.md`, "Other", "Rules".',
        )
        self.write({"conventions/a.md": self.TARGET, "conventions/b.md": "## Rules\n"})
        for form in forms:
            with self.subTest(form):
                self.assert_fails(
                    {"KIT.md": f"{form}\n"},
                    'KIT.md:1 cites "Rules", which conventions/a.md does not hold',
                )

    def test_a_renamed_bold_lead_in_fails(self) -> None:
        self.assert_fails(
            {"KIT.md": 'As "Counts" in `a.md` says.\n', "conventions/a.md": "- **Totals.** Sum them.\n"},
            '"Counts"',
        )

    def test_a_numbered_heading_and_a_lead_in_pass(self) -> None:
        self.assert_passes(
            {
                "KIT.md": 'See "Read the `gh` output" in `a.md` and "Counts." (`a.md`), or `a.md`, "Rating".\n',
                "conventions/a.md": "## 1. Read the `gh` output\n\n**Counts.** Sum.\n\n- **Rating:** high.\n",
            }
        )

    def test_bold_inside_a_sentence_is_not_a_lead_in(self) -> None:
        self.assert_fails(
            {"KIT.md": 'See "Counts" in `a.md`.\n', "conventions/a.md": "The **Counts** matter.\n"},
            '"Counts"',
        )

    def test_a_heading_inside_a_fenced_block_is_not_held(self) -> None:
        self.assert_fails(
            {"KIT.md": 'See "Steps" in `a.md`.\n', "conventions/a.md": "```text\n## Steps\n```\n"},
            '"Steps"',
        )

    def test_a_part_of_a_heading_fails(self) -> None:
        self.assert_fails(
            {"KIT.md": 'See "Planning" in `a.md`.\n', "conventions/a.md": "## Planning to decide\n"},
            '"Planning"',
        )

    def test_a_quote_that_is_lowercase_or_in_code_is_no_citation(self) -> None:
        self.assert_passes(
            {"KIT.md": '"carry on" in `a.md`, `echo "Yes"` in `a.md`.\n', "conventions/a.md": self.TARGET}
        )

    def test_a_heading_renamed_while_a_lead_in_of_its_text_remains_fails(self) -> None:
        self.assert_fails(
            {"KIT.md": 'See "Review" in `specs.md`.\n', "conventions/specs.md": "- **Review** - a line.\n"},
            '"Review", which conventions/specs.md does not hold',
        )

    def test_a_heading_beside_a_listed_lead_in_of_its_text_passes(self) -> None:
        self.assert_passes(
            {"KIT.md": 'See "Review" in `specs.md`.\n', "conventions/specs.md": "## Review\n\n- **Review** - a.\n"}
        )

    def test_a_cited_name_held_as_a_heading_and_an_unlisted_lead_in_fails(self) -> None:
        self.assert_fails(
            {"KIT.md": 'See "Rules" in `a.md`.\n', "conventions/a.md": "## Rules\n\n- **Rules** - a.\n"},
            '"Rules", which conventions/a.md holds as both a heading and a lead-in',
        )

    def test_a_file_that_several_answer_to_fails(self) -> None:
        self.assert_fails(
            {
                "KIT.md": 'See "Rules" in `setup.md`.\n',
                "conventions/a/setup.md": "## Rules\n",
                "conventions/b/setup.md": "## Rules\n",
            },
            'cites "Rules" in setup.md, a name several files answer to',
        )

    def test_the_file_after_a_name_or_row_wins_over_the_one_before(self) -> None:
        files = {"conventions/a.md": "## Rules\n\n## Terms\n", "conventions/b.md": "# B\n"}
        self.write(files)
        for line, failed in (
            ('`a.md`, "Rules" in `b.md`.', ['"Rules"']),
            ('`a.md`, "Rules" and "Terms" in `b.md`.', ['"Rules"', '"Terms"']),
        ):
            with self.subTest(line):
                self.assert_fails({"KIT.md": f"{line}\n"}, *failed)
        self.assert_passes({"KIT.md": '`b.md`, "Rules" and "Terms" in `a.md`.\n'})

    def test_an_allow_listed_name_that_is_a_heading_fails(self) -> None:
        self.assert_fails(
            {"KIT.md": "# Guide\n", "conventions/a.md": "## On yes\n"},
            'the allow-list lets skills/change-stage/GATE.md cite "On yes", which conventions/a.md holds',
            'the allow-list lets skills/change-stage/SKILL.md cite "On yes", which conventions/a.md holds',
        )


class CitedAloneTest(CitationCase):
    """A quoted name with no file beside it."""

    def test_a_heading_renamed_everywhere_fails_alone_and_in_running_text(self) -> None:
        for form in ('Stop ("Rules").', 'Stop, as "Rules" says.', 'Do what "Rules" gives.', 'Do "Rules" step 2.'):
            with self.subTest(form):
                self.assert_fails(
                    {"KIT.md": f"# Kit\n\nSee `a.md`.\n\n## Do\n\n{form}\n", "conventions/a.md": "## Ruling\n"},
                    'KIT.md:7 cites "Rules", which neither it nor a file its opening names holds',
                )

    def test_a_heading_in_the_citing_file_or_one_its_opening_names_passes(self) -> None:
        self.assert_passes(
            {
                "skills/a/SKILL.md": (
                    "---\nname: a\n---\n\n# A\n\nForms are in `conventions/specs.md`.\n\n"
                    '## Own\n\nAs "Own" and "Theirs" say.\n'
                ),
                "conventions/specs.md": "## Theirs\n",
            }
        )

    def test_a_heading_moved_out_of_a_file_the_opening_names_fails(self) -> None:
        self.assert_fails(
            {
                "KIT.md": '# Kit\n\nSee `a.md`.\n\n## Do\n\nAs "Rules" says.\n',
                "conventions/a.md": "# A\n",
                "conventions/b.md": "## Rules\n",
            },
            '"Rules"',
        )

    def test_a_name_held_by_two_of_those_files_fails(self) -> None:
        self.assert_fails(
            {
                "KIT.md": '# Kit\n\nSee `a.md`.\n\n## Rules\n\nAs "Rules" says.\n',
                "conventions/a.md": "## Rules\n",
            },
            'KIT.md:7 cites "Rules", which KIT.md and conventions/a.md both hold: name the file beside it',
        )

    def test_a_file_named_after_the_first_list_item_is_not_in_the_opening(self) -> None:
        self.assert_fails(
            {"KIT.md": '# Kit\n\n- Read `a.md`.\n- As "Rules" says.\n', "conventions/a.md": "## Rules\n"},
            '"Rules"',
        )


if __name__ == "__main__":
    unittest.main()
