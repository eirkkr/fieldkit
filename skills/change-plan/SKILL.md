---
name: change-plan
description: Plan a change - work too big for one pull request, or that leaves the reviewer a decision - or act on the reviewer's answer to a plan.
argument-hint: "[what the change is, or the issue that asks for it]"
---

# Plan a change

`$ARGUMENTS`, if given, is what the change is about.

Reviewer has answered an already-published plan: go to [ANSWER.md](ANSWER.md).

## 1. Test that it is a change

Apply "When work is a change" in `conventions/specs.md`.

Done when the reviewer has been told which test the work meets, or that it meets none: then it is a branch and a PR, and this skill ends.

## 2. Ask

List what only the reviewer can decide, including, for a large, hard-to-undo change, whether to price it to decide whether to do it at all ("Planning to decide, not only to build" in `conventions/specs-plan.md`). Look for a change this one overlaps or waits on (`gh issue list --label change --state open`). Ask one question at a time, each with the answer you would pick, through the harness's question tool where it has one (choices as options, yours first, marked recommended).

Who asks, first that applies:

1. A skill named for the questions, in the conversation or else under `## Reviews` in the repo's `CLAUDE.md` (or the doc it points to).
2. `mattpocock-skills:grilling`, where installed (`conventions/specs.md`, "Plugin skills").
3. You.

Named skill not installed: take the next, and tell the reviewer. A skill asks in your place, still one at a time whatever pace its own instructions set. `grilling` ends by waiting for the reviewer to confirm a shared understanding: approving the brief is that confirmation, so draft without asking for it.

A question about what something means, asked by you or a skill, gives one small worked example per option, each showing the problem and what that option does and misses, inside the question or its options: they may be all the reviewer sees.

Done when every question has the reviewer's answer, or their word that it stays open.

## 3. Draft

Write the brief ("The brief" in `conventions/specs-plan.md`) for the reviewer, in plain words, and the first build notes ("The build notes" in `conventions/specs-notes.md`) for the next agent. As you write, check each claim they, or a priced plan's steps, make about existing code against that code, and settle before publishing each assumption that can be settled now ("The build notes" in `conventions/specs-notes.md`). A result that raises a question only the reviewer can decide goes back to step 2. Run the plan past "What a plan tends to miss" in `conventions/specs-plan.md`.

- Divide the work into stages as "Stages" in `conventions/specs-stage.md` says.
- A change fitting one pull request says so under Stages, with no stage lines.
- A plan priced to decide also has every stage's steps, as "A stage's issue" in `conventions/specs-stage.md` gives them, ready for its sub-issues.
- An existing issue asking for the change stays as is; the brief names it.
- Brief and notes are published as written, every line readable by someone who never saw this conversation.

Done when every section of the brief is filled or says it is empty, every requirement is delivered by a stage or named as not yet specified, everything but the requirements fits one screen, every decision not put to the reviewer is marked `Proposed, not asked.`, the notes state the central promise or that there is none, each claim about existing code has its `file:line` or search in the notes, each assumption that can be settled now is settled and its result in the notes, each other one is listed there with the stage that will test it or what would settle it, and, for a plan priced to decide, every stage has its steps, each with a `Done when`.

## 4. Publish, and stop

1. File the issue with the `change` label (create the label if the repo lacks it), and `--blocked-by <n>` for a change it waits on.
2. Post the notes as its first comment.
3. Plan priced to decide: create each stage in order as a sub-issue (`gh issue create --parent <n>`), titled and filled as "A stage's issue" in `conventions/specs-stage.md` gives it, with its steps; mark one blocked (`gh issue edit <stage> --add-blocked-by <other>`) where that section calls for it.
4. Show the reviewer the brief as published and the issue's URL.
5. Close the stop ("Closing a stop" in `skills/change-stage/STOP.md`): each review of the plan worth running ("Review" in `conventions/specs-review.md`) applies.

The reviewer's answer is the next step; [ANSWER.md](ANSWER.md) handles it.
