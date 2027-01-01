# 082 - Build notes follow every merge, and a changed stage stops the run

## Decision

A change's build notes are posted after every merge of a stage. The `merge` skill posts them, the steps after a gate approval run the same posting, and a later `change-stage` run posts any still owed. Each posting says whether the plan still holds and edits each later stage that has to change. Where a later stage has to change, the run begins no stage, and takes neither an approval nor a word to build for a changed one. A later session that has not told the reviewer of the change names it and asks before it merges that stage or takes its word to build.

The rules are in [specs.md](../../conventions/specs.md), and the procedure is "Posting the build notes" in the `change-stage` skill's gate file.

## Reason

The notes were posted only by the steps after a gate approval. A stage merged by typing `/merge`, or by a run that stopped between the merge and the post, left them stale, and the next session planned from them. Nothing made anyone re-read the later stages when a merged one had disproved what they rest on.

Rejected:

- **Leaving a missed posting to the next `change-stage`.** The notes would stay wrong for as long as nobody started a stage, and the reviewer would hear of a changed stage long after the merge that changed it.
- **A plan impact section in the PR body.** It would be written before the gate, so it could not take account of what the gate changed, and the next agent reads the notes, not the PR.
- **Stopping after every merge.** Most stages change nothing that a later one rests on, and the reviewer would be asked about each.

## Consequences

- `/merge` on a stage's pull request reads the change's issue and writes to it, so it does more than merge.
- Amends [049](049-approval-does-not-start-the-next-stage.md): an approval that asks for the next stage does not get it when the merge changes a later stage.
- Amends [076](076-a-stage-stops-after-its-steps.md): a word to build is not taken for a changed stage in the run that finds the change, and a later session that has not told the reviewer of it names it and asks first.
- Amends [077](077-each-stage-keeps-a-record.md): a stage's record is also written as the build notes are posted, where a merged stage forces a change on it.
- Amends [054](054-a-change-is-an-issue.md): `change-stage` is no longer the only skill that posts the notes.
- A claimed stage can be edited by a session that does not hold it, which is why a session building one checks for the change before opening its pull request.
- The merged stage's own record is still not written when `/merge` is the only thing that runs.
- No automated test checks that an agent follows these rules.

> Amended by [086](086-drop-the-stage-record.md): there is no record, so posting the build notes writes none.
>
> Amended by [090](090-split-the-gate-file-and-give-each-rule-one-home.md): the procedure is in `skills/change-stage/NOTES.md`, which also says when a posting follows a merge and what a merge does to a later stage. `conventions/specs.md` keeps what the notes contain.
>
> Amended by [092](092-split-the-specs-convention.md): what the notes contain is in `conventions/specs-notes.md`.
