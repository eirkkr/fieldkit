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
# One empty file under each entry of the script's INSTRUCTIONS, which fails on an entry with none.
EVERY_ENTRY = (
    "skills/base/SKILL.md",
    "python-skills/base/SKILL.md",
    "conventions/base.md",
    "KIT.md",
    "CLAUDE.md",
    "docs/reviews.md",
)


class CitationCase(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.kit = pathlib.Path(tmp.name)
        self.git("init", "--quiet")
        self.write(dict.fromkeys(EVERY_ENTRY, ""))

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

    def test_an_entry_of_the_instructions_with_no_file_fails(self) -> None:
        (self.kit / "docs/reviews.md").unlink()
        self.assert_fails({}, "no instruction file at docs/reviews.md")

    def test_each_kind_of_instruction_file_is_read_and_decision_records_are_not(self) -> None:
        self.assert_fails(
            {
                "CLAUDE.md": "`a.md`\n",
                "docs/reviews.md": "`b.md`\n",
                "python-skills/base/SKILL.md": "`c.md`\n",
                "docs/decisions/001-x.md": "`d.md`\n",
            },
            "CLAUDE.md:1",
            "docs/reviews.md:1",
            "python-skills/base/SKILL.md:1",
        )

    def test_each_kind_of_backticked_path_is_checked(self) -> None:
        self.assert_fails(
            {"KIT.md": "`a.py`\n\n`b.yml`\n\n`c.yaml`\n\n`d.json`\n\n`e.toml`\n"},
            "a.py",
            "b.yml",
            "c.yaml",
            "d.json",
            "e.toml",
        )

    def test_later_words_a_matching_pattern_and_a_directory_of_the_kit_pass(self) -> None:
        self.assert_passes(
            {
                "KIT.md": "`run.sh gone.sh`, `enable-*.sh`, `scripts/enable-*.sh`, `.fieldkit/scripts/` and .fieldkit/scripts.\n",
                "scripts/run.sh": "\n",
                "scripts/enable-x.sh": "\n",
            }
        )

    def test_a_path_with_an_anchor_or_a_line_number_is_checked(self) -> None:
        for name in ("conventions/gone.md#rules", "scripts/gone.sh:12"):
            with self.subTest(name):
                self.assert_fails({"KIT.md": f"See `{name}`.\n"}, name.split("#")[0].split(":")[0])
        self.assert_fails({"KIT.md": 'See "Rules" in `conventions/gone.md#rules`.\n'}, "conventions/gone.md")

    def test_every_way_of_writing_a_link_is_checked(self) -> None:
        for form in (
            '[a](scripts/gone.sh "the guide")',
            "[a](<scripts/gone.sh>)",
            "[1]: scripts/gone.sh",
        ):
            with self.subTest(form):
                self.assert_fails({"KIT.md": f"{form}\n"}, "scripts/gone.sh")

    def test_a_bold_name_is_a_name_and_not_a_pattern(self) -> None:
        self.assert_fails(
            {"KIT.md": "Put it in **reference.md**.\n", "conventions/account-reference.md": "\n"},
            "names a file that does not exist: reference.md",
        )
        self.assert_passes({"KIT.md": "Put it in **base.md** or *base.md*.\n"})

    def test_a_right_reference_that_names_no_listed_file_passes(self) -> None:
        self.assert_passes(
            {
                "conventions/base.md": (
                    "[records](../docs/decisions/), [CHANGELOG.md](https://example.com/CHANGELOG.md), "
                    "`https://example.com/x.md` and `[NNN](gone-title.md)`.\n"
                ),
                "docs/decisions/001-x.md": "\n",
            }
        )

    def test_a_file_that_is_not_utf8_is_named(self) -> None:
        (self.kit / "KIT.md").write_bytes(b"caf\xe9\n")
        self.assert_fails({}, "KIT.md is not UTF-8")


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

    def test_the_citing_directory_then_the_root_then_anywhere_is_looked_in(self) -> None:
        self.assert_passes(
            {
                "skills/base/SKILL.md": 'See "Near" in `a.md` and "Top" in `b.md`.\n',
                "skills/base/a.md": "## Near\n",
                "a.md": "## Far\n",
                "b.md": "## Top\n",
                "conventions/b.md": "## Far\n",
            }
        )

    def test_the_other_ways_of_writing_a_step_or_a_file_are_read(self) -> None:
        for form in (
            'Do "Rules" steps 1 and 2 in `a.md`.',
            'Do "Rules" steps 2-3 in `a.md`.',
            'Do "Rules" step 2 of `a.md`.',
            'Do "Rules" step 2 (`a.md`).',
            'Do `a.md` ("Rules").',
            'Do "Other", and "Rules" in `a.md`.',
            'Do ["Rules"](conventions/a.md).',
            'Do [the "Rules" section](conventions/a.md).',
        ):
            with self.subTest(form):
                self.assert_fails(
                    {"KIT.md": f"## Rules\n\n{form}\n", "conventions/a.md": "## Other\n"},
                    '"Rules", which conventions/a.md does not hold',
                )

    def test_a_link_title_is_no_citation(self) -> None:
        self.assert_passes({"KIT.md": '[a](conventions/base.md "The guide").\n'})

    def test_a_fence_closes_only_on_a_bare_fence_of_its_kind_as_long(self) -> None:
        for opened in ("````text\n```bash\n````", "~~~\n```\n~~~", "```just lint``` runs it."):
            with self.subTest(opened):
                self.assert_fails({"KIT.md": f"{opened}\n\n`gone.md`\n"}, "gone.md")

    def test_a_block_inside_a_longer_fence_is_neither_read_nor_held(self) -> None:
        nested = '````md\n```bash\necho "Hello there"\n# Gone\n```\n````\n'
        self.assert_fails(
            {"KIT.md": f'{nested}\nSee "Gone" in `a.md`.\n', "conventions/a.md": nested},
            '"Gone", which conventions/a.md does not hold',
        )

    def test_a_file_that_ends_inside_a_fence_fails(self) -> None:
        self.assert_fails({"KIT.md": "```text\nstill open\n"}, "KIT.md ends inside a fenced block")

    def test_an_unpaired_quote_or_backtick_fails(self) -> None:
        for line in ('See Rules" here.', "A stray ` tick."):
            with self.subTest(line):
                self.assert_fails({"KIT.md": f"{line}\n"}, "KIT.md:1 has an unpaired quote or backtick")

    def test_a_quoted_frontmatter_value_is_no_citation(self) -> None:
        self.assert_passes({"skills/base/SKILL.md": '---\ndescription: "Draft it: then open it"\n---\n'})

    def test_an_allow_listed_name_passes(self) -> None:
        self.assert_passes({"KIT.md": 'Say "X is more correct; switching costs Y".\n'})

    def test_an_allow_listed_name_that_is_a_heading_fails(self) -> None:
        self.assert_fails(
            {"KIT.md": "# Guide\n", "conventions/a.md": "## On yes\n"},
            'ALLOWED_NAMES lets skills/change-stage/GATE.md quote "On yes", but conventions/a.md has',
            'ALLOWED_NAMES lets skills/change-stage/SKILL.md quote "On yes", but conventions/a.md has',
        )


class CitedAloneTest(CitationCase):
    """A quoted name with no file beside it."""

    def test_a_heading_renamed_everywhere_fails_alone_and_in_running_text(self) -> None:
        for form in ('Stop ("Rules").', 'Stop, as "Rules" says.', 'Do what "Rules" gives.', 'Do "Rules" step 2.'):
            with self.subTest(form):
                self.assert_fails(
                    {"KIT.md": f"# Kit\n\nSee `a.md`.\n\n## Do\n\n{form}\n", "conventions/a.md": "## Ruling\n"},
                    'KIT.md:7 cites "Rules", but no heading or lead-in has that name',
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

    def test_a_file_named_after_the_first_section_heading_is_not_in_the_opening(self) -> None:
        self.assert_fails(
            {
                "KIT.md": '# Kit\n\n## Do\n\nSee `a.md`.\n\nAs "Rules" says.\n',
                "conventions/a.md": "## Rules\n",
            },
            '"Rules"',
        )

    def test_a_file_named_after_the_first_list_item_is_not_in_the_opening(self) -> None:
        self.assert_fails(
            {"KIT.md": '# Kit\n\n- Read `a.md`.\n- As "Rules" says.\n', "conventions/a.md": "## Rules\n"},
            '"Rules"',
        )


class SecondReviewTest(CitationCase):
    """Cases from the second review of the pull request."""

    def test_a_name_in_a_link_that_is_not_to_a_markdown_file_is_checked(self) -> None:
        for form in ('["Gone"](#gone)', '["Gone"](conventions/)', '["Gone"](https://example.com/page)'):
            with self.subTest(form):
                self.assert_fails({"KIT.md": f"See {form}.\n"}, '"Gone"')
        self.assert_passes({"KIT.md": '## Own\n\nSee ["Own"](#own).\n'})

    def test_a_link_whose_text_holds_brackets_is_checked(self) -> None:
        for form in ("[![i](conventions/base.md)](scripts/gone.sh)", "[see [1]](scripts/gone.sh)"):
            with self.subTest(form):
                self.assert_fails({"KIT.md": f"{form}\n", "conventions/base.md": ""}, "scripts/gone.sh")

    def test_a_fence_in_a_quote_block_or_on_a_list_line_is_a_fence(self) -> None:
        self.assert_passes(
            {"KIT.md": '> ```bash\n> echo "Hi\n> ```\n\n- ```bash\n  echo "Hi\n  ```\n\nDone.\n'}
        )

    def test_a_double_backtick_span_holding_a_backtick_is_paired(self) -> None:
        self.assert_passes({"KIT.md": "Type ``a ` b`` there.\n"})

    def test_a_name_beside_a_link_out_of_the_kit_is_not_the_kits_to_hold(self) -> None:
        self.assert_passes({"KIT.md": 'As "Usage" in [the readme](https://example.com/README.md) says.\n'})

    def test_a_bold_name_with_closing_punctuation_is_a_name(self) -> None:
        for form in ("**guide.md:** read it.", "**guide.md.**"):
            with self.subTest(form):
                self.assert_fails(
                    {"KIT.md": f"{form}\n", "conventions/style-guide.md": ""},
                    "names a file that does not exist: guide.md",
                )

    def test_code_in_a_links_text_and_a_bracketed_label_are_not_read(self) -> None:
        self.assert_passes(
            {"KIT.md": '[`git commit -m "Fix it"`](conventions/base.md)\n\n[Note]: see below\n'}
        )

    def test_a_citation_inside_a_frontmatter_value_is_checked(self) -> None:
        self.assert_fails(
            {
                "skills/base/SKILL.md": '---\ndescription: As "Gone" in conventions/base.md says\n---\n',
                "conventions/base.md": "",
            },
            '"Gone", which conventions/base.md does not hold',
        )

    def test_a_footnote_is_not_a_reference_link(self) -> None:
        self.assert_passes({"KIT.md": "[^1]: gone\n"})

    def test_a_reference_link_with_a_title_and_a_link_with_a_single_quoted_one_are_checked(self) -> None:
        for form in ('[1]: scripts/gone.sh "Title"', "[a](scripts/gone.sh 'Title')"):
            with self.subTest(form):
                self.assert_fails({"KIT.md": f"{form}\n"}, "scripts/gone.sh")

    def test_steps_in_a_list_and_a_line_number_on_a_kit_path(self) -> None:
        self.assert_fails(
            {"KIT.md": '## Own\n\n"Own" steps 1, 2 in `a.md`.\n', "conventions/a.md": ""},
            '"Own", which conventions/a.md does not hold',
        )
        self.assert_passes({"KIT.md": "See .fieldkit/scripts/run.sh:12 too.\n", "scripts/run.sh": "\n"})

    def test_a_url_in_backticks_is_not_the_file_beside_a_name(self) -> None:
        self.assert_fails({"KIT.md": '"Gone" in `https://example.com/x.md`.\n'}, '"Gone", but no heading')

    def test_a_second_opening_fence_in_an_open_block_fails_and_does_not_close_it(self) -> None:
        self.assert_fails(
            {"KIT.md": "```text\n``` not a close\n`gone.md`\n```\n"},
            "KIT.md:2 opens a fenced block inside one still open",
        )

    def test_a_links_text_is_still_read_for_bare_names(self) -> None:
        self.assert_fails({"KIT.md": "[see gone.md](conventions/base.md)\n", "conventions/base.md": ""}, "gone.md")

    def test_frontmatter_holds_no_heading_and_names_no_opening_and_keeps_line_numbers(self) -> None:
        self.assert_fails(
            {
                "KIT.md": '---\n# Held\nsee: a.md\n---\n\n"Held" and "Rules".\n',
                "conventions/a.md": "## Rules\n",
            },
            'KIT.md:6 cites "Held"',
            'KIT.md:6 cites "Rules"',
        )

    def test_a_lowercase_quote_in_a_links_text_is_no_citation(self) -> None:
        self.assert_passes({"KIT.md": '[the "gone" one](conventions/base.md)\n', "conventions/base.md": ""})


class ThirdReviewTest(CitationCase):
    """Cases from the third review of the pull request."""

    def test_a_backtick_written_as_code_hides_nothing_after_it(self) -> None:
        self.assert_fails(
            {"KIT.md": 'Escape `` ` `` as "Gone" in `conventions/base.md` says.\n'},
            '"Gone", which conventions/base.md does not hold',
        )
        self.assert_fails({"KIT.md": "Escape `` ` `` as in `scripts/gone.sh` here.\n"}, "scripts/gone.sh")
        self.assert_passes({"KIT.md": 'Type `` ` `` then `git commit -m "Fix it"`.\n'})

    def test_a_quoted_name_in_a_links_text_keeps_the_code_in_it(self) -> None:
        self.assert_passes(
            {"KIT.md": '["Read `gh` output"](conventions/base.md)\n', "conventions/base.md": "**Read `gh` output.**\n"}
        )

    def test_frontmatter_other_than_the_description_is_not_read_for_citations(self) -> None:
        self.assert_passes(
            {
                "skills/base/SKILL.md": (
                    '---\nname: "Base" # a comment\nallowed-tools: ["Bash", "Read"]\n'
                    'metadata:\n  author: "Someone"\n---\n'
                )
            }
        )

    def test_a_quoted_description_is_read_as_yaml_reads_it(self) -> None:
        for description in ('"As \\"Own\\" says"', '"Draft it,\n  then open it"'):
            with self.subTest(description):
                self.assert_passes({"skills/base/SKILL.md": f"---\ndescription: {description}\n---\n\n## Own\n"})

    def test_a_quoted_fence_inside_a_fenced_example_does_not_close_it(self) -> None:
        self.assert_fails(
            {"KIT.md": "```markdown\n> ```bash\n> x\n> ```\n```\n\nSee `scripts/gone.sh`.\n\n```bash\nx\n```\n"},
            "scripts/gone.sh",
        )
        self.assert_passes({"KIT.md": '```markdown\n> ```\n> echo "Hi"\n> ```\n```\n'})

    def test_the_image_in_a_badge_is_checked(self) -> None:
        self.assert_fails({"KIT.md": "[![CI](img/gone.png)](https://example.com)\n"}, "img/gone.png")

    def test_a_list_item_that_opens_with_a_fence_ends_the_opening(self) -> None:
        self.assert_fails(
            {
                "KIT.md": '- ```bash\n  x\n  ```\n\nSee `a.md`.\n\n## Do\n\nAs "Rules" says.\n',
                "conventions/a.md": "## Rules\n",
            },
            '"Rules"',
        )


class FourthReviewTest(CitationCase):
    """Cases from the fourth review of the pull request."""

    def test_a_forgotten_close_is_reported_at_the_next_opening_fence(self) -> None:
        for opened, line in (
            ("```bash\nx", 6),
            ("- ```bash\n  x\n- Second item.", 7),
            ("1. Step:\n\n   ```bash\n   x\n\n2. Next.", 10),
        ):
            with self.subTest(opened):
                self.assert_fails(
                    {"KIT.md": f"{opened}\n\nSee `scripts/gone.sh`.\n\n```bash\nz\n```\n"},
                    f"KIT.md:{line} opens a fenced block inside one still open",
                )

    def test_a_bare_fence_on_a_list_line_in_an_open_block_is_reported(self) -> None:
        self.assert_fails(
            {"KIT.md": "- ```bash\n  x\n- See `scripts/gone.sh`.\n- ```\n  y\n  ```\n"},
            "KIT.md:4 opens a fenced block inside one still open",
        )

    def test_a_forgotten_close_in_a_quote_block_is_reported(self) -> None:
        self.assert_fails(
            {"KIT.md": "> ```bash\n> x\n\nSee `scripts/gone.sh`.\n\n```bash\nz\n```\n"},
            "KIT.md ends inside a fenced block",
            "KIT.md:6 opens a fenced block inside one still open",
        )

    def test_a_tab_in_a_fenced_block_on_a_list_line_passes(self) -> None:
        self.assert_passes({"KIT.md": "1. ```bash\n   if x; then\n\ty\n   fi\n   ```\n"})

    def test_a_list_line_fence_shown_inside_an_example_does_not_end_the_opening(self) -> None:
        self.assert_passes(
            {
                "KIT.md": '````markdown\n- ```bash\n  x\n  ```\n````\n\nSee `a.md`.\n\n## Do\n\nAs "Rules" says.\n',
                "conventions/a.md": "## Rules\n",
            }
        )


if __name__ == "__main__":
    unittest.main()
