"""Check that every file the instruction text names exists.

Run via `just check-citations`. Takes the kit directory as its one argument.
It reads the instruction files (INSTRUCTIONS) and looks at local links, bare
`*.md` names and backticked paths ending in one of EXTENSIONS, outside fenced
code blocks, and at paths into the kit wherever they stand. Link anchors are
rumdl's to check.
"""

import fnmatch
import pathlib
import posixpath
import re
import subprocess
import sys
from collections.abc import Iterator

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

_KIT_PATH = re.compile(r"(?:\.fieldkit|~/src/fieldkit)/[^\s`\"'(),;|\]]*")
_LINK = re.compile(r"\]\(([^)\s]+)\)")
_CODE = re.compile(r"`([^`]+)`")
_URL = re.compile(r"[a-z]+://\S+")
_BARE_NAME = re.compile(r"(?<![\w./~<>*-])[\w./~<>*-]*\.md(?![\w-])")


def main() -> int:
    kit = pathlib.Path(sys.argv[1])
    files = _listed_files(kit)
    read = sorted(f for f in files if f.endswith(".md") and f.startswith(INSTRUCTIONS))

    problems = [] if read else [f"no instruction files in {kit}"]
    for citing in read:
        problems += _missing_files(citing, (kit / citing).read_text(encoding="utf-8"), files)

    for problem in problems:
        print(f"check-citations: {problem}", file=sys.stderr)
    if problems:
        return 1
    print(f"check-citations: {len(read)} instruction files, every file they name exists")
    return 0


def _missing_files(citing: str, text: str, files: frozenset[str]) -> Iterator[str]:
    """Yield a message for each name in `citing` that no file answers to."""
    fenced = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        # A dict, to report a name once a line however many forms it takes.
        for name, is_link in dict.fromkeys(_names(line, fenced=fenced)):
            # A `<placeholder>`, or `/...` for the rest of a path, names no one file.
            if "<" in name or name.endswith("/..."):
                continue
            if (citing, name) not in ALLOWED_FILES and not _exists(name, citing, files, is_link=is_link):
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


def _exists(name: str, citing: str, files: frozenset[str], *, is_link: bool) -> bool:
    """Tell whether `name`, as written in `citing`, names something in the kit.

    A link resolves from the citing file's directory. A path into the kit
    resolves from its root, and may be a directory. Any other name is looked
    for from the citing directory, then the root, then, without a `/`,
    anywhere.
    """
    for prefix in KIT_PREFIXES:
        if name.startswith(prefix):
            directories = {parent.as_posix() for file in files for parent in pathlib.PurePosixPath(file).parents}
            return _matches(posixpath.normpath(name.removeprefix(prefix) or "."), files | directories)
    if _matches(posixpath.normpath(posixpath.join(posixpath.dirname(citing), name)), files):
        return True
    if is_link:
        return False
    if _matches(posixpath.normpath(name), files):
        return True
    return "/" not in name and any(fnmatch.fnmatchcase(posixpath.basename(file), name) for file in files)


def _matches(pattern: str, paths: frozenset[str]) -> bool:
    """Tell whether a path is `pattern`, a `*` in it standing for part of one segment."""
    if "*" not in pattern:
        return pattern in paths
    wanted = pattern.split("/")
    return any(
        len(parts) == len(wanted) and all(map(fnmatch.fnmatchcase, parts, wanted))
        for parts in (path.split("/") for path in paths)
    )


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
