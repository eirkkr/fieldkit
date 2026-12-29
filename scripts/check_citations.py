"""Check that what the instruction text cites exists.

Run via `just check-citations`. Takes the kit directory as its one argument.
It reads the instruction files (INSTRUCTIONS), outside fenced code blocks.

- A file named by a local link, a bare `*.md` name or a backticked path ending
  in one of EXTENSIONS must exist, as must a path into the kit, fenced or not.
  Link anchors are rumdl's to check.
- A quoted name that starts with a capital, with a file beside it, must be a
  heading or bold lead-in of that file.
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
    ("skills/change-stage/GATE.md", "On yes"): "quotes a sentence of SKILL.md step 2",
    ("skills/change-stage/SKILL.md", "On yes"): "quotes a sentence of its own step 2",
}
# Bold lead-ins that share a heading's text and are never what a citation means,
# as (file, name): what the lead-in is.
NOT_CITABLE: dict[tuple[str, str], str] = {
    ("conventions/specs.md", "Review"): "the PR body's line of that name",
    ("conventions/specs.md", "Stages"): "the brief's section of that name",
}

_KIT_PATH = re.compile(r"(?:\.fieldkit|~/src/fieldkit)/[^\s`\"'(),;|\]]*")
_LINK = re.compile(r"\]\(([^)\s]+)\)")
_CODE = re.compile(r"`([^`]+)`")
_URL = re.compile(r"[a-z]+://\S+")
_BARE_NAME = re.compile(r"(?<![\w./~<>*-])[\w./~<>*-]*\.md(?![\w-])")
# What can stand beside a citation, leftmost first: a quote holding backticks is
# one quote, and a quote inside a code span is code.
_TOKEN = re.compile(
    r"\[[^\]]*\]\((?P<link>[^)\s#]+\.md)(?:#[^)\s]*)?\)"
    r"|`(?P<code>[^`]*)`"
    r'|"(?P<quote>[^"]*)"'
    rf"|(?P<bare>{_BARE_NAME.pattern})"
)
# The text between two names in a row, between a name and the file after it, and
# between a file and the name after it.
_ROW_GAP = re.compile(r"\s*(?:,\s*and|,|and)\s+")
_AFTER_NAME = re.compile(r"\s+(?:in|of)\s+|\s*\(|\s+step\s+[\d.]+\s+in\s+")
_BEFORE_NAME = re.compile(r",?\s+|'s\s+")
_HEADING = re.compile(r"#{1,6}\s+(?:\d+\.\s+)?(.*)")
_LEAD_IN = re.compile(r"\s*(?:(?:[-*+]|\d+\.)\s+)?\*\*(.+?)\*\*")


class _File(NamedTuple):
    path: str
    is_link: bool


class _Held(NamedTuple):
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

    texts = {name: (kit / name).read_text(encoding="utf-8") for name in files if name.endswith(".md")}
    held = {name: _held(text) for name, text in texts.items()}

    problems = [] if read else [f"no instruction files in {kit}"]
    for citing, name in ALLOWED_NAMES:
        problems += [
            f'the allow-list lets {citing} cite "{name}", which {file} holds'
            for file in read
            if name in held[file].headings | held[file].lead_ins
        ]
    for citing in read:
        problems += _missing_files(citing, texts[citing], files)
        problems += _unheld_names(citing, texts[citing], files, held)

    for problem in problems:
        print(f"check-citations: {problem}", file=sys.stderr)
    if problems:
        return 1
    print(f"check-citations: {len(read)} instruction files, every file and heading they cite exists")
    return 0


def _missing_files(citing: str, text: str, files: frozenset[str]) -> Iterator[str]:
    """Yield a message for each name in `citing` that no file answers to."""
    for number, line, fenced in _lines(text):
        # A dict, to report a name once a line however many forms it takes.
        for name, is_link in dict.fromkeys(_names(line, fenced=fenced)):
            # A `<placeholder>`, or `/...` for the rest of a path, names no one file.
            if "<" in name or name.endswith("/..."):
                continue
            if (citing, name) not in ALLOWED_FILES and not _resolve(name, citing, files, is_link=is_link):
                yield f"{citing}:{number} names a file that does not exist: {name}"


def _names(line: str, *, fenced: bool) -> Iterator[tuple[str, bool]]:
    """Yield each file name on the line, and whether it is a link's target."""
    for path in _KIT_PATH.findall(line):
        path = path.split("#")[0]
        yield path if path.endswith("/...") else path.rstrip(".:"), False
    if fenced:
        return
    for target in _LINK.findall(line):
        target = target.split("#")[0]
        if target and "://" not in target and not target.startswith(("mailto:", *KIT_PREFIXES)):
            yield target, True
    for span in _CODE.findall(line):
        # The first word is the path; the rest are its arguments.
        words = span.split()
        if words and words[0].endswith(EXTENSIONS) and not words[0].startswith(KIT_PREFIXES):
            yield words[0], False
    prose = _URL.sub(" ", _LINK.sub("]", _CODE.sub(" ", line)))
    for name in _BARE_NAME.findall(prose):
        if not name.startswith(KIT_PREFIXES):
            yield name, False


