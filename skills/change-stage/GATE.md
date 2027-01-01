# The reviewer's answer at a gate

Reached from [SKILL.md](SKILL.md) when a stage is at its gate and the reviewer has answered.

Moved: "Posting the build notes" and "The stop" in `NOTES.md`; "Sizing a suggestion", "One comment, edited in place" and "Hiding a comment" in `STOP.md`.

At a gate, first find the stage's PR - `gh pr list --head <branch>`, the branch its steps name - and put the session on the branch as `SKILL.md` step 2, state 1 does on a yes, asking nothing and building nothing. Done when the PR found closes this stage's issue.

## A review asked for

1. Run what the reviewer asked for: the skills they named, or the axes of "Review" in `conventions/specs-review.md` they chose; asked without naming one, what "Review", "Which skills" in `conventions/specs-review.md` picks. Whatever runs rates each finding `BLOCKING` or `MINOR`, its request passing the definition's words ("Review", "Rating" in `conventions/specs-review.md`). Each axis below is a fresh agent, run in parallel, at the agent and effort proposed or the reviewer's change ("Sizing a suggestion" in `STOP.md`). A review reads `git diff origin/<default>...HEAD`, the whole PR.

   - **Conventions.** Give it that diff and the repo's convention docs. It reports each place the diff breaks one, and each thing a person will read that is not in plain words.
   - **Requirements.** Give it the diff, the stage's steps, the brief's requirements and the PR body's **Changed from the plan**, saying the unrelated fixes named there are expected. It reports each requirement the stage claims and misses, each with no test behind it, and each thing built that none asked for.

   `mattpocock-skills:code-review` on a change's PR, however chosen:
   - Call it from the main agent, not a subagent, giving each of its two axis agents the size's model and effort.
   - Fixed point: `origin/<default>`.
   - In the call, give the spec (the stage's steps and the brief's requirements); say the tracker is GitHub through `gh` and that unrelated fixes named under **Changed from the plan** are expected; ask for a `BLOCKING` or `MINOR` rating on each finding, with the definition's words in each axis agent's prompt.
   - Standards axis also reports each thing a person will read that is not in plain words; Spec axis, each requirement the stage claims with no test behind it.
   - Each axis agent reviews directly and starts no agents.
2. Reproduce each finding, then give it an outcome, `KIT.md`'s "Findings" saying which: fixed here as a commit; edited into the later stage that will handle it ("A stage's issue" in `conventions/specs-stage.md`); waiting; an issue to file, waiting too until answered; or rejected with the reason. "Review", "After a fix" in `conventions/specs-review.md` says when a finding is left instead.
3. Post the findings comment on the PR ("Review", "Findings" in `conventions/specs-review.md`), and rewrite the Review line from the comments ("The PR body" in `conventions/specs-stage.md`).
4. `gh pr checks --watch`. Show the reviewer, in one message, the findings and outcomes, the counts of every round on this PR ("Review", "Counts" in `conventions/specs-review.md`) and what waits for them with what you propose and why, then close the stop ("Closing a stop" in `STOP.md`), the review "After a fix" in `conventions/specs-review.md` gives applying.

Done when every finding has an outcome, each waiting one is in the PR body, the round has its comment, the reviewer has the counts and the full check passes.

## Sent back

Any answer asking for something to change, an answer about a finding aside ("A finding answered"; a message holding both gets both). An ending that comes with it ("fix X, no more reviews") goes first ("A review ended"). A review asked for in the same message runs after step 3, as "A review asked for", in place of step 4; its report also shows what changed.

1. Fix it on the stage's branch and PR, as plain commits. The steps stay as written.
2. Write what was asked and what changed into the PR's gate comment ("What is said at a gate" in `conventions/specs-stage.md`; "One comment, edited in place" in `STOP.md`), and bring the PR body up to date, its Review line rewritten from the comments ("The PR body" in `conventions/specs-stage.md`).
3. `gh pr checks --watch`.
4. Show the reviewer what changed, then close the stop ("Closing a stop" in `STOP.md`), the review "After a fix" in `conventions/specs-review.md` gives applying.

