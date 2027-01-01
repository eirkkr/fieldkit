---
name: change-stage
description: Build a stage of a change up to its gate, or act on the reviewer's answer - build it, approved, sent back, review asked or ended. Also a change's final review.
argument-hint: "[the change's issue, or a stage's]"
---

# Build a stage of a change

One run is one stage, ending at its steps stop or its gate. `$ARGUMENTS`, if given, names the change or the stage.

A change whose brief says `One pull request.` under Stages has no stage issues: wherever a step says *the stage*, read the change itself. Its issue is the one claimed, and its steps go in a comment on it.

## 1. Read the change

1. Find it: the issue named, whatever its labels, else `gh issue list --label change --state open`. Several and none named, or none found: ask.
2. Read it through the filter "Who an agent listens to" in `conventions/specs.md` gives:

   ```sh
   gh issue view <n> --json title,body,comments,assignees,subIssues,parent --jq '<that filter>'
   ```

   It has a parent: read the parent's labels (`gh issue view <parent URL> --json labels`, as `parent` does not give them). Labelled `change`: the issue is a stage; read the parent as the change. Otherwise the issue is the change itself.
3. Count each comment only as that section says.
4. Run `.fieldkit/scripts/change-state.py <n>` (in the kit, the main checkout's `scripts/change-state.py`), `<n>` the change. Who approved, how far the build notes run, which merged stages they owe and each stage's state come from its output, never worked out from comments, branches or pull requests. Non-zero exit: report what it printed, end this skill.
   - `approval: none`: tell the reviewer an admin must post `Plan approved.`, give the command "Asking first, and approval" in `conventions/specs.md` gives, `<n>` filled in, and end this skill.
   - Build notes: the comment at the URL on the `notes` line.
5. Read a stage's issue only once step 2 or 3 picks it: `gh issue view <stage> --json title,body,state,assignees,blockedBy,comments`, filtered as in 2.

Done when each of these holds, or the reviewer has been told which does not and this skill ends:

- the body has every `##` heading "The brief's sections" in `conventions/specs.md` lists, by name;
- its requirements are numbered, each named by a stage line or under Not yet specified, unless Stages says `One pull request.`;
- the script names an approver and showing build notes;
- it gives a row for each stage the brief lists;
- its `owed` line reads `none`.

Before the last check ends the run: where every other check holds, and either the last does not or more than one build notes comment is showing, run "Posting the build notes" ([NOTES.md](NOTES.md)), then the script again. Still owed: the run ends. More than one still showing (a hide refused): neither ends the run nor repeats the section. Where that posting set "The stop" in `NOTES.md`, it holds through the steps below.

## 2. Take the branch that fits

A stage's state is what its row from step 1.4 reads. A stage *at its gate* reads `at its gate`, and the row names its PR. A stop below that reports a stage waiting closes by "Closing a stop" in `STOP.md`, and, where the stage waits for the word to build, names where each step's tests go.

- Checked first: run on a change, not a stage, with one stage at its gate and another waiting for the word to build (state 3 below). A bare yes (`yes`, `ok`, `go ahead`, `carry on`) saying neither to merge nor to build, or an ending of the reviews (`no more reviews`) or a `review` naming neither, could mean either: ask which and act on neither. A message that says to merge goes to the stage at its gate, one that says to build to the stage waiting, and one that names a stage to that stage.
- Stage at its gate with a finding waiting (under **Waiting on you** in its PR body), and such a bare yes answering no question that named one action: not approval. Ask what it means, naming the findings, and stop.
- Stage at its gate, message approves it, sends it back, asks for a review, ends the review or answers a waiting finding: [GATE.md](GATE.md).
- Stage at its gate, message does none of those: say it is waiting, stop.
- Stage with no PR yet, message answers a finding listed as waiting on its issue (read each claimed stage with no PR to find it): [GATE.md](GATE.md), "A finding answered".
- Stage assigned, no open PR ("A stage's issue" in `conventions/specs-stage.md` says whose it is), by its row:
  1. `building`: ask whether to resume it, unless the message asks for changes to the steps, which go to [STEPS.md](STEPS.md), "Changes to the steps". On a yes, put the session on its branch: `ExitWorktree` `keep` if it entered a worktree, then `EnterWorktree` `path` the branch's worktree (`git worktree list` shows it); with none, make and enter it as "Cutting the branch" does, with `--existing <branch>` in place of the type and description. Then go to step 5, matching the step numbers in `git log` subjects against its steps.
  2. `approved to build`: a message asking for changes to the steps goes to [STEPS.md](STEPS.md), "Changes to the steps", and nothing is built. Else put the session on the branch as state 1 does on a yes, by "Cutting the branch" where it does not exist, then go to step 5.
  3. `waiting for the word to build`: [STEPS.md](STEPS.md).
  4. `steps unfinished`: step 4.
- Change built in stages, every row `merged`, `dropped` or `closed without a merge`: [FINAL-REVIEW.md](FINAL-REVIEW.md).
- Otherwise build: step 3.

## 3. Claim a stage

Take the stage named, else the first in the brief's order whose row reads `free`. A named stage whose row reads anything else is reported to the reviewer, not claimed. Claim it: `gh issue edit <stage> --add-assignee @me`.

Done when the stage is assigned to you.

## 4. Plan it

1. Re-read the brief and notes against the repository as it now is. Where the stage's row says `changed <URL>`, or the notes name a change for it: tell the reviewer, then carry on. Notes out of date: the steps follow the repository, and the next notes say so. Brief wrong: stop, tell the reviewer. Any edit to the brief, here or at a later stop, follows "The brief" in `conventions/specs-plan.md`.
2. Write the stage's steps, with their test locations, and its branch name, as "A stage's issue" in `conventions/specs-stage.md` says. Stage's issue already has `## Steps`: correct them against the repository instead, adding test locations they lack, and comment on the stage's issue what changed.
3. Comment `Steps ready` on the stage's issue, close the stop as "Changes to the steps" step 4 in [STEPS.md](STEPS.md) does, and stop. A word to build in this run's message is not taken: say so. An ending in the message is posted first ("A decline" in [STEPS.md](STEPS.md)). This run never cuts the branch.

Done when every step has a `Done when` that running or looking at something can check, and `Steps ready` is posted.

## Cutting the branch

Only on the word to build. The stage's branch is cut from `origin/<default>` in its own sibling worktree, whatever branch the session was on.

1. In a worktree this session entered: `ExitWorktree` `keep` (the previous stage may still be at its gate).
2. From the main checkout, the first entry of `git worktree list`, run `.fieldkit/scripts/new-worktree.sh <type> <description>` (in the kit, `scripts/new-worktree.sh`), the branch name split at its first slash. It fetches, cuts the branch and prints the worktree's path. Exit 3, the worktree exists but its setup failed: go on, and tell the reviewer. Exit 1 or 2: stop, and tell the reviewer.
3. `EnterWorktree` `path` the printed path. It prompts once. Refused: stop, and tell the reviewer the path.

The previous stage's worktree stays for `merge` or the sweep. Where `ExitWorktree` reports no worktree session but the session is in a worktree (resumed, `claude --worktree`, a subagent's), run the script from there, which finds the main checkout itself. Never `git switch -c` in place: it would switch the previous stage's worktree.

