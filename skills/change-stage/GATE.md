# The reviewer's answer at a gate

Reached from [SKILL.md](SKILL.md) when a stage is at its gate and the reviewer has answered. Forms are in `conventions/specs.md`, under the headings named.

Other skills use three sections here: "Posting the build notes" (`merge` runs it, and `change-plan` takes its hide command), and "Sizing a suggestion" (`change-plan`, `pr` and `push`) and "Writing the record" (`change-plan` and `pr`). The posting needs no stage's PR, whether `merge` or `SKILL.md` step 1 runs it. At a gate, find the stage's PR first - `gh pr list --head <branch>`, the branch being the one its steps name - and put the session on it: by the "On yes" procedure of `SKILL.md` step 2, state 1 (skip its question and its step 5). Done when the PR found closes this stage's issue.

## A review asked for

A *fresh* agent is a subagent given only what is listed here, nothing from this conversation.

1. Run what the reviewer asked for: the skills they named, or the axes of "Review" they chose. Asked without naming one: what "Review", "Which skills" picks. Whatever runs (an axis, a named skill, the one "Which skills" picks) rates each finding `BLOCKING` or `MINOR`, its request passing the definition's words ("Review", "Rating"). Each axis below is a fresh agent, run in parallel, at the agent and effort proposed or the reviewer's change ("Sizing a suggestion").

   A review reads `git diff <start>...HEAD`, `<start>` being `origin/<default>`. Only a review of a fix starts later, at the head read by the last review that covered both axes, where one has: say the work before it was reviewed already, so nothing outside the diff counts as missing.

   - **Conventions.** Give it that diff and the repo's convention docs. It reports each place the diff breaks one, and each thing a person will read that is not in plain words.
   - **Requirements.** Give it the same diff, the stage's steps, the brief's requirements and the PR body's **Changed from the plan**, saying the unrelated fixes named there are expected. It reports each requirement the stage claims and misses, each with no test behind it, and each thing built that none asked for.

   On an ordinary pull request, however run: the spec is the issue it closes, else its body, and the unrelated fixes expected are those its body names.

   `mattpocock-skills:code-review` on a pull request, however chosen:
   - Call it from the main agent, not a subagent, giving each of its two axis agents the size's model and effort ("Sizing a suggestion").
   - Fixed point: `<start>`, as above.
   - In the call, give the spec (the stage's steps and the brief's requirements); say the tracker is GitHub through `gh` and that unrelated fixes named under **Changed from the plan** are expected; ask for a `BLOCKING` or `MINOR` rating on each finding, with the definition's words in each axis agent's prompt.
   - Standards axis also reports each thing a person will read that is not in plain words; Spec axis, each requirement the stage claims with no test behind it.
   - Each axis agent reviews directly and starts no agents.
2. Reproduce each finding, then triage as "Review", "Findings" says: fix it here as a commit; edit it into the later stage that will handle it, with a comment there saying so; leave it waiting, listed under **Waiting on you** in the PR body; list it as an issue to file, under **Waiting on you** too until answered; or reject it with the reason. On a PR approved on GitHub, no fix is pushed without the reviewer's yes, so each one waits.
3. Comment the findings, ratings and outcomes on the PR as `## Review findings` ("Review"), naming the head read, `No findings.` when there are none, so every round leaves its comment; rewrite the Review line from the comments ("The PR body").
4. `gh pr checks --watch`. Show the reviewer, in one message, the findings and outcomes, the counts of every round on this PR ("Review", "Counts") and what waits for them with what you propose and why, then close the stop as "Review", "When it is offered" says, looking for the newest ending comment on the PR ("What is said at a gate"): one governs, so suggest nothing. Else suggest a review of any fix made here ("After a fix"), named with its size, reason, agent and effort ("Sizing a suggestion"). Write the record ("Writing the record"). Stop.

Done when every finding has one of those outcomes, each waiting one is in the PR body, the round has its comment, the reviewer has the counts and the full check passes.

## Sent back

Any answer asking for something to change is this one, an answer about a finding aside ("A finding answered"; a message holding both gets both). An ending that comes with it ("fix X, no more reviews") is recorded first, by "A review ended" steps 1 and 2, and the fix follows. A review asked for in the same message runs after the fix, as "A review asked for", in place of step 4's suggestion.