## A finding answered

The reviewer answers a waiting finding, or moves any finding to another outcome, undoing a fix included.

Before the PR is open: do step 1, take the finding off the comment on the stage's issue that lists it, and go on where `SKILL.md` step 2 puts the stage. A fix is made on the stage's branch, entered as `SKILL.md` step 2, state 1 does; with no branch cut yet, note the answer on that comment and fix it once the word to build has cut one.

With a PR open:

1. Do what they said: fix it on the stage's branch through `push`; edit it into a later stage ("A stage's issue" in `conventions/specs-stage.md`); file the issue; reject it; or revert the fix they want undone. Where they leave its decision unsettled, propose an issue and file it on their yes.
2. Where a review found it, give the new outcome in that round's `## Review findings` comment, edited as "One comment, edited in place" step 3 in `STOP.md` does.
3. Take it off **Waiting on you**, name an unrelated fix under **Changed from the plan**, and write the answer into the PR's gate comment ("What is said at a gate" in `conventions/specs-stage.md`).
4. After a push, `gh pr checks --watch`. Report, then close the stop as "Sent back" step 4 does.

Done when the finding is off the list, and its round's comment gives what became of it.

## A review ended

The reviewer declines the suggested reviews, or says no more is needed. With another ask in the same message, do steps 1 and 2, then that other outcome, and skip step 3 ("An ending with another ask" in `STOP.md`).

1. Comment the ending on the PR, in the form "How an ending is written" in `conventions/specs-review.md` gives.
2. Rewrite the PR body's Review line from the comments ("The PR body" in `conventions/specs-stage.md`).
3. Close the stop ("Closing a stop" in `STOP.md`), the ending just posted governing.

Done when the ending is a comment on the PR and the Review line carries it. A run that dies after step 1 is repaired by the next rewrite of the line.

## Approved

Any clear yes is approval, and the word to merge, save where `SKILL.md` step 2 asks what was meant, and for a stage "The stop" in `NOTES.md` holds. Findings still waiting do not stop the merge; name them again once it has happened. An ending that comes with it ("looks good, no review needed") goes first ("A review ended").

1. Write down what the gate decided ("What is said at a gate" in `conventions/specs-stage.md`): in the PR's gate comment ("One comment, edited in place" in `STOP.md`); in the brief with its comment if the plan changed ("The brief" in `conventions/specs-plan.md`; where that alters the build notes, "The build notes" in `conventions/specs-notes.md`); in an ADR committed to the stage's branch if it outlasts the change. Rewrite the PR body's Review line from the comments ("The PR body" in `conventions/specs-stage.md`), so that a run that died after an ending still records it.
2. File the issues the reviewer said yes to.
3. Merge through the `merge` skill. The approval survives one push, step 1's ADR commit, and the approved sha is the head it leaves; a fix the reviewer asked for is not that push. A finding met now is handled as the `merge` skill says. `merge` stops without merging: stop.

Change of one pull request: the merge closes the change. Report the merge, stop.

Change built in stages, carry on:

4. Run "Posting the build notes" in `NOTES.md`: it posts what `merge` did not, and nothing where `merge` posted them.
5. Run the state script again (`SKILL.md` step 1.4): its `notes` line should count one showing. More than one, where a hide was refused, is no reason to stop.
6. Report the stage has merged. Something under the brief's Not yet specified can now be said in a line: propose it as a stage; on the reviewer's yes, add it to the brief with its comment ("The brief" in `conventions/specs-plan.md`) and create its sub-issue ("A stage's issue" in `conventions/specs-stage.md`).
7. That was the last stage: go on to [FINAL-REVIEW.md](FINAL-REVIEW.md), which offers the final review and takes the answer.

Then stop, unless the approval also asked for the next stage and no posting in this run, `merge`'s included, set "The stop" of `NOTES.md`: then start again at `SKILL.md` step 1, which takes that stage up to its steps. The build waits for the word to build (`STEPS.md`).
