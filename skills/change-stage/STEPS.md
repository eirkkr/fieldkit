# The reviewer's answer at the steps stop

Reached from [SKILL.md](SKILL.md) step 2, state 3: the stage's steps are written and re-read, `Steps ready` is posted on the stage's issue, and the reviewer has not yet said to build. Forms are in `conventions/specs.md`, under the headings named. The reviewer's answer is one of four, or none of them: a message that is none says the stage is waiting for their word, and stops, as `SKILL.md` step 2 gives for a waiting stage.

A message that only started the run (`/change-stage <n>`) and an answer to "resume this stage?" are not the word to build. Nor is "carry on", which is the word to start a stage. A message that says to build this stage's steps (`build it`, `yes, build`) is, even when it started the run, but only for steps already posted: a run that writes or corrects them (`SKILL.md` step 4) takes no word to build.

A word to build that comes in the same message as changes to the steps is posted after the last `Steps ready` this run posts, so a new `Steps ready` never voids it. An ending that comes with changes or a step review is posted first, and the changes or the review's fix then suggest nothing. With the word to build in the same message as changes to the steps, make the changes, post `Steps ready`, post the word, then build. With a step review in it, run the review and do not post the word: the reviewer has not seen the findings, so the word comes in their next message.

## A step review

A *fresh* agent is a subagent given only what is listed here, nothing from this conversation.

1. Run it at the agent and effort proposed or the reviewer's change ("Sizing a suggestion" in `GATE.md`). Give it the stage's steps, the brief, the notes, `conventions/specs.md` and the repository, and ask for (or run the skill the reviewer named):
   - each `Done when` that running or looking at something could not check;
   - each step that breaks the stage rules ("Stages" and "A stage's issue");
   - anything a builder from the steps alone would have to guess.

   Ask it to rate each finding `BLOCKING` or `MINOR`, passing the definition's words ("Review", "Rating").
2. Reproduce each finding, then triage it: fix it by editing `## Steps`; edit it into the later stage that will handle it, with a comment there saying so; list it as an issue to file; or reject it with the reason.
3. Comment the findings, ratings and outcomes on the stage's issue as `## Review findings` ("Review"), `No findings.` when there are none. A round that fixed anything then comments what changed and posts `Steps ready` again, which voids older approvals ("A stage's issue").
4. Show the reviewer each finding with its outcome, and the counts of every round at this stop ("Review", "Counts"). Remove each `not confirmed` from `## Steps` and name where each step's tests go ("A stage's issue"). Look for an `at steps` ending ("What is said at a gate"): where one governs, suggest nothing. Otherwise close the stop as "Review", "When it is offered" says: suggest a review of any fix ("After a fix"), named with its size, reason, agent and effort ("Sizing a suggestion" in `GATE.md`). Say what has not been reviewed. Write the record ("Writing the record" in `GATE.md`). Stop.

Done when every finding has one of those outcomes, the round has its comment and the reviewer has the counts.

## A decline

The reviewer declines the suggested review of the steps, or says no more is needed.

1. Comment on the stage's issue `Review ended by the reviewer at steps (declined).` or `Review ended by the reviewer at steps (no more needed).`, with the choice of text "What is said at a gate" gives.
2. Suggest no review. Say what has not been reviewed, write the record ("Writing the record" in `GATE.md`), and stop.

## The word to build

Any clear yes to building, as above, save for a stage "The stop" in `GATE.md` holds. First read the stage's comments: a `Changed by` one from an `OWNER`, `MEMBER` or `COLLABORATOR` author, newer than the newest `Steps approved to build` (any, where there is none), that the reviewer has not been told of in this session: name it, ask whether to build the steps as they stand, and post no approval before a yes.

1. Comment on the stage's issue `Steps approved to build by @<login>.`, the login being the author of the change's `Plan approved.` comment.
2. Write the record ("Writing the record" in `GATE.md`), before building.
3. Put the session on the stage's branch as `SKILL.md` step 2, state 2 says, then go to step 5, matching the step numbers in `git log` subjects against the steps as state 1 does. Steps renumbered since the commits were made (a commit's step number names a step whose text differs from the commit's subject): write the record ("Writing the record" in `GATE.md`), tell the reviewer, and stop.

Suggest no review. A decline, if the same message made one, was posted first.

## Changes to the steps

1. Edit `## Steps` in the stage's issue. Word to build in the same message, and posted by this run: the reviewer has not seen a new or changed test location their message did not name, so write `not confirmed` beside each such one (`SKILL.md` step 5). One they named themselves is confirmed.
2. Comment what changed and why.
3. Post `Steps ready` again, which voids older approvals.
4. Where this run will post no word to build (step 1), remove each `not confirmed` from `## Steps` and name where each step's tests go ("A stage's issue"), so that a later word to build confirms them. Close the stop by the first that matches, saying what has not been reviewed:
   - `at steps` ending, a word to build this run posts, or a step review the message asked for: suggest nothing.
   - Changes the reviewer asked for: suggest a review of the steps ("Review", "After a fix").
   - Steps written or corrected otherwise (`SKILL.md` step 4, "Posting the build notes" in `GATE.md`): name each review worth running, or say none is.

   Size any named ("Sizing a suggestion" in `GATE.md`). Message asked for a step review: post no word to build, and run it ("A step review"). Else this run posts a word to build: post it and build (the opening paragraph), the record written by "The word to build" step 2. Else write the record ("Writing the record" in `GATE.md`), stop.