1. Fix it on the stage's branch, as plain commits.
2. Write what was asked and what changed into the PR's gate comment ("What is said at a gate"; "One comment, edited in place"); bring the PR body up to date, its Review line rewritten from the comments ("The PR body").
3. `gh pr checks --watch`.
4. Show the reviewer what changed, then close the stop as "Review", "When it is offered" says, looking for the newest ending comment on the PR ("What is said at a gate"): one governs, so suggest nothing. Else suggest a review of the diff of any fix ("After a fix"), named with its size, reason, agent and effort ("Sizing a suggestion"). Write the record ("Writing the record"). Stop.

## A finding answered

The reviewer answers a waiting finding, or moves any finding to another outcome, undoing a fix included. Before the PR is open there is none to find: do step 1, take the finding off the comment on the stage's issue that lists it, and go on where `SKILL.md` step 2 puts the stage. A fix then is made on the stage's branch, entered as step 2, state 1's "On yes" does; with no branch cut yet, note the answer on that comment and fix it once the word to build has cut one. With a PR open:

1. Do what they said: fix it on the stage's branch through `push`; edit it into a later stage, with a comment there; file the issue; reject it; or revert the fix they want undone. Where they leave its decision unsettled, propose an issue and file it on their yes.
2. Where a review found it, edit that round's `## Review findings` comment to give the new outcome (the command in "One comment, edited in place" step 3).
3. Take it off **Waiting on you**, name an unrelated fix under **Changed from the plan**, and write the answer into the PR's gate comment ("What is said at a gate").
4. After a push, `gh pr checks --watch`. Report, then close the stop as "Sent back" step 4 does, its one "Writing the record" included.

Done when the finding is off the list, and its round's comment and the record's `outcomes` give what became of it.

## A review ended

The reviewer declines the suggested reviews, or says no more is needed ("Review"). With another ask in the same message, do steps 1 and 2, then that other outcome, and skip step 3: nothing is suggested, and a review the reviewer asked for still runs, as "A review asked for".

1. Comment the ending on the PR, in the form and with the choice of text "What is said at a gate" gives.
2. Rewrite the PR body's Review line from the comments ("The PR body").
3. Suggest no review. Say what has not been reviewed, write the record ("Writing the record"), and stop.

Done when the ending is a comment on the PR and the Review line carries it. A run that dies after step 1 is repaired by the next rewrite of the line, which recounts from the comments.

## Approved

Any clear yes is approval (save for a stage "The stop" holds), and the word to merge, unless another stage waits for the word to build and the yes says neither, or a finding waits on the PR and the yes is a bare one answering no question that named one action: `SKILL.md` step 2 asks first. An approval or a word to merge that comes while findings wait still merges, and the unanswered ones are named again once it has. An ending that comes with it ("looks good, no review needed") is recorded first, by "A review ended" steps 1 and 2, and the approval then runs as below.

1. Write down what the gate decided ("What is said at a gate"): in the PR's gate comment ("One comment, edited in place"); in the brief with its comment if the plan changed; in an ADR committed to the stage's branch if it outlasts the change. Rewrite the PR body's Review line from the comments ("The PR body"), so a run that died after an ending still merges with it recorded.
2. File the issues the reviewer said yes to.
3. Merge through the `merge` skill. Step 1's ADR commit is the only push the approval survives: the approved sha is the head it leaves. A fix the reviewer asked for is not that push. A finding met now is handled as the `merge` skill says. `merge` stops without merging: write the record ("Writing the record") first.

Change of one pull request: the merge closes the change. Write the record ("Writing the record"), report the merge, stop.

Change built in stages, carry on:

4. Run "Posting the build notes", below. `merge` ran it in step 3, so this posts nothing where `merge` posted them, and posts them where it did not.
5. Check that one build notes comment is showing on the change's issue. More than one, where a hide was refused, is no reason to stop: carry on.
6. Report the stage has merged. Something under the brief's Not yet specified can now be said in a line: propose it as a stage; on the reviewer's yes, add it to the brief with its comment and create its sub-issue.
7. That was the last stage: offer the final review ("The final review") with its size, agent and effort ("Sizing a suggestion"), ask whether to close the change. The offer is a row in the change's issue record ([FINAL-REVIEW.md](FINAL-REVIEW.md)).

Write the record ("Writing the record"), before stopping or before the next stage.

Then stop, unless the approval also asked for the next stage and no posting in this run, `merge`'s included, set "The stop": then start again at SKILL.md, step 1, which takes that stage up to its steps. The build waits for the reviewer's word to build (`STEPS.md`); the approval, and "carry on", are not that word.

