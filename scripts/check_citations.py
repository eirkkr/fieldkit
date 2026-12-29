"""Check that what the instruction text cites exists.

Run via `just check-citations`. Takes the kit directory as its one argument.
It reads the instruction files (INSTRUCTIONS), outside fenced code blocks.

- A file named by a local link, a bare `*.md` name or the first word of a code
  span ending in one of EXTENSIONS must exist, as must a path into the kit,
  fenced or not. Link anchors are rumdl's to check.
- A quoted name that starts with a capital cites a heading or bold lead-in: of
  the file beside it or, with none, of exactly one of the citing file and the
  files its opening names. The opening is what precedes the first `##` heading
  or list item.
- What would stop a file being read fails too: an unclosed fence, an unpaired
  quote or backtick, or text that is not UTF-8.
"""

import fnmatch
import pathlib
import posixpath
import re
import subprocess
import sys
from collections.abc import Iterator
from typing import NamedTuple

INSTRUCTIONS = ("skills/", "python-skills/", "conventions/", "KIT.md", "CLAUDE.md", "docs/reviews.md")
EXTENSIONS = (".md", ".py", ".sh", ".yml", ".yaml", ".toml", ".json")
# How a consumer repo, or a shell on the reviewer's machine, names the kit's root.
KIT_PREFIXES = (".fieldkit/", "~/src/fieldkit/")

# Names that resolve to no file of the kit's and are meant to, as
# (citing file, name): why the name is not a kit file.
ALLOWED_FILES: dict[tuple[str, str], str] = {
    ("conventions/bot-account.md", "settings.json"): "Claude Code's settings, in the user's home directory",
    ("conventions/ci.md", ".yml"): "an extension, not a file",
    ("conventions/ci.md", "check-*.yml"): "a consumer's workflows",
    ("conventions/decisions.md", "001-...md"): "an example row of a register",
    ("conventions/decisions.md", "NNN-kebab-title.md"): "the pattern a record is named by",
    ("conventions/python/setup.md", "docs/version-pins.md"): "a consumer's file",
    ("conventions/python/setup.md", "pyproject.toml"): "a consumer's file",
    ("conventions/python/testing.md", "conftest.py"): "a consumer's file",
    ("python-skills/update-deps/SKILL.md", ".pre-commit-config.yaml"): "a consumer's file",
    ("python-skills/update-deps/SKILL.md", "CHANGELOG.md"): "a dependency's file",
    ("python-skills/update-deps/SKILL.md", "docs/version-pins.md"): "a consumer's file",
    ("python-skills/update-deps/SKILL.md", "pyproject.toml"): "a consumer's file",
    ("python-skills/update-python/SKILL.md", ".pre-commit-config.yaml"): "a consumer's file",
    ("python-skills/update-python/SKILL.md", "docs/version-pins.md"): "a consumer's file",
}

# Quotes that no heading or lead-in should answer to, as (citing file, name):
# why the quote is not a citation.
ALLOWED_NAMES: dict[tuple[str, str], str] = {
    ("KIT.md", "X is more correct; switching costs Y"): "wording to use",
    ("conventions/bot-account-reference.md", "Advanced tools and insights in private repositories"): (
        "a heading on GitHub's plans page"
    ),
    (
        "conventions/bot-account-reference.md",
        "You may maintain no more than one free machine account in addition to your free Personal Account",
    ): "a sentence of GitHub's terms",
    ("conventions/bot-account.md", "Allow GitHub Actions to create and approve pull requests"): "a GitHub setting",
    ("conventions/ci.md", "CI has not run"): "what the merge skill concludes",
    ("conventions/records.md", "Done when"): "the words that open a step's check",
    ("conventions/specs.md", "No more reviews"): "the reviewer's words",
    ("conventions/specs.md", "None - a fresh agent"): "a cell of a repo's review table",
    ("conventions/specs.md", "When to offer"): "a column of a repo's review table",
    ("python-skills/update-deps/SKILL.md", "All checks passed"): "a tool's output",
    ("python-skills/update-deps/SKILL.md", "ParamType is now generic"): "an example line of a changelog",
    ("skills/change-stage/GATE.md", "On yes"): "no heading or lead-in: a sentence inside SKILL.md step 2",
    ("skills/change-stage/SKILL.md", "On yes"): "no heading or lead-in: a sentence inside its own step 2",
}
# Bold lead-ins that share a heading's text and are never what a citation means,
# as (file, name): what the lead-in is.
NOT_CITABLE: dict[tuple[str, str], str] = {
    ("conventions/specs.md", "Review"): "the PR body's line of that name",
    ("conventions/specs.md", "Stages"): "the brief's section of that name",
}

