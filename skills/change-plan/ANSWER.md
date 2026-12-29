# The reviewer's answer to a plan

Reached from [SKILL.md](SKILL.md) once a plan is published and the reviewer has answered. Forms are in `conventions/specs.md`, under the headings named.

Find the plan first: the issue named, else the open `change` issue with no approval comment (`gh issue list --label change --state open`). Several: ask.

One message can do several of these. Take them in this order:

1. An ending of the reviews: "A review ended" step 1.
2. A change, an answer to a `Proposed, not asked.` decision (one keeping it included), or data or anything else sent to settle an assumption, with a yes or without: "Changes asked for" steps 1 and 2. Exception: a yes that only keeps decisions is approval. Go to "Approved" and leave the marks as written.
3. Then what else it asks: a review, a close, approval.
   - A yes with a change is not approval ("Asking first, and approval"), whatever data came with it.
   - A yes with data, or anything else sent to settle an assumption, and no change: approval where the result confirms that assumption, so go to "Approved". Any other result, one that settles nothing included, is not approval: say so, and why.
   - Step 2 ran and no review, close or standing yes follows: "Changes asked for" step 3.

A question to the reviewer here is yours to ask, in the form [SKILL.md](SKILL.md) step 2 gives: one at a time, your recommended answer, a worked example per option where it is about what something means.

## A review asked for

A *fresh* agent is a subagent given only what is listed here, nothing from this conversation.

