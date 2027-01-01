# 078 - One record comment and one gate comment

## Decision

A record and the talk at a gate each take one comment, edited as they grow. The rules are in `conventions/specs.md` ("The record" and "What is said at a gate").

- **Each issue has one record, edited in place.** This replaces "Posted whole, with the one before hidden" in [ADR 077](077-each-stage-keeps-a-record.md). The rest of that decision stands.
- **A work row covers more than one commit or request.** It covers one step, the fixes from one review round, or everything the reviewer sent back about one plan, one stage's steps or one pull request.
- **Each pull request has one gate comment**, which replaces the comment for each send-back. It is posted at the first send-back and edited after.
- **Build notes are still posted whole**, as [ADR 054](054-a-change-is-an-issue.md) has it.

## Reason

A reviewer who iterates at a gate fills the threads. In one stage in a consumer repo, about twenty small requests against a mockup left 32 comments on the stage's issue, 29 of them records and 28 of those hidden, and 26 on the pull request, 22 of them a note on one request. Every new comment also notifies the reviewer.

- **Editing in place, over posting whole.** ADR 077 posted whole copies so that one bad write could not lose the record. That matters for the build notes, which the next agent depends on and which are written rarely. No build step reads the record to decide what to do, and it is written at every stop.
- **A gate comment from the first send-back, over one written at approval.** A comment written only at approval is lost if the session ends first.
- **Fewer, wider rows, over a row per request.** The final review totals the suggestions by answer and the models and efforts that did the work, and neither needs a row for each tweak.
- **Keeping the record, over dropping it.** It is the only account of which suggested reviews the reviewer turned down.

## Consequences

- An earlier version of a record or a gate comment survives only in GitHub's edit history.
- The record stays where it was first posted in the thread, not at its foot.
- A row no longer says which model made which commit or answered which request.
- Comments already posted stay. The newest unhidden record is the one edited from here on, and the rows it already has are left as they are.
- A run that dies before writing the record can leave commits that an existing row appears to cover. They are not marked `not recorded`, so the final review can miss a model.
- An edit that GitHub refuses falls back to a new comment, and the newest governs.

> Amended by [086](086-drop-the-stage-record.md): the record is dropped. Each pull request still has one gate comment, edited in place.
>
> Amended by [092](092-split-the-specs-convention.md): the gate comment's rules are in `conventions/specs-stage.md`.