_KIT_PATH = re.compile(r"(?:\.fieldkit|~/src/fieldkit)/[^\s`\"'(),;|\]]*")
# A link, with the title or angle brackets Markdown allows around its target.
# Its text may hold one level of brackets, as a badge's does.
_LINK_PATTERN = r"""\[(?P<text>(?:[^\[\]]|\[[^\[\]]*\])*)\]\(\s*<?(?P<link>[^)\s<>]*)>?(?:\s+["'][^)]*)?\)"""
_LINK = re.compile(_LINK_PATTERN)
# A target and at most a title, so that `[Note]: see below` is not one.
_REFERENCE = re.compile(r"""\s*\[(?!\^)[^\]]+\]:\s+<?([^\s<>]+)>?(?:\s+["'(].*)?\s*$""")
# A code span as Markdown pairs it: by runs of backticks of one length. Every
# reader of a line takes this one, so none sees code where another sees prose.
_CODE_PATTERN = r"(?<!`)(?P<ticks>`+)(?!`)(?P<code>.+?)(?<!`)(?P=ticks)(?!`)"
_CODE = re.compile(_CODE_PATTERN)
_URL = re.compile(r"[a-z]+://\S+")
# What follows a path and is no part of it: an anchor or a line number.
_SUFFIX = re.compile(r"(?:#|:\d).*")
_BARE_NAME = re.compile(r"(?<![\w./~<>*-])[\w./~<>*-]*\.md(?![\w-])")
# Bold or italic around a word, whose `*`s would otherwise read as a pattern.
_EMPHASIS = re.compile(r"(?<![\w*])(\*{1,2})(?=\w)([^*]*?\w[.:]?)\1(?![\w*])")
# What can stand beside a citation, leftmost first: a quote holding backticks is
# one quote, and a quote inside a code span is code.
_TOKEN = re.compile(rf"""{_LINK_PATTERN}|{_CODE_PATTERN}|"(?P<quote>[^"]*)"|(?P<bare>{_BARE_NAME.pattern})""")
# The text between two names in a row, between a name and the file after it, and
# between a file and the name after it.
_ROW_GAP = re.compile(r"\s*(?:,\s*and|,|and)\s+")
_STEPS = r"steps?\s+[\d.]+(?:(?:\s+and\s+|-|,\s*)[\d.]+)*"
_AFTER_NAME = re.compile(rf"(?:\s+{_STEPS})?(?:\s+(?:in|of)\s+|\s*\()")
_BEFORE_NAME = re.compile(r",?\s+|'s\s+|\s*\(")
_HEADING = re.compile(r"#{1,6}\s+(?:\d+\.\s+)?(.*)")
_LEAD_IN = re.compile(r"\s*(?:(?:[-*+]|\d+\.)\s+)?\*\*(.+?)\*\*")
# A fence may stand in a quote block, or on the line that opens a list item.
_FENCE = re.compile(r"\s*(?P<quoted>(?:>\s*)*)(?P<bullet>(?:[-*+]|\d+\.)\s+)?(?P<marks>`{3,}|~{3,})(?P<rest>.*)")
_FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
_DESCRIPTION = re.compile(r"^description:.*(?:\n[ \t]+.*)*", re.MULTILINE)
_QUOTED_DESCRIPTION = re.compile(r"""\A(description:[ \t]*)(["'])(.*)\2[ \t]*\Z""", re.DOTALL)
_OPENING_END = re.compile(r"#{2,}\s|\s*(?:[-*+]|\d+\.)\s")


class _File(NamedTuple):
    path: str
    is_link: bool


class _HeadingsAndLeadIns(NamedTuple):
    headings: frozenset[str]
    lead_ins: frozenset[str]


class _Token(NamedTuple):
    start: int
    end: int
    # A quoted name, or else a file.
    quote: str | None
    file: _File | None


