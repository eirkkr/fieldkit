# 092 - Split the specs convention by the part of a change

## Decision

The specs convention is five files, flat in `conventions/`. `specs.md` holds what applies to every part of a change, and an index of the rest. `specs-plan.md` holds the brief and what planning takes, `specs-notes.md` the build notes, `specs-stage.md` stages, their issues and their pull requests, and `specs-review.md` reviews and how an ending of them is written.

A run opens one of these files only where a line it reads sends it there, so each citation names its file.

The split does not follow whole headings in two places:

- `specs.md` lists the names of the brief's headings. Every `change-stage` run checks the brief against them and would otherwise open the planning file, so the names are written in two files.
- How an ending is written is with the review rules, apart from the rest of what is said at a gate. Every stop looks for an ending, a plan's included.

Two rules of the brief that the run writing a stage's steps acts on moved to the stage file: that a requirement's test cases are written with the stage that builds it, and that a lasting decision's ADR is a step.

## Reason

A change run loaded the whole convention for the part it needed. [The plan this belongs to](https://github.com/eirkkr/fieldkit/issues/285) sets out to cut what a run loads. A trial before it suggested that an agent reads only the headings it needs, which would have made a split worth little. In this repository's own session transcripts, 15 of 16 change runs that were not editing the file asked for all of it.

Rejected:

- **One file, reworded shorter.** Wording gave back under a tenth.
- **Dropping `specs.md` for the parts.** Repositories using the kit point at it, so it stays and its index says where each heading went.
- **A `conventions/specs/` folder.** Flat files match `bot-account-reference.md` and leave `specs.md` where it was.

## Consequences

- Most stage runs, a merge of a stage, the final review, and `/push` or `/pr` on a change's pull request load less. A planning run and a gate approval that edits the brief load about the same or slightly more, and merging or pushing an ordinary pull request is unchanged. The figures are on [stage 6's issue](https://github.com/eirkkr/fieldkit/issues/292).
- A rule that no line sends a run to is not read by that run. `just lint` checks that each cited heading exists, not that every run is sent to the rules it acts on, so a new rule or route needs that checked by hand.
