# The reviewer's answer at a gate

Reached from [SKILL.md](SKILL.md) when a stage is at its gate and the reviewer has answered. Forms are in `conventions/specs.md`, under the headings named.

Moved: "Posting the build notes" and "The stop" in `NOTES.md`; "Sizing a suggestion", "One comment, edited in place" and "Hiding a comment" in `STOP.md`.

At a gate, find the stage's PR first - `gh pr list --head <branch>`, the branch being the one its steps name - and put the session on it as `SKILL.md` step 2, state 1 does (skip its question and its step 5). Done when the PR found closes this stage's issue.

## A review asked for

A *fresh* agent is a subagent given only what is listed here, nothing from this conversation.

1. Run what the reviewer asked for: the skills they named, or the axes of "Review" they chose. Asked without naming one: what "Review", "Which skills" picks. Whatever runs (an axis, a named skill, the one "Which skills" picks) rates each finding `BLOCKING` or `MINOR`, its request passing the definition's words ("Review", "Rating"). Each axis below is a fresh agent, run in parallel, at the agent and effort proposed or the reviewer's change ("Sizing a suggestion" in `STOP.md`).

   A review reads `git diff origin/<default>...HEAD`, the whole PR, however much an earlier one read ("Review", "After a fix").

   - **Conventions.** Give it that diff and the repo's convention docs. It reports each place the diff breaks one, and each thing a person will read that is not in plain words.
   - **Requirements.** Give it the same diff, the stage's steps, the brief's requirements and the PR body's **Changed from the plan**, saying the unrelated fixes named there are expected. It reports each requirement the stage claims and misses, each with no test behind it, and each thing built that none asked for.

   `mattpocock-skills:code-review` on a change's PR, however chosen:
   - Call it from the main agent, not a subagent, giving each of its two axis agents the size's model and effort ("Sizing a suggestion" in `STOP.md`).
   - Fixed point: `origin/<default>`.
   - In the call, give the spec (the stage's steps and the brief's requirements); say the tracker is GitHub through `gh` and that unrelated fixes named under **Changed from the plan** are expected; ask for a `BLOCKING` or `MINOR` rating on each finding, with the definition's words in each axis agent's prompt.
   - Standards axis also reports each thing a person will read that is not in plain words; Spec axis, each requirement the stage claims with no test behind it.
   - Each axis agent reviews directly and starts no agents.
2. Reproduce each finding, then triage as "Review", "Findings" says: fix it here as a commit; edit it into the later stage that will handle it, with a comment there saying so; leave it waiting, listed under **Waiting on you** in the PR body; list it as an issue to file, under **Waiting on you** too until answered; or reject it with the reason. On a PR approved on GitHub, no fix is pushed without the reviewer's yes, so each one waits. "Review", "After a fix" says when a finding is left instead.
3. Comment the findings, ratings and outcomes on the PR as `## Review findings` ("Review"), naming the head read and whether it covered both axes, `No findings.` when there are none, so every round leaves its comment; rewrite the Review line from the comments ("The PR body").
4. `gh pr checks --watch`. Show the reviewer, in one message, the findings and outcomes, the counts of every round on this PR ("Review", "Counts") and what waits for them with what you propose and why, then close the stop as "Review", "When it is offered" says, looking for the newest ending comment on the PR ("What is said at a gate"): where one governs, suggest nothing. Else suggest a review where "After a fix" gives one, named with its size, reason, agent and effort ("Sizing a suggestion" in `STOP.md`). Stop.

Done when every finding has an outcome, each waiting one is in the PR body, the round has its comment, the reviewer has the counts and the full check passes.

## Sent back

Any answer asking for something to change is this one, an answer about a finding aside ("A finding answered"; a message holding both gets both). An ending that comes with it ("fix X, no more reviews") is recorded first, by "A review ended" steps 1 and 2, and the fix follows. A review asked for in the same message runs after step 3, as "A review asked for", in place of step 4; its report also shows what changed.