def main() -> int:
    kit = pathlib.Path(sys.argv[1])
    files = _listed_files(kit)
    read = sorted(f for f in files if f.endswith(".md") and f.startswith(INSTRUCTIONS))

    problems = [
        f"no instruction file at {entry}" for entry in INSTRUCTIONS if not any(f.startswith(entry) for f in read)
    ]
    texts = {}
    for name in sorted(f for f in files if f.endswith(".md")):
        try:
            texts[name] = (kit / name).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"{name} is not UTF-8")
            texts[name] = ""
    held = {name: _headings_and_lead_ins(text) for name, text in texts.items()}

    for citing, name in ALLOWED_NAMES:
        problems += [
            f'ALLOWED_NAMES lets {citing} quote "{name}", but {file} has a heading or lead-in of that name: '
            "remove the entry or rename the heading"
            for file in read
            if name in held[file].headings | held[file].lead_ins
        ]
    for citing in read:
        problems += _unreadable(citing, texts[citing])
        problems += _missing_files(citing, texts[citing], files)
        problems += _unheld_names(citing, texts[citing], files, held)

    for problem in problems:
        print(f"check-citations: {problem}", file=sys.stderr)
    if problems:
        return 1
    print(f"check-citations: {len(read)} instruction files, every file and heading they cite exists")
    return 0


def _unreadable(citing: str, text: str) -> Iterator[str]:
    """Yield a message for each thing that would hide citations from the checks."""
    body = _body(text)
    if _ends_fenced(body):
        yield f"{citing} ends inside a fenced block, so the rest of it is not read"
    for number, _, _, reopens in _lines(body):
        if reopens:
            yield (
                f"{citing}:{number} opens a fenced block inside one still open: "
                "add the closing fence that is missing, or make the outer one longer"
            )
    for number, line in _prose_lines(_citable(text)):
        rest = _CODE.sub("", line)
        if "`" in rest or rest.count('"') % 2:
            yield f"{citing}:{number} has an unpaired quote or backtick, so its citations cannot be read"


def _missing_files(citing: str, text: str, files: frozenset[str]) -> Iterator[str]:
    """Yield a message for each name in `citing` that no file answers to."""
    for number, line, fenced, _ in _lines(text):
        # A dict, to report a name once a line however many forms it takes.
        for name, is_link in dict.fromkeys(_names(line, fenced=fenced)):
            # A `<placeholder>`, or `/...` for the rest of a path, names no one file.
            if "<" in name or name.endswith("/..."):
                continue
            if (citing, name) not in ALLOWED_FILES and not _resolve(name, citing, files, is_link=is_link):
                yield f"{citing}:{number} names a file that does not exist: {name}"


def _names(line: str, *, fenced: bool) -> Iterator[_File]:
    """Yield each file named on the line."""
    for path in _KIT_PATH.findall(line):
        path = _SUFFIX.sub("", path)
        yield _File(path if path.endswith("/...") else path.rstrip(".:"), is_link=False)
    if fenced:
        return
    # A link inside a code span is an example of one.
    prose = _CODE.sub(" ", line)
    # A link's text may hold one of its own, as a badge holds an image.
    targets = [
        inner["link"]
        for link in _LINK.finditer(prose)
        for inner in (link, *_LINK.finditer(link["text"]))
    ]
    if reference := _REFERENCE.match(prose):
        targets.append(reference[1])
    for target in targets:
        target = target.split("#")[0]
        if target and "://" not in target and not target.startswith(("mailto:", *KIT_PREFIXES)):
            yield _File(target, is_link=True)
    for span in _CODE.finditer(line):
        # The first word is the path; the rest are its arguments.
        word = next(iter(span["code"].split()), "")
        path = _SUFFIX.sub("", word)
        if path.endswith(EXTENSIONS) and "://" not in word and not path.startswith(KIT_PREFIXES):
            yield _File(path, is_link=False)
    # A link out of the kit may be named by its file, so its text goes with it.
    prose = _LINK.sub(lambda link: " " if "://" in link["link"] else f"{link['text']} ", prose)
    for name in _BARE_NAME.findall(_EMPHASIS.sub(r"\2", _URL.sub(" ", prose))):
        if not name.startswith(KIT_PREFIXES):
            yield _File(name, is_link=False)


def _unheld_names(citing: str, text: str, files: frozenset[str], held: dict[str, _HeadingsAndLeadIns]) -> Iterator[str]:
    """Yield a message for each name cited in `citing` that the file it means lacks."""
    opening = _citing_and_opened(citing, text, files)
    for number, line in _prose_lines(_citable(text)):
        for quote, beside in dict.fromkeys(_citations(line)):
            name = _normalised(quote)
            if (citing, name) in ALLOWED_NAMES:
                continue
            at = f'{citing}:{number} cites "{name}"'
            meant = opening
            if beside:
                meant = _resolve(beside.path, citing, files, is_link=beside.is_link)
                # No file: reported as a missing one, or allow-listed as not the kit's.
                if not meant:
                    continue
                if len(meant) > 1:
                    yield f"{at} in {beside.path}, a name several files answer to"
                    continue
            holding = []
            for file in meant:
                headings, lead_ins = held[file]
                lead_ins -= {other for where, other in NOT_CITABLE if where == file}
                if name in headings & lead_ins:
                    yield f"{at}, which {file} holds as both a heading and a lead-in: rename one, or list it in NOT_CITABLE"
                if name in headings | lead_ins:
                    holding.append(file)
            if not holding and beside:
                yield f"{at}, which {meant[0]} does not hold"
            elif not holding:
                yield (
                    f"{at}, but no heading or lead-in has that name, here or in a file named before the first "
                    "section or list item: correct the name, or name its file beside it. If it cites nothing, "
                    "reword it or add it to ALLOWED_NAMES"
                )
            elif len(holding) > 1:
                yield f"{at}, which {' and '.join(holding)} both hold: name the file beside it"