## Posting the build notes

For a change built in stages, `<n>` its issue.

1. Read notes and merges. Build notes count only from an `OWNER`, `MEMBER` or `COLLABORATOR` author. Stage merged: its sub-issue, closed ones included (`gh issue view <n> --json subIssues`), lists a pull request (`gh issue view <stage> --json closedByPullRequestsReferences`) that has merged (`gh pr view <pr> --json state,mergedAt`; the list holds open ones too). Merge order: `mergedAt`. The stage `merge` has just merged counts, its issue closed yet or not: GitHub closes it a moment after.
2. Owed: a stage merged after the stage the newest notes' second line names, or any stage merged while that line reads `Through the plan.`. Not owed: post nothing, go to step 6.
3. Each stage being added, oldest merge first: did it disprove an assumption in the notes, depart from the plan (its PR body's **Changed from the plan**, unrelated fixes aside, and its gate comment), or change an interface a later stage relies on (read the diff: the body may not say)? Any of these, or a stage left already has a `Changed by stage <k>.` comment (`<k>` the stage added): re-read the stages left for which have to change.
4. Change each stage that has to change, before the post. A `Changed by` comment, issue edit or `Steps ready` refused here: no further write on that stage's issue, so no step is edited without its `Changed by` comment; the other stages still get theirs; then skip step 5.
   - Comment on its issue, first line `Changed by stage <k>.`: what has to change and why. That comment already there, from an `OWNER`, `MEMBER` or `COLLABORATOR` author: the stage still has to change, and the run does whatever below is missing.
   - Stage at its gate: comment only, steps and branch untouched. Any other: edit its issue, claimed or not. With `## Steps`, correct the steps the change reaches; else its one line. A step with a commit on its branch, here or on `origin`, stays as written: what has to change in its work is a new step after the last.
   - `Steps ready` comment and no pull request: post `Steps ready` again, unless one is already newer than the `Changed by` comment. Posted now or before, close that stage's steps stop as "Changes to the steps" step 4 in [STEPS.md](STEPS.md) does, test locations named, and carry on here instead of stopping there, its record left to the next bullet. No `Steps ready`: post none.
   - Write that stage's record ("Writing the record"): a work row for the changes stage `<k>` forced on it. A stage at its gate has the row too, saying it got the comment alone. A record that can be neither edited nor posted new holds nothing back: tell the reviewer which row is missing, and go on.
   - Tell the reviewer now, before the post, which stage, what and why, and propose any change to the brief.
5. Post: read the newest, carry it forward with what each stage being added built (its PR body and diff, and its gate comment), oldest merge first, and post it whole on the change's issue ("The build notes"), second line naming the last stage merged. One line per stage added: `Stage <k>: <what step 3 found, or plan holds>. Has to change: <stages, or none>.` Give the reviewer the same line.
6. Owed or not, hide every build notes comment still showing but the newest. Its `id` is in `gh issue view <n> --json comments`:

   ```sh
   gh api graphql -f id=<comment id> -f query='mutation($id:ID!){minimizeComment(input:{subjectId:$id,classifier:OUTDATED}){minimizedComment{isMinimized}}}'
   ```

   Hide refused: give the reviewer the comment's link to hide it by hand, carry on.

A refusal that skips step 5, or a write refused in step 5: tell the reviewer what is missing, carry on. The notes stay owed, so a later run does it all.

**The stop.** A stage has to change (step 3 or 4): for the rest of this run, claim and plan no stage, even one the message asks for or one whose steps were written with the plan, and take no word on a changed stage, neither to build it nor to approve or merge it at its gate: the reviewer has not seen what changed. Everything else goes on: `merge` its cleanup and report, "Approved" its other steps and the record, `SKILL.md` step 1 goes on to step 2. A word not taken: tell the reviewer it was not, write the record, stop. Nothing left but claiming or planning a stage: the run ends there.

## Sizing a suggestion

Applies to every stop that suggests a review (a plan published, the steps written, a PR at its gate or just opened, a fix made, the final review's offer), not only to an answer at a gate. A suggestion names the review, its size, its reason, and the agent and effort proposed, so the reviewer can change either before it runs. A review the reviewer asks for that no suggestion proposed is sized the same way.

**The size.** Count a first review of a plan over the brief, the notes and a priced plan's steps, of steps over the steps, of a PR over its diff, and of the final review over the diffs it reads, summed. Count a later review over the lines changed since the last one. A later review of anything counts only the requirements the changed lines touch. A first review counts the brief's for a plan, the stage's for steps or a PR, and the change's for the final review; a PR with no stage counts the change's if it has them, else none. Then:

- *Small*: at most 50 changed lines, at most two requirements, and no choices beyond a rename or a rewording.
- *Large*: over 300 changed lines, or five or more requirements, or three or more files that change what an agent does (skill files, hooks, and the instruction docs an agent loads: `KIT.md`, `CLAUDE.md` and `conventions/`).
- *Medium*: anything else.

Where the signals disagree, the larger size wins.

**The agent and effort.**

| Size | Agent | Effort |
| --- | --- | --- |
| Small | the cheaper model | medium |
| Medium | the stronger model | medium |
| Large | the stronger model | high |

The repo's reviews doc (the `## Reviews` heading in its `CLAUDE.md`, or the doc that heading points to) may say which model the cheaper and the stronger tiers are. Where it does not, the suggestion names the tier and the model you would pick for it. A review run through a skill with no model of its own to choose names the skill and the effort only, the exception below aside.

A review run through a skill names the skill and the effort it is run at. A skill with no effort setting is run by a subagent of the size's tier, and the effort is set when dispatching it, as this section names or the reviewer chose. A review's parallel axes count as one review, each run at the size's agent and effort.

Exception: `mattpocock-skills:code-review` on a pull request is called as "A review asked for" gives, with no subagent around it. Its suggestion names the model too, so the reviewer can change it.

The sizes top out at high. The reviewer names `xhigh`, `max` or `/code-review ultra`; none is proposed unasked.

## Writing the record

Form, columns and answers: "The record" in `conventions/specs.md`. At each stop, before stopping, before moving on when an approval asks for the next stage or the build, and for each stage "Posting the build notes" step 4 changes.

Main agent only. A subagent returns its result; the agent that dispatched it writes the row, with the model and effort it passed, `not known` where it passed none. Own work: `model` is the ID the session states, `effort` the effort level, `not known` where the session states none.

1. Rows for two issues (the last stage's approval: the stage's and the change's): steps 2-5 for each.
2. Read the record on the issue the rows belong to ("One comment, edited in place", step 1). None: start one.
3. Carry it forward. Add rows for the work, suggestions and reviews since; a review suggested again while its row is `awaiting` gets no second row, and work an existing work row covers ("The record") adds only its agent, model and effort there, where new. Then reconcile, for what an earlier run left with no row, from comments by `OWNER`, `MEMBER` or `COLLABORATOR` authors:
   - A step's commit or a fix in `git log` or the PR's commits, or a plan or steps fix a comment reports, that no work row covers: a work row for its step, review round or send-backs, `not recorded`.
   - A `Changed by stage <k>.` comment on the issue that no work row covers: a work row for the changes stage `<k>` forced on it, `not recorded`.
   - A `## Review findings` or `## Final review` comment on the issue or its PR: a row under reviews run, `not recorded` where the comment does not say. It answers the `awaiting` row at its stop: `ran changed` where it shows another agent, model or effort, else `ran as proposed`.
   - An ending comment answers the `awaiting` rows at its stop.
4. Update answers, and recount the `outcomes` of a round whose findings have since been answered: an ending or a review run answers its `awaiting` row; an approval or a send-back that does not answer one turns it to `not addressed`. A review run and an ending in one message: the run answers the row.
5. Write it back ("One comment, edited in place", steps 2-3).

## One comment, edited in place

For the record (on an issue, first line `## Record`) and the gate comment (on a PR, first line `## Gate`).

1. Find it: in `gh issue view <n> --json comments`, or `gh pr view <pr> --json comments`, the newest with that first line, `isMinimized` false, `authorAssociation` `OWNER`, `MEMBER` or `COLLABORATOR`.
2. None: post it (`gh issue comment <n> --body-file -`, or `gh pr comment <pr> --body-file -`).
3. Else edit that one. Write its whole new body, carried forward from the body just read and never from memory, to a temporary file outside the tree:

   ```sh
   gh api graphql -f id=<comment id> -F body=@<file> -f query='mutation($id:ID!,$body:String!){updateIssueComment(input:{id:$id,body:$body}){issueComment{url}}}'
   ```

   Refused: post that body as a new comment and tell the reviewer; the newest governs.

A gate comment, posted or edited, also takes any send-back fix among the PR's commits that it lacks: a run can die between the fix and the comment.
