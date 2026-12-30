# The reviewer's answer at the steps stop

Reached from [SKILL.md](SKILL.md) step 2, state 3: the stage's steps are written and re-read, `Steps ready` is posted on the stage's issue, and the reviewer has not yet said to build. It is also reached from states 1 and 2, an approved stage with no pull request, when the message asks for changes to the steps ("Changes to the steps"). Forms are in `conventions/specs.md`, under the headings named. Every read of the stage's comments is filtered as `SKILL.md` step 1.2 does. The reviewer's answer is one of four, or none of them: a message that is none says the stage is waiting for their word, and stops, as `SKILL.md` step 2 gives for a waiting stage.

A message that only started the run (`/change-stage <n>`) and an answer to "resume this stage?" are not the word to build. Nor is "carry on", which is the word to start a stage. A message that says to build this stage's steps (`build it`, `yes, build`) is, even when it started the run, but only for steps already posted: a run that writes or corrects them (`SKILL.md` step 4) takes no word to build.

A word to build that comes in the same message as changes to the steps is not taken: the reviewer has not seen the steps as changed. Make the changes ("Changes to the steps"), which posts `Steps ready` and stops, and tell the reviewer the word was not taken. An ending that comes with changes or a step review is posted first, and the changes or the review's fix then suggest nothing. With a step review in the message as well as the word to build, run the review and do not post the word: the reviewer has not seen the findings, so the word comes in their next message.

## A step review

A *fresh* agent is a subagent given only what is listed here, nothing from this conversation.

1. Run it at the agent and effort proposed or the reviewer's change ("Sizing a suggestion" in `STOP.md`). Give it the stage's steps, the brief, the notes, `conventions/specs.md` and the repository, and ask for (or run the skill the reviewer named):
   - each `Done when` that running or looking at something could not check;
   - each step that breaks the stage rules ("Stages" and "A stage's issue");
   - anything a builder from the steps alone would have to guess.

   Ask it to rate each finding `BLOCKING` or `MINOR`, passing the definition's words ("Review", "Rating").
2. Reproduce each finding, then triage it: fix it by editing `## Steps`; edit it into the later stage that will handle it, with a comment there saying so; list it as an issue to file; or reject it with the reason. A fix to a step with a commit on the stage's branch goes in a new step ("Changes to the steps" step 1). "Review", "After a fix" says when a finding is left instead.
3. Comment the findings, ratings and outcomes on the stage's issue as `## Review findings` ("Review"), `No findings.` when there are none. A round that fixed anything then comments what changed and posts `Steps ready` again, which voids older approvals ("A stage's issue").
4. Show the reviewer each finding with its outcome, and the counts of every round at this stop ("Review", "Counts"). Name where each step's tests go ("A stage's issue"). Close the stop ("Closing a stop" in `STOP.md`), the review "After a fix" gives applying.

Done when every finding has an outcome, the round has its comment and the reviewer has the counts.

## A decline

The reviewer declines the suggested review of the steps, or says no more is needed.

1. Comment on the stage's issue `Review ended by the reviewer at steps.` ("What is said at a gate").
2. Close the stop ("Closing a stop" in `STOP.md`), the ending just posted governing.

## The word to build

Any clear yes to building, as above, save for a stage that a posting earlier in this run holds ("The stop" in `NOTES.md`). First run the state script again (`SKILL.md` step 1.4). Where the stage's row says `changed <URL>` for a comment the reviewer has not been told of in this session: name it, ask whether to build the steps as they stand, and post no approval before a yes.

1. Comment on the stage's issue `Steps approved to build by @<login>.`, the login being the author of the change's `Plan approved.` comment.
2. Put the session on the stage's branch as `SKILL.md` step 2, state 2 says, then go to step 5, matching the step numbers in `git log` subjects against the steps as state 1 does. Steps renumbered since the commits were made (a commit's step number names a step whose text differs from the commit's subject): tell the reviewer, and stop.

Suggest no review. A decline, if the same message made one, was posted first.

## Changes to the steps

An ending of the reviews that came with the message is posted first, by "A decline" step 1, unless it already has been.

1. Edit `## Steps` in the stage's issue. On an approved stage, post `Steps ready` before the edit as well as after it (step 3), so a run that dies in between leaves no approval standing over changed steps. A step with a commit on the stage's branch, here or on `origin`, stays as written: what has to change in its work is a new step after the last.
2. Comment what changed and why.
3. Post `Steps ready` again, which voids older approvals.
4. Name where each step's tests go ("A stage's issue"), so that a later word to build confirms them. A word to build in the message: say it was not taken. Close the stop ("Closing a stop" in `STOP.md`). A step review the message asked for governs as an ending does, and is then run ("A step review"). The reviews that apply:
   - Changes the reviewer asked for: a review of the steps ("Review", "After a fix").
   - Steps written or corrected otherwise (`SKILL.md` step 4, "Posting the build notes" in `NOTES.md`): each worth running.