def _citing_and_opened(citing: str, text: str, files: frozenset[str]) -> list[str]:
    """Return the citing file, then each file its opening names."""
    found = [citing]
    body = _body(text)
    lines = body.splitlines()
    prose = dict(_prose_lines(body))
    for number, line in enumerate(lines, 1):
        fence = _FENCE.match(line)
        # A list item ends the opening even where its line opens a fence.
        opens = fence and fence["bullet"] and not _ends_fenced("\n".join(lines[: number - 1]))
        if _OPENING_END.match(line) and (number in prose or opens):
            break
        for token in _tokens(prose.get(number, "")):
            if token.file:
                meant = _resolve(token.file.path, citing, files, is_link=token.file.is_link)
                if len(meant) == 1 and meant[0] not in found:
                    found.append(meant[0])
    return found


def _citations(line: str) -> Iterator[tuple[str, _File | None]]:
    """Yield each quoted name starting with a capital, and the file beside it.

    Names in a row share the file. One after the row wins over one before it.
    """
    # A reference definition's quotes are its title.
    if _REFERENCE.match(line):
        return
    # A name quoted in a link's text is of the Markdown file the link points at.
    # Any other link names no file for it.
    for match in _TOKEN.finditer(line):
        if match["link"] is not None:
            file = _markdown_file(match["link"], is_link=True)
            for inner in _TOKEN.finditer(match["text"]):
                if (quote := inner["quote"]) and quote[:1].isupper():
                    yield quote, file
    tokens = list(_tokens(line))
    first = 0
    while first < len(tokens):
        if tokens[first].quote is None:
            first += 1
            continue
        last = first
        while (
            last + 1 < len(tokens)
            and tokens[last + 1].quote is not None
            and _ROW_GAP.fullmatch(line, tokens[last].end, tokens[last + 1].start)
        ):
            last += 1
        beside = None
        if last + 1 < len(tokens) and _AFTER_NAME.fullmatch(line, tokens[last].end, tokens[last + 1].start):
            beside = tokens[last + 1].file
        if beside is None and first and _BEFORE_NAME.fullmatch(line, tokens[first - 1].end, tokens[first].start):
            beside = tokens[first - 1].file
        for token in tokens[first : last + 1]:
            if token.quote and token.quote[0].isupper():
                yield token.quote, beside
        first = last + 1


def _tokens(line: str) -> Iterator[_Token]:
    """Yield the quotes and Markdown file names on the line, in order."""
    for match in _TOKEN.finditer(line):
        quote, link, code, bare = match.group("quote", "link", "code", "bare")
        if quote is not None:
            yield _Token(*match.span(), quote, None)
        elif file := _markdown_file(link or code or bare or "", is_link=link is not None):
            yield _Token(*match.span(), None, file)


def _markdown_file(text: str, *, is_link: bool) -> _File | None:
    """Return the Markdown file that `text` as a whole names, if it names one."""
    path = _SUFFIX.sub("", text)
    # A link out of the kit still says whose heading is meant: not the kit's.
    outside = is_link and "://" in path and path.endswith(".md")
    if "<" not in path and (outside or _BARE_NAME.fullmatch(path)):
        return _File(path, is_link=is_link)
    return None


def _headings_and_lead_ins(text: str) -> _HeadingsAndLeadIns:
    """Return the headings and bold lead-ins of a file, as citations name them."""
    headings, lead_ins = set(), set()
    for _, line in _prose_lines(_body(text)):
        if heading := _HEADING.match(line):
            headings.add(_normalised(heading[1]))
        if lead_in := _LEAD_IN.match(line):
            lead_ins.add(_normalised(lead_in[1]))
    return _HeadingsAndLeadIns(frozenset(headings), frozenset(lead_ins))


