# The posting that follows a merge

Run by `merge`, by [SKILL.md](SKILL.md) step 1 and by a gate approval. The posting needs no stage's PR, whether `merge` or `SKILL.md` step 1 runs it. Forms are in `conventions/specs.md`, under the headings named.

## Posting the build notes

For a change built in stages, `<n>` its issue. Each merge of a stage, however it was made, is covered by exactly one posting, so a stage merged again is covered again. One posting may cover several.

1. Run `.fieldkit/scripts/change-state.py <n>` (in the kit, the main checkout's `scripts/change-state.py`): its `owed` line is the merged stages this posting adds, oldest merge first, and each row a stage's state. Non-zero exit: report what it printed and write nothing; the notes stay owed. Build notes count only from an `OWNER`, `MEMBER` or `COLLABORATOR` author. Read comments only by these, which print no record and no hidden notes: the first for the change's showing notes, the second for a stage's:

   ```sh
   gh issue view <n> --json comments --jq '.comments[] | select((.isMinimized | not) and (.body | startswith("## Build notes"))) | {authorAssociation, createdAt, id, url, body}'
   gh issue view <stage> --json comments --jq '.comments[] | select(.body | startswith("Changed by stage") or startswith("Steps ready") or startswith("Steps approved to build")) | {authorAssociation, createdAt, url, body}'
   ```

2. `owed: none`: post nothing, go to step 6.
3. Each stage being added, oldest merge first: did it disprove an assumption in the notes, depart from the plan (its PR body's **Changed from the plan**, unrelated fixes aside, and its gate comment), or change an interface a later stage relies on (read the diff: the body may not say)? Any of these, or a stage left already has a `Changed by stage <k>.` comment (`<k>` the stage added): re-read the stages left for which have to change.
4. Change each stage that has to change, before the post. A `Changed by` comment, issue edit or `Steps ready` refused here: no further write on that stage's issue, so no step is edited without its `Changed by` comment; the other stages still get theirs; then skip step 5.
   - Comment on its issue, first line `Changed by stage <k>.`: what has to change and why. That comment already there, from an `OWNER`, `MEMBER` or `COLLABORATOR` author: the stage still has to change, and the run does whatever below is missing.
   - Stage at its gate: comment only, steps and branch untouched. Any other: edit its issue, claimed or not. With `## Steps`, correct the steps the change reaches; else its one line. A step with a commit stays as written ("A stage's issue").
   - `Steps ready` comment and no pull request: post `Steps ready` again, unless one is already newer than the `Changed by` comment. Posted now or before, close that stage's steps stop as "Changes to the steps" step 4 in [STEPS.md](STEPS.md) does, test locations named, and carry on here instead of stopping there. No `Steps ready`: post none.
   - Tell the reviewer now, before the post, which stage, what and why, and propose any change to the brief.
5. Post the next notes on the change's issue as "The build notes" says, adding what each stage being added built (its PR body and diff, and its gate comment), oldest merge first, the second line naming the last stage merged. One line per stage added: `Stage <k>: <what step 3 found, or plan holds>. Has to change: <stages, or none>.` Give the reviewer the same line.
6. Owed or not, hide every build notes comment still showing but the newest. Its `id` is in step 1's first command, run again. Hide it as "Hiding a comment" in `STOP.md` says.

A refusal that skips step 5, or a write refused in step 5: tell the reviewer what is missing, carry on. The notes stay owed, so a later run does it all.

**The stop.** A stage has to change (step 3 or 4): for the rest of this run, claim and plan no stage, even one the message asks for or one whose steps were written with the plan, and take no word on a changed stage, neither to build it nor to approve or merge it at its gate: the reviewer has not seen what changed. Everything else goes on: `merge` its cleanup and report, `GATE.md`'s "Approved" its other steps, `SKILL.md` step 1 goes on to step 2. A word not taken: tell the reviewer it was not, and stop. Nothing left but claiming or planning a stage: the run ends there.
