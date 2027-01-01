"""Keep the kit's own CLAUDE.md out of consumer sessions, in ~/.claude/settings.json.

Claude Code loads a subfolder's CLAUDE.md once it reads a file there, and a
consumer's .fieldkit link is a subfolder to it. Adds a pattern to
claudeMdExcludes that matches the file only through such a link, so a session
in the kit still loads it. Run via `just install`
(scripts/configure-excludes.sh); not meant to be invoked directly.
"""

import json

import settings_edit

KEY = "claudeMdExcludes"
PATTERN = "**/.fieldkit/CLAUDE.md"
# The setting blocks an import of the file too, and a session says nothing of it.
# Printed before any question, so it holds whatever the answer.
WARNING = (
    f"Excluding the kit's CLAUDE.md in {KEY} also blocks an import of it. A repo importing "
    "@.fieldkit/CLAUDE.md would get none of the shared rules: change that line to @.fieldkit/KIT.md"
)


def main() -> None:
    old_text, data = settings_edit.load()

    held = data.get(KEY)
    if isinstance(held, list) and PATTERN in held:
        print(f"{KEY} already excludes the kit's CLAUDE.md in ~/.claude/settings.json, no change")
        return

    print(WARNING)
    # Filling a missing or null key, or adding to a list, replaces nothing.
    if held is None or isinstance(held, list):
        settings_edit.write({**data, KEY: [*(held or []), PATTERN]})
        print(f"Added the kit's CLAUDE.md to {KEY} in ~/.claude/settings.json")
        return

    settings_edit.confirm_and_write(
        old_text,
        {**data, KEY: [PATTERN]},
        "Replace it with the kit's list?",
        heading=f"{KEY} is set to {json.dumps(held)} in ~/.claude/settings.json, which is not a list:",
    )


if __name__ == "__main__":
    main()
