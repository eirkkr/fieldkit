# 090 - Split the gate file, and give each change rule one home

## Decision

The `change-stage` skill's gate file is three files. `GATE.md` holds the answers a reviewer gives about a stage at its gate or about a finding. `STOP.md` holds what every stop may need: how a stop closes, what an ending sent with another ask does, sizing a suggested review, and editing or hiding a comment. `NOTES.md` holds the posting of build notes that follows a merge.

Each rule of the change skills and `conventions/specs.md` is written in one place, and other places cite it. A few stay in two, where a run can reach one without the other. The convention says what a thing must contain, and a skill says who does what and when. A rule every change run needs, and no one skill owns, such as the filter for reading a change's issue, is in the convention.

`KIT.md` keeps its own copies of the rules a session must have before any skill loads.

## Reason

A run opened the gate file to size a review or to post the build notes, and read the gate answers it had no use for. The same rule was often written in several files, so a change to it had to find them all. [The plan this belongs to](https://github.com/eirkkr/fieldkit/issues/285) sets out to cut what a run loads, and [its audit](https://github.com/eirkkr/fieldkit/issues/284) measured both.

Rejected:

- **One file, reworded shorter.** Wording gives back far less than not loading a section at all.
- **A file for sizing alone.** A stop that sizes a review also closes, so it would read both.
- **The hide command in `NOTES.md`.** `change-plan` hides notes too, and already reads `STOP.md`. The cost is that `/merge` of a stage reads `STOP.md` for that one command.
- **Each skill keeping its own copy of a shared rule**, so that a run needs no second file. Copies have to be changed together, and nothing checks that they are.
- **A script for reading the comments.** The plan ruled a script for comments out.

## Consequences

- A change run loads less, most at the stops that are not gates. The figures are on [stage 5's issue](https://github.com/eirkkr/fieldkit/issues/291).
- A skill now relies on the run having read `specs.md` for a definition or a filter it no longer repeats.
- `specs.md` cites three skill files: for how a stop closes, what happens to a later stage after a merge, and how the final review is run.
- `just lint` checks that each cited heading exists. It does not check a citation by step or state number, or that a rule is written only once.

> Amended by [092](092-split-the-specs-convention.md): `conventions/specs.md` is five files. One home for each rule holds across them, and the ones that cite skill files are `specs-stage.md` and `specs-review.md`.
