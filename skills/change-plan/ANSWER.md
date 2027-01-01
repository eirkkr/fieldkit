# The reviewer's answer to a plan

Reached from [SKILL.md](SKILL.md) once a plan is published and the reviewer has answered.

Find the plan first: the issue named, else the open `change` issue with no approval comment (`gh issue list --label change --state open`). Several: ask.

Read a change's issue, this one or another, only through the filter "Who an agent listens to" in `conventions/specs.md` gives:

```sh
gh issue view <n> --json title,body,comments,subIssues --jq '<that filter>'
```

One message can do several of these. Take them in this order:

1. An ending of the reviews: "A review ended" step 1.
2. A change, an answer to a `Proposed, not asked.` decision (one keeping it included), or data or anything else sent to settle an assumption, with a yes or without: "Changes asked for" steps 1 and 2. Exception: a yes that only keeps decisions is approval; go to "Approved" and leave the marks as written.
3. Then what else it asks: a review, a close, approval.
   - A yes with a change is not approval ("Asking first, and approval" in `conventions/specs.md`), whatever data came with it.
   - A yes with data, or anything else sent to settle an assumption, and no change: approval where the result confirms that assumption, so go to "Approved". Any other result, one that settles nothing included, is not approval: say so, and why.
   - Step 2 ran and no review, close or standing yes follows: "Changes asked for" step 3.

A question to the reviewer here is yours to ask, in the form [SKILL.md](SKILL.md) step 2 gives.

## A review asked for

1. Dispatch a fresh agent, or run the skill the reviewer named, at the agent and effort proposed or the reviewer's change ("Sizing a suggestion" in `skills/change-stage/STOP.md`). Either gets the brief, the notes, a priced plan's steps, `conventions/specs.md`, `conventions/specs-plan.md`, `conventions/specs-notes.md`, `conventions/specs-stage.md`, the repository, the brief of each other open `change` issue (`gh issue list --label change --state open`) and the repo's roadmap doc where it has one (one its `CLAUDE.md` or README points to, or a file named for it). It edits nothing in the repository. Ask whichever runs:
   - Can a test hold each requirement as written?
   - Does each stage meet the stage rules, and deliver what its line says?
   - What would an agent building from these alone have to guess?
   - What does the brief contradict: itself, the notes, the repo's ADRs?
   - Notes state a central promise: what breaks it? Counterexamples.
   - Is each claim the brief, the notes or a priced plan's steps make about existing code true, checked against that code, whether or not the notes give a line for it? Cite `file:line`, or for a claim of absence the search.
   - Can the interfaces the change pins do what the other open changes, the roadmap and this brief's **Not yet specified** will need?
   - Between one stage and the next, what can a user or a stored document meet? Can a write lose what another path wrote?
   - Plan adds a state, a marker comment or a routing branch to a skill: walk one change through every state it adds, including a run resumed in each and a run that dies between any two writes. In which states does the plan leave a hole, or do two requirements give different answers?

   Tell it which decisions are answered, to judge whether the plan delivers them, not reopen them: every one not marked `Proposed, not asked.`, and, once the plan is approved, every one unchanged since the approval, as the issue's comments show. A named skill gets the promise and these decisions too.

   Ask it to rate each finding `BLOCKING` or `MINOR`, passing the definition's words ("Review", "Rating" in `conventions/specs-review.md`), and, for each `BLOCKING` one, to name the requirement, rule or central promise it breaks.
2. Reproduce each finding, settling for yourself what each `BLOCKING` one breaks, whatever the review named. Before fixing any, read the round before (the issue's previous `## Review findings` comment, from an author "Who an agent listens to" in `conventions/specs.md` allows). Both rounds with a `BLOCKING` finding against the same requirement, rule or central promise: find what they share before fixing the new one, since a fix for each alone leaves the cause for the next review to find again. This round's finding counts once it is reproduced, and the earlier one unless it was rejected. Then triage each against the repo: fix the brief ("The brief" in `conventions/specs-plan.md`), the notes or a priced plan's steps, or record why the finding is wrong. "Review", "After a fix" in `conventions/specs-review.md` says when a finding is left instead. Before writing a fix, check its claims and settle what it assumes, as "Changes asked for" step 1 does. A decision a fix adds or changes without the reviewer takes `Proposed, not asked.` Brief, notes or steps edited: comment on the issue what changed and why, and on each stage's issue whose steps changed. Notes edited: post them again too, as "Changes asked for" step 2 does.
3. Post the findings comment on the issue ("Review", "Findings" in `conventions/specs-review.md`). Show the reviewer each finding with its outcome, and the counts of every round at this stop ("Review", "Counts" in `conventions/specs-review.md`). Then close the stop ("Closing a stop" in `skills/change-stage/STOP.md`), the review "After a fix" in `conventions/specs-review.md` gives applying.

Done when every finding has an outcome, the round has its comment with each rating and what each `BLOCKING` one breaks, and the reviewer has the counts of every round.

## Changes asked for

1. Before writing the change, check each claim about existing code it adds or alters against that code, and settle each assumption, new or old, that can now be settled ("The build notes" in `conventions/specs-notes.md`). Edit the brief ("The brief" in `conventions/specs-plan.md`; where its stages change, "Stages" in `conventions/specs-stage.md`), and comment on the issue what changed and why. A priced plan's steps the change reaches are edited in their stage issues, each with a comment there. A decision the reviewer answered loses its `Proposed, not asked.` mark, one kept as it was included.
2. Contracts, assumptions or the central promise moved, an assumption was settled, or a claim about existing code was added or changed: post the notes again as "The build notes" in `conventions/specs-notes.md` says, hiding by "Hiding a comment" in `skills/change-stage/STOP.md`.
3. Show the reviewer the brief again, then close the stop ("Closing a stop" in `skills/change-stage/STOP.md`): where the brief, notes or steps were edited, a review applies ("After a fix" in `conventions/specs-review.md`).

## A review ended

The reviewer declines the suggested reviews, or says no more is needed. With another ask in the same message, do step 1, then that other outcome, and skip step 2 ("An ending with another ask" in `skills/change-stage/STOP.md`).

1. Comment the ending on the issue, in the `at plan` form "How an ending is written" in `conventions/specs-review.md` gives.
2. Close the stop ("Closing a stop" in `skills/change-stage/STOP.md`), the ending just posted governing.

## Approved

Any clear yes is approval, save one the order at the top rules out.

1. Run the permission check ("Asking first, and approval" in `conventions/specs.md`) on your own login (`gh api user -q .login`):
   - `admin`: comment, with `Plan approved.` alone on the first line and that login named below it.
   - Else: give the reviewer that section's command, `<n>` filled in, and stop. Steps 2 and 3 run once that comment exists, on the reviewer's word to continue.
2. Brief lists stages and no sub-issues exist yet: create them as [SKILL.md](SKILL.md) step 4.3 does, without steps. A change of one pull request gets none.
3. Report what was created.

Then stop, unless the approval also asked for the build: then start the `change-stage` skill, which takes the first stage up to its steps. The build waits for the word to build (`skills/change-stage/STEPS.md`).

## Turned down

On the reviewer's word to close it: close the issue as not planned, with a comment saying why. Close any stage sub-issues as not planned too. For a plan priced to decide, "Planning to decide, not only to build" in `conventions/specs-plan.md` says what is kept and linked.
