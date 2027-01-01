# 091 - Exclude the kit's CLAUDE.md from consumer sessions

## Decision

`just install` adds `**/.fieldkit/CLAUDE.md` to `claudeMdExcludes` in `~/.claude/settings.json`, through `scripts/configure-excludes.sh`. The pattern matches the kit's `CLAUDE.md` only where it is reached through a consumer's `.fieldkit` link, so a session working on the kit still loads it. An entry is added to a list the user holds without asking. A value that is not a list is replaced only on a yes.

## Reason

[ADR 037](037-split-kit-entry-from-own-rules.md) moved the shared rules to `KIT.md` to keep the kit's own rules away from consumers. Claude Code also [loads a subfolder's `CLAUDE.md`](https://code.claude.com/docs/en/memory) once it reads a file there, and `.fieldkit` looks like a subfolder of the consumer. Any consumer session that read a convention there was then told that its repository is public, that it has no `.fieldkit` link, and to read `docs/reviews.md` before offering reviews. None of that need be true of a consumer.

The documentation does not say whether the setting reaches a file loaded this way, so it was tried on Claude Code 2.1.358. Each case was an interactive session in a throwaway repository with a `.fieldkit` link to the kit:

| Imported by the repository | Setting | Result |
| --- | --- | --- |
| `KIT.md` | off | Reading a convention under `.fieldkit/` loaded the kit's `CLAUDE.md` |
| `KIT.md` | on | The same read loaded nothing extra, and `KIT.md` stayed loaded |
| `CLAUDE.md` | off | The import loaded |
| `CLAUDE.md` | on | The import loaded nothing, `KIT.md` included |

A session in the kit with the setting on still loaded the kit's `CLAUDE.md`. So the setting applies to a file loaded on demand, matches the path through the link, and also blocks an explicit import.

To repeat the trial, put the throwaway repository outside Claude Code's own temporary directory: with one inside it, no subfolder's `CLAUDE.md` loaded even with the setting off. The session log records each one loaded as an attachment of type `nested_memory`.

Alternatives rejected:

- **A line at the top of the kit's `CLAUDE.md`** saying its rules apply only to work on the kit. The file would still load, and each session would have to weigh the line against the rules below it.
- **Moving the kit's rules out of `CLAUDE.md`.** A session in the kit loads that file without any setup, and the rule that the repository is public has to reach every such session.
- **A setting in each consumer repository.** It is the same on every machine that has the kit, and a repository set up without it would not be covered.

## Consequences

- A consumer still importing `@.fieldkit/CLAUDE.md` loses the shared rules once the setting is on. `just install` says so when it adds the pattern, but no session reports it. The line has to be `@.fieldkit/KIT.md` before `just install` is next run on a machine with such a repository. `/kit-reconcile` does not check for this: only repositories set up before ADR 037 can have the old line.
- The pattern relies on the link being named `.fieldkit`, as the setup steps name it.
- Only 2.1.358 was tried. The memory documentation says that before 2.1.239 a pattern for a rules file matched only a link's target. It does not say whether `CLAUDE.md` did the same, so an older version might ignore this pattern without saying so.
- A machine gets the setting only when `just install` is run again.