1. Dispatch a fresh agent, or run the skill the reviewer named, at the agent and effort proposed or the reviewer's change ("Sizing a suggestion" in `skills/change-stage/GATE.md`). Either gets the brief, the notes, a priced plan's steps, `conventions/specs.md`, the repository, the brief of each other open `change` issue (`gh issue list --label change --state open`) and the repo's roadmap doc where it has one ("Review"). It edits nothing in the repository. Where no review has read the whole plan, the review judges all of the brief, the notes and the steps. Else a review of a fix judges what changed in them, and also gets the comment saying what changed, and a review of the whole judges all of them and gets no such comment. Asked then without saying which: the fixes not yet reviewed, else the whole ("Review", "The whole"). Ask whichever runs:
   - Can a test hold each requirement as written?
   - Does each stage meet the stage rules, and deliver what its line says?
   - What would an agent building from these alone have to guess?
   - What does the brief contradict: itself, the notes, the repo's ADRs?
   - Notes state a central promise: what breaks it? Counterexamples.
   - Is each claim the brief, the notes or a priced plan's steps make about existing code true, checked against that code? Those the notes give a line for, and those made without one. Cite `file:line`, or for a claim of absence the search.
   - Can the interfaces the change pins do what the other open changes, the roadmap and this brief's **Not yet specified** will need?
   - Between one stage and the next, what can a user or a stored document meet? Can a write lose what another path wrote?
   - Plan adds a state, a marker comment or a routing branch to a skill: walk one change through every state it adds, including a run resumed in each and a run that dies between any two writes. In which states does the plan leave a hole, or do two requirements give different answers?

   Tell it which decisions are answered (every one not marked `Proposed, not asked.`, and, once the plan is approved, every one unchanged since the approval, as the issue's comments show), to judge whether the plan delivers them, not reopen them. A named skill gets the promise and these decisions too.

   Ask it to rate each finding `BLOCKING` or `MINOR`, passing the definition's words ("Review", "Rating"), and, for each `BLOCKING` one, to name the requirement, rule or central promise it breaks.
2. Reproduce each finding, settling for yourself what each `BLOCKING` one breaks, whatever the review named. Before fixing any, read the round before (the issue's previous `## Review findings` comment, from an author "Who an agent listens to" allows). Both rounds with a `BLOCKING` finding against the same requirement, rule or central promise: find what they share before fixing the new one ("Review", "A shared cause", gives which findings count). Then triage each against the repo: fix the brief, the notes or a priced plan's steps, or record why the finding is wrong. Before writing a fix, check its claims and settle what it assumes, as "Changes asked for" step 1 does. A decision a fix adds or changes without the reviewer takes `Proposed, not asked.` ("The brief", **Decisions**). Brief, notes or steps edited: comment on the issue what changed and why, and on a stage's issue whose steps changed. Notes edited: post them again too, as "Changes asked for" step 2 does.
3. Post the round's findings, ratings and outcomes on the issue as `## Review findings` ("Review"), saying for each review run whether it read the whole plan or only what changed, `No findings.` when there are none, so every round leaves its comment. Each `BLOCKING` finding there names what it breaks, and a shared cause found is written in it. Show the reviewer each finding with its outcome, and the counts of every round at this stop ("Review", "Counts"). Then close the stop as "Review", "When it is offered" says, looking for the newest ending comment on the issue ("What is said at a gate"): where one governs, suggest nothing. Else suggest a review of any fix ("After a fix") and one of the whole plan where "The whole" gives it, each named with its size, reason, agent and effort ("Sizing a suggestion" in `skills/change-stage/GATE.md`). Stop.

Done when every finding has an outcome, the round has its comment with each rating and what each `BLOCKING` one breaks, and the reviewer has the counts of every round.

## Changes asked for

1. Check each claim about existing code the change adds or alters against that code, and settle each assumption that can now be settled, new or old, before writing the change ("The build notes"). Edit the brief; comment on the issue what changed and why. A priced plan's steps the change reaches are edited in their stage issues, each with a comment there. A decision the reviewer answered loses its `Proposed, not asked.` mark, one kept as it was included.
2. Contracts, assumptions or the central promise moved, an assumption was settled, or a claim about existing code was added or changed: post the notes again, whole, their second line unchanged, and hide every earlier one still showing, with the command in "Posting the build notes" of `skills/change-stage/GATE.md`.
3. Show the reviewer the brief again, then close the stop as "Review", "When it is offered" says, looking for the newest ending comment on the issue ("What is said at a gate"): where one governs, suggest nothing. Else, brief, notes or steps edited: suggest a review ("After a fix"): of the whole plan where no review has read it; else two, one of what changed since the last review and the comment saying so, and one of the whole plan ("Review", "The whole"). Nothing edited: the whole plan alone, where "The whole" gives it. Each is named with its size, reason, agent and effort ("Sizing a suggestion" in `skills/change-stage/GATE.md`). Stop.

## A review ended

The reviewer declines the suggested reviews, or says no more is needed ("Review"). One of two suggested turned down, or the review of the whole turned down, is no ending ("Review", "The reviewer ends it"), so nothing below applies to it. With another ask in the same message, do step 1, then that other outcome, and skip step 2: nothing is suggested, and a review the reviewer asked for still runs, as "A review asked for".

1. Comment the ending on the issue, in the `at plan` form and with the choice of text "What is said at a gate" gives.
2. Suggest no review. Say what has not been reviewed, and stop.

## Approved

Any clear yes is approval, save one the order at the top rules out.

1. Run the permission check ("Asking first, and approval") on your own login (`gh api user -q .login`):
   - `admin`: comment the approval line, naming that login.
   - Else: give the reviewer that section's command, `<n>` filled in, and stop. Steps 2-3 run once that comment exists, on the reviewer's word to continue.
2. Brief lists stages and no sub-issues exist yet: create each in order as a sub-issue (`gh issue create --parent <n>`), titled and filled as "A stage's issue" gives it; mark one blocked (`gh issue edit <stage> --add-blocked-by <other>`) where it cannot be built without the other. A change of one pull request gets none.
3. Report what was created.

Then stop, unless the approval also asked for the build: then start the `change-stage` skill, which takes the first stage up to its steps. The build waits for the reviewer's word to build (`skills/change-stage/STEPS.md`); the approval, and "carry on", are not that word.

## Turned down

On the reviewer's word to close it: close the issue as not planned, with a comment saying why. Close any stage sub-issues as not planned too.
