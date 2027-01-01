# The reviewer's answer at the steps stop

Reached from [SKILL.md](SKILL.md) step 2: state 3, where `Steps ready` is posted and the reviewer has not said to build; and states 1 and 2, an approved stage with no pull request, when the message asks for changes to the steps. The stage's comments are read as "Who an agent listens to" in `conventions/specs.md` says. A message that is none of the four answers below: say the stage is waiting for their word, and stop, as `SKILL.md` step 2 gives for a waiting stage.

A message that only started the run (`/change-stage <n>`), and an answer to "resume this stage?", are not the word to build. Nor is an approval, of the plan or of a stage's PR, or "carry on", which is the word to start a stage. A message that says to build this stage's steps (`build it`, `yes, build`) is, even when it started the run, but only for steps already posted: a run that writes or corrects them (`SKILL.md` step 4) takes no word to build.

A word to build in the same message as changes to the steps is not taken, as the reviewer has not seen the steps as changed: make the changes ("Changes to the steps") and tell them it was not. Nor is one in the same message as a step review: run the review, post no word, and it comes in their next message. An ending that comes with any other answer is posted first ("A decline").

## A step review

1. Run it at the agent and effort proposed or the reviewer's change ("Sizing a suggestion" in `STOP.md`). Give it the stage's steps, the brief, the notes, `conventions/specs.md`, `conventions/specs-stage.md` and the repository, and ask for (or run the skill the reviewer named):
   - each `Done when` that running or looking at something could not check;
   - each step that breaks the stage rules ("Stages" and "A stage's issue" in `conventions/specs-stage.md`);
   - anything a builder from the steps alone would have to guess.

   Ask it to rate each finding `BLOCKING` or `MINOR`, passing the definition's words ("Review", "Rating" in `conventions/specs-review.md`).
2. Reproduce each finding, then triage it: fix it by editing `## Steps`, a committed step's fix going in a new one ("A stage's issue" in `conventions/specs-stage.md`); edit it into the later stage that will handle it ("A stage's issue" in `conventions/specs-stage.md`); list it as an issue to file; or reject it with the reason. "Review", "After a fix" in `conventions/specs-review.md` says when a finding is left instead.
3. Post the findings comment on the stage's issue ("Review", "Findings" in `conventions/specs-review.md`). A round that fixed anything then comments what changed and posts `Steps ready` again.
4. Show the reviewer each finding with its outcome, and the counts of every round at this stop ("Review", "Counts" in `conventions/specs-review.md`). Name where each step's tests go. Close the stop ("Closing a stop" in `STOP.md`), the review "After a fix" in `conventions/specs-review.md` gives applying.

Done when every finding has an outcome, the round has its comment and the reviewer has the counts.

## A decline

The reviewer declines the suggested review of the steps, or says no more is needed.

1. Comment `Review ended by the reviewer at steps.` on the stage's issue.
2. Close the stop ("Closing a stop" in `STOP.md`), the ending just posted governing.

## The word to build

Any clear yes to building, as above, save for a stage that a posting earlier in this run holds ("The stop" in `NOTES.md`). First run the state script again (`SKILL.md` step 1.4). Where the stage's row says `changed <URL>` for a comment the reviewer has not been told of in this session: name it, ask whether to build the steps as they stand, and post no approval before a yes.

1. Comment `Steps approved to build by @<login>.` on the stage's issue, the login being the author of the change's `Plan approved.` comment.
2. Put the session on the stage's branch as `SKILL.md` step 2, state 2 says, then go to step 5, matching the step numbers in `git log` subjects against the steps. Steps renumbered since the commits were made (a commit's step number names a step whose text differs from its subject): tell the reviewer, and stop.

Suggest no review of the steps.

## Changes to the steps

An ending of the reviews that came with the message is posted first, by "A decline" step 1, unless it already has been.

1. Edit `## Steps` in the stage's issue, a committed step staying as written ("A stage's issue" in `conventions/specs-stage.md`). On an approved stage, post `Steps ready` before the edit too, so a run that dies in between leaves no approval standing over changed steps.
2. Comment what changed and why.
3. Post `Steps ready` again, which voids older approvals.
4. Name where each step's tests go, so that a later word to build confirms them. A word to build in the message: say it was not taken. A step review the message asked for is run now, in place of closing the stop, and nothing else is suggested ("A step review"). Else close the stop ("Closing a stop" in `STOP.md`). The reviews that apply:
   - Changes the reviewer asked for: a review of the steps ("Review", "After a fix" in `conventions/specs-review.md`).
   - Steps written or corrected otherwise (`SKILL.md` step 4, "Posting the build notes" in `NOTES.md`): each worth running.