def _unheld_names(citing: str, text: str, files: frozenset[str], held: dict[str, _Held]) -> Iterator[str]:
    """Yield a message for each name cited in `citing` that the file beside it lacks."""
    for number, line, fenced in _lines(text):
        if fenced:
            continue
        for quote, beside in dict.fromkeys(_citations(line)):
            name = _cited(quote)
            if beside is None or (citing, name) in ALLOWED_NAMES:
                continue
            found = _resolve(beside.path, citing, files, is_link=beside.is_link)
            # No file: reported as a missing one, or not the kit's to hold.
            if not found:
                continue
            at = f'{citing}:{number} cites "{name}"'
            if len(found) > 1:
                yield f"{at} in {beside.path}, a name several files answer to"
                continue
            target = found[0]
            headings, lead_ins = held[target]
            lead_ins -= {other for file, other in NOT_CITABLE if file == target}
            if name in headings & lead_ins:
                yield f"{at}, which {target} holds as both a heading and a lead-in"
            elif name not in headings | lead_ins:
                yield f"{at}, which {target} does not hold"


def _citations(line: str) -> Iterator[tuple[str, _File | None]]:
    """Yield each quoted name starting with a capital, and the file beside it.

    Names in a row share the file. One after the row wins over one before it.
    """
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
            continue
        path = link or bare or (code.split("#")[0] if _BARE_NAME.fullmatch(code.split("#")[0]) else None)
        if path and "<" not in path:
            yield _Token(*match.span(), None, _File(path, is_link=link is not None))


def _held(text: str) -> _Held:
    """Return the headings and bold lead-ins of a file, as citations name them."""
    headings, lead_ins = set(), set()
    for _, line, fenced in _lines(text):
        if fenced:
            continue
        if heading := _HEADING.match(line):
            headings.add(_cited(heading[1]))
        if lead_in := _LEAD_IN.match(line):
            lead_ins.add(_cited(lead_in[1]))
    return _Held(frozenset(headings), frozenset(lead_ins))


def _cited(name: str) -> str:
    """Drop what a citation leaves off a name: backticks and a closing `.` or `:`."""
    return name.replace("`", "").strip().rstrip(".:")


def _lines(text: str) -> Iterator[tuple[int, str, bool]]:
    """Yield each line but the fences, with its number and whether it is fenced."""
    fenced = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        yield number, line, fenced


def _resolve(name: str, citing: str, files: frozenset[str], *, is_link: bool) -> list[str]:
    """Return what `name`, as written in `citing`, can mean: nothing if no file answers.

    A link resolves from the citing file's directory. A path into the kit
    resolves from its root, and may be a directory. Any other name is looked
    for from the citing directory, then the root, then, without a `/`,
    anywhere, where more than one file can answer.
    """
    for prefix in KIT_PREFIXES:
        if name.startswith(prefix):
            directories = {parent.as_posix() for file in files for parent in pathlib.PurePosixPath(file).parents}
            return _matching(posixpath.normpath(name.removeprefix(prefix) or "."), files | directories)
    found = _matching(posixpath.normpath(posixpath.join(posixpath.dirname(citing), name)), files)
    if found or is_link:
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
