# 085 - Lint checks what instructions cite, not their size

## Decision

`just lint` no longer checks the size of any instruction text. It checks what that text cites instead: `scripts/check_citations.py` fails on a named file that does not exist, and on a quoted heading or bold lead-in that the file it means does not hold.

A quoted name that starts with a capital is read as a citation. With no file beside it, it must be in exactly one of the citing file and the files its opening names. A quote that cites nothing goes on an allow-list in the script, with its reason.

This supersedes [ADR 060](060-budget-the-always-loaded-context.md).

## Reason

[The audit of what a change run loads](https://github.com/eirkkr/fieldkit/issues/284) found the growth in files the size check never counted. `conventions/specs.md` went from 19,902 bytes to 35,281 and `skills/change-stage/GATE.md` from 8,180 to 20,194 while the check passed. [The plan that followed](https://github.com/eirkkr/fieldkit/issues/285) drops the check and leaves growth to be found by audit.

That plan also moves text between files. A citation left pointing at the old place sends an agent to something that is no longer there, and nothing caught it: `rumdl` checks links and anchors only, and most citations are quoted headings, not links.

Rejected:

- **Keeping the size check for the always-loaded text**: it guards only what every session loads, which is not where the growth was.
- **A budget for each kind of run**, as the audit proposed: it would reach the files that grew, at the cost of a number for each run, set and then raised by hand.
- **A written rule about new writing**, such as asking what goes wrong without an added clause: an agent applies such a rule unreliably ([ADR 013](013-style-rules-in-tooling-not-context.md)), and it adds to the text it is meant to keep short.
- **Checking only quotes with a file beside them**: an ordinary quote would never fail lint, but most cited headings name no file and would go unchecked.

## Consequences

- Nothing stops `KIT.md` or a skill's description from growing in every consumer session. An audit has to find it.
- A new quote that starts with a capital and cites nothing fails lint until it is allow-listed or reworded.
- A heading and a bold lead-in of the same text in one file fail when cited, until the script lists the lead-in as one no citation means.
- Decision records and the README are not read, and a name that is bold or plain rather than quoted is not checked.
