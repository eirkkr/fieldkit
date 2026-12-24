# 080 - The mattpocock plugin is optional

## Decision

The change skills call three skills of the [mattpocock-skills](https://github.com/mattpocock/skills) plugin where it is installed: `mattpocock-skills:grilling` to ask the reviewer's planning questions, `mattpocock-skills:tdd` to build a step test-first, and `mattpocock-skills:code-review` for a change's PR review that nothing else names. The plugin is optional: without it, the change skills plan, build and review by the kit's own text. Where a plugin skill's pace or form differs from the kit's, the kit's wins.

The plugin's `wayfinder`, `to-spec`, `to-tickets` and `implement-spec` are not adopted.

This amends [054](054-a-change-is-an-issue.md), which rejected calling one named plugin's skills.

## Reason

Planning, building and review each carried text that these skills already supply.

ADR 054 gave two grounds against calling them:

- **A kit that calls a particular plugin breaks in a repo without it.** Nothing here depends on the plugin: the kit's own text stays as the fallback beside each call.
- **A reviewer may already have a review skill they trust.** The plugin's review is only a default. The review the reviewer names comes first, then what the repo's `## Reviews` table gives.

Rejected:

- **Requiring the plugin.** The kit could then drop its own text, but a repo without the plugin could not plan or build a change.
- **Keeping only the kit's own text.** The kit would go on maintaining what the plugin supplies.
- **Adopting the plugin's chain of `wayfinder`, `to-spec`, `to-tickets` and `implement-spec`.** It builds a whole spec on one integration branch, with no gate per stage ([041](041-stage-is-the-merge-unit.md)). All four also set `disable-model-invocation`, so a kit skill could not call them.

Other suites were looked at on 2026-11-09, and none was adopted whole, adding to the comparison in [054](054-a-change-is-an-issue.md):

- Superpowers has no issue record and no gate per stage.
- Spec Kit keeps its artifacts in repository files and has no formal gates.
- agent-skills approves the plan once and then runs autonomously.
- review-gates is a small plugin with no licence stated. Some of its ideas are borrowed, not its code.

No suite found combined approval gates, an issue as the record and a stage as the unit of merge.

## Consequences

- The kit keeps two paths. Each call sits beside the text it replaces, and a change to the rules has to hold for both.
- The plugin changes on its own schedule, and a new version can change what a skill does. These rules were tried against version 1.3.1.
- No test shows that an agent holds a plugin skill to the kit's rules.
- Claude Code has its own skill named `code-review`, so every call uses the plugin-qualified name.
