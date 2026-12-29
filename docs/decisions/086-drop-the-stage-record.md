# 086 - The per-stage record is dropped

## Decision

No run of a change writes, reads or totals a `## Record` comment, which listed on each issue who did the work, which reviews were suggested and how they were answered, and what they found. A final review reports its findings and their counts, and no longer totals the reviews suggested or the models and efforts that did the work. Records already posted stay.

This supersedes [ADR 077](077-each-stage-keeps-a-record.md), and amends [ADR 078](078-one-record-comment-and-one-gate-comment.md), whose one gate comment for each pull request stays, and [ADR 082](082-notes-follow-every-merge.md), whose posting of the build notes now writes no record. [ADR 049](049-approval-does-not-start-the-next-stage.md) and [ADR 075](075-the-reviewer-ends-the-review-loop.md), which mention the record, get a note.

## Reason

[The audit of what a change run loads](https://github.com/eirkkr/fieldkit/issues/284) found the record the largest thing no build step reads: only the final review totalled it, while every stop wrote it, at about 4,800 bytes of instructions for each run by the audit's estimate.

What it had recorded in this repository by then said little. Of 27 suggested reviews totalled by two final reviews, 26 read `ran as proposed` and one `not addressed`, and none had been turned down. 128 of 140 work rows were identical, a count that includes superseded copies of a record, and the main agent's effort was never known.

Rejected:

- **Keeping the record.** ADR 078 kept it as the only account of which suggested reviews the reviewer turned down. None had been turned down, so the account had shown nothing for its cost.
- **Keeping only the suggested reviews and their answers**, since each findings comment already says what ran and what became of each finding. It saved less, an estimated 3,500 bytes, and still needed a write at every stop.

## Consequences

- Nothing sets each suggested review beside its answer, so one left unanswered leaves no trace, and nothing says which model did the drafting, the building or the fixes.
- Each `## Review findings` comment still says what ran, at which model and effort, with every finding's rating and outcome, and an ending of the reviews, a decline included, is still a comment of its own.
- Whether the suggestions, their sizes and the models proposed are right has to be judged from those comments.
- Nothing reads or edits the records already posted. An open change keeps its old ones as they were.