1. Fix it on the stage's branch, as plain commits.
2. Write what was asked and what changed into the PR's gate comment ("What is said at a gate"; "One comment, edited in place" in `STOP.md`); bring the PR body up to date, its Review line rewritten from the comments ("The PR body").
3. `gh pr checks --watch`.
4. Show the reviewer what changed, then close the stop as "Review", "When it is offered" says, looking for the newest ending comment on the PR ("What is said at a gate"): where one governs, suggest nothing. Else suggest a review where "After a fix" gives one, named with its size, reason, agent and effort ("Sizing a suggestion" in `STOP.md`). Stop.

## A finding answered

The reviewer answers a waiting finding, or moves any finding to another outcome, undoing a fix included. Before the PR is open there is none to find: do step 1, take the finding off the comment on the stage's issue that lists it, and go on where `SKILL.md` step 2 puts the stage. A fix then is made on the stage's branch, entered as `SKILL.md` step 2, state 1 does; with no branch cut yet, note the answer on that comment and fix it once the word to build has cut one. With a PR open:

1. Do what they said: fix it on the stage's branch through `push`; edit it into a later stage, with a comment there; file the issue; reject it; or revert the fix they want undone. Where they leave its decision unsettled, propose an issue and file it on their yes.
2. Where a review found it, edit that round's `## Review findings` comment to give the new outcome (the command in "One comment, edited in place" step 3 in `STOP.md`).
3. Take it off **Waiting on you**, name an unrelated fix under **Changed from the plan**, and write the answer into the PR's gate comment ("What is said at a gate").
4. After a push, `gh pr checks --watch`. Report, then close the stop as "Sent back" step 4 does.

Done when the finding is off the list, and its round's comment gives what became of it.

## A review ended

The reviewer declines the suggested reviews, or says no more is needed ("Review"). With another ask in the same message, do steps 1 and 2, then that other outcome, and skip step 3: nothing is suggested, and a review the reviewer asked for still runs, as "A review asked for".

1. Comment the ending on the PR, in the form "What is said at a gate" gives.
2. Rewrite the PR body's Review line from the comments ("The PR body").
3. Suggest no review. Say what has not been reviewed, and stop.

Done when the ending is a comment on the PR and the Review line carries it. A run that dies after step 1 is repaired by the next rewrite of the line, which reads the comments again.

## Approved

Any clear yes is approval (save for a stage "The stop" in `NOTES.md` holds), and the word to merge, unless another stage waits for the word to build and the yes says neither, or a finding waits on the PR and the yes is a bare one answering no question that named one action: `SKILL.md` step 2 asks first. An approval or a word to merge that comes while findings wait still merges, and the unanswered ones are named again once it has. An ending that comes with it ("looks good, no review needed") is recorded first, by "A review ended" steps 1 and 2, and the approval then runs as below.

1. Write down what the gate decided ("What is said at a gate"): in the PR's gate comment ("One comment, edited in place" in `STOP.md`); in the brief with its comment if the plan changed; in an ADR committed to the stage's branch if it outlasts the change. Rewrite the PR body's Review line from the comments ("The PR body"), so a run that died after an ending still merges with it recorded.
2. File the issues the reviewer said yes to.
3. Merge through the `merge` skill. Step 1's ADR commit is the only push the approval survives: the approved sha is the head it leaves. A fix the reviewer asked for is not that push. A finding met now is handled as the `merge` skill says. `merge` stops without merging: stop.

Change of one pull request: the merge closes the change. Report the merge, stop.

Change built in stages, carry on:

4. Run "Posting the build notes" in `NOTES.md`. `merge` ran it in step 3, so this posts nothing where `merge` posted them, and posts them where it did not.
5. Run the state script again (`SKILL.md` step 1.4): its `notes` line should count one showing. More than one, where a hide was refused, is no reason to stop: carry on.
6. Report the stage has merged. Something under the brief's Not yet specified can now be said in a line: propose it as a stage; on the reviewer's yes, add it to the brief with its comment and create its sub-issue.
7. That was the last stage: offer the final review ("The final review") with its size, agent and effort ("Sizing a suggestion" in `STOP.md`), ask whether to close the change. [FINAL-REVIEW.md](FINAL-REVIEW.md) takes the answer to either.

Then stop, unless the approval also asked for the next stage and no posting in this run, `merge`'s included, set "The stop" of `NOTES.md`: then start again at SKILL.md, step 1, which takes that stage up to its steps. The build waits for the reviewer's word to build (`STEPS.md`); the approval, and "carry on", are not that word.
