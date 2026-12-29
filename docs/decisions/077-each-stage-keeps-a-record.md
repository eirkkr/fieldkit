# 077 - Each stage keeps a record

## Decision

Each stage of a change keeps a record of who did its work, which reviews were suggested and what the reviewer answered, and what each review found. The record's place, tables and answers are in `conventions/specs.md` ("The record").

- **A comment on an issue.** A stage's record is on the stage's issue. Planning, the final review and a change of one pull request are recorded on the change's issue.
- **Posted whole, with the one before hidden.** It is posted at each stop, and before moving on when an approval asks for the next stage or the build. The newest unhidden one from an `OWNER`, `MEMBER` or `COLLABORATOR` author is the record.
- **Only the main agent writes it.** A subagent returns its result, and the agent that dispatched it writes the row.
- **The final review reads the records** and totals the reviews suggested, by answer, and the models and efforts that did the work.

## Reason

Reviews are suggested and never run unasked ([ADR 075](075-the-reviewer-ends-the-review-loop.md)), so a change can merge with none run. Nothing said afterwards which were suggested, which ran, or which models and efforts did the work, and without that there is no evidence for whether the suggestions, their sizes or the models behind them are right.

Why the choices above:

- **Posting whole, over editing one comment in place.** [ADR 054](054-a-change-is-an-issue.md) rejected editing the build notes in place because one bad write loses the state, and earlier versions survive only in GitHub's edit history, which nobody reads. The same holds here, so the record is kept as the build notes are.
- **One writer, over each subagent writing its own row.** A subagent sees neither the earlier rows nor the reviewer's answers, and two writers posting whole copies would drop each other's rows.
- **A comment on the issue, over a section of the pull request body.** Planning and the steps stop happen before any pull request exists, and the body is the reviewer's page, which holds only what needs them.

## Consequences

- Every stop posts one more comment and hides the one before.
- A pull request merged through `merge` alone leaves its record as it was. The final review counts an unanswered suggestion on a closed stage as not addressed; a change of one pull request has no final review, so nothing corrects its record.
- The record is the agent's own account, and nothing checks it. An effort reads `not known` where the session states no effort level.
- Stages built before this have no record, and a final review says so.
- Where hiding a comment is refused, older records stay visible. The newest still governs.

> Amended by [078](078-one-record-comment-and-one-gate-comment.md): the record is one comment, edited in place rather than posted whole, and a work row can cover several commits or requests.
>
> Amended by [082](082-notes-follow-every-merge.md): a stage's record is also written as the build notes are posted, where a merged stage forces a change on it.
>
> Superseded by [086](086-drop-the-stage-record.md): no run keeps a record.