Done when `git branch --show-current` prints the stage's branch name.

## 5. Build

Commit each step through the `push` skill, with the subject and body "Building a stage" in `conventions/specs-stage.md` gives. A fix the reviewer said yes to before the branch was cut is made first. A finding met on the way is handled as `KIT.md`'s "Findings" says ("Building a stage" in `conventions/specs-stage.md` gives an unrelated fix's commit). One that waits for the reviewer is listed in a comment on the stage's issue until the PR opens, then in its body.

A step naming test locations, with `mattpocock-skills:tdd` installed: build it through that skill at those locations, which the word to build confirmed, so ask nothing more.

- A further location the build finds a step needs is one the reviewer has not seen: that whole step takes its `Done when` as its check instead, named under **Changed from the plan**. Tests already written at confirmed locations stay.
- No location, or no plugin: `Done when` is the check. No departure, so not listed.

A step that cannot be verified, or shows the plan is wrong: stop, tell the reviewer. A step that settles an assumption the build notes list: "The build notes" in `conventions/specs-notes.md` says what may be kept and posted.

Done when every step has a commit, its `Done when` checked, and the repo's full check passes.

## 6. Open the PR, and stop

First run the state script again (step 1.4). Where the stage's row says `changed <URL>`, a merged stage has changed this one since its steps were approved: stop, tell the reviewer, and open no pull request.

1. Open through the `pr` skill, body as "The PR body" in `conventions/specs-stage.md` gives it, with `Review: Not run.`
2. `gh pr checks --watch`; fix a red check.
3. Show the reviewer the PR body and its URL.
4. Close the stop ("Closing a stop" in `STOP.md`): each review worth running ("Review" in `conventions/specs-review.md`) applies. In the same message, report what was fixed outside the steps, and each finding waiting, with what you propose and why.

The reviewer's answer is the next step; [GATE.md](GATE.md) handles it.