def _normalised(name: str) -> str:
    """Drop what a citation leaves off a name: backticks and a closing `.` or `:`."""
    return name.replace("`", "").strip().rstrip(".:")


def _body(text: str) -> str:
    """Blank the frontmatter, keeping each line's number."""
    return _FRONTMATTER.sub(lambda match: "\n" * match[0].count("\n"), text)


def _citable(text: str) -> str:
    """Keep of the frontmatter only the description, as YAML reads it.

    Its other values are settings, not prose. Each line keeps its number.
    """

    def described(frontmatter: re.Match[str]) -> str:
        whole = frontmatter[0]
        kept = _DESCRIPTION.search(whole)
        if not kept:
            return "\n" * whole.count("\n")
        value = _QUOTED_DESCRIPTION.sub(r"\1\3", kept[0]).replace('\\"', '"')
        return "\n" * whole.count("\n", 0, kept.start()) + value + "\n" * whole.count("\n", kept.end())

    return _FRONTMATTER.sub(described, text)


def _ends_fenced(text: str) -> bool:
    """Tell whether a fenced block is still open at the end of `text`."""
    # A line added at the end is read as code only if one is.
    return list(_lines(f"{text}\nend"))[-1][2]


def _prose_lines(text: str) -> Iterator[tuple[int, str]]:
    """Yield the number and text of each line outside fenced blocks."""
    return ((number, line) for number, line, fenced, _ in _lines(text) if not fenced)


def _lines(text: str) -> Iterator[tuple[int, str, bool, bool]]:
    """Yield each line but the fences, numbered, saying whether it is fenced.

    A block closes only on a bare fence of the character that opened it, at
    least as long, in a quote block only if it opened in one, and not on a list
    item's line. The last value marks a fence that would open such a block
    inside one: stricter than Markdown, it shows a close left out wherever the
    block stands.
    """
    opened, in_quote = "", False
    for number, line in enumerate(text.splitlines(), 1):
        fence = _FENCE.match(line)
        marks, rest = (fence["marks"], fence["rest"]) if fence else ("", "")
        opens = bool(marks) and not (marks.startswith("`") and "`" in rest)
        if opens and not opened:
            opened, in_quote = marks, bool(fence["quoted"])
        elif (
            opened
            and marks.startswith(opened)
            and bool(fence["quoted"]) == in_quote
            and not fence["bullet"]
            and not rest.strip()
        ):
            opened = ""
        else:
            # A quoted fence in an unquoted block is an example being shown.
            reopens = (
                bool(opened)
                and opens
                and marks.startswith(opened)
                # On a list item's line even a bare fence can only open one.
                and bool(rest.strip() or fence["bullet"])
                and (in_quote or not fence["quoted"])
            )
            yield number, line, bool(opened), reopens


def _resolve(name: str, citing: str, files: frozenset[str], *, is_link: bool) -> list[str]:
    """Return what `name`, as written in `citing`, can mean: nothing if no file answers.

    A link resolves from the citing file's directory, and may be a directory. A
    path into the kit resolves from its root, and may be one too. Any other name is looked
    for from the citing directory, then the root, then, without a `/`,
    anywhere, where more than one file can answer.
    """
    directories = {parent.as_posix() for file in files for parent in pathlib.PurePosixPath(file).parents}
    for prefix in KIT_PREFIXES:
        if name.startswith(prefix):
            return _matching(posixpath.normpath(name.removeprefix(prefix) or "."), files | directories)
    beside = posixpath.normpath(posixpath.join(posixpath.dirname(citing), name))
    if is_link:
        return _matching(beside, files | directories)
    found = _matching(beside, files)
    if found:
        return found
    found = _matching(posixpath.normpath(name), files)
    if found or "/" in name:
        return found
    return [file for file in files if fnmatch.fnmatchcase(posixpath.basename(file), name)]


def _matching(pattern: str, paths: frozenset[str]) -> list[str]:
    """Return the paths that are `pattern`, a `*` in it standing for part of one segment."""
    if "*" not in pattern:
        return [pattern] if pattern in paths else []
    wanted = pattern.split("/")
    return [
        path
        for path in paths
        if len(parts := path.split("/")) == len(wanted) and all(map(fnmatch.fnmatchcase, parts, wanted))
    ]


def _listed_files(kit: pathlib.Path) -> frozenset[str]:
    """Return the files git lists in the kit, tracked or new, that are on disk."""
    listed = subprocess.run(
        ["git", "-C", str(kit), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return frozenset(name for name in listed.split("\0") if name and (kit / name).is_file())


if __name__ == "__main__":
    sys.exit(main())
