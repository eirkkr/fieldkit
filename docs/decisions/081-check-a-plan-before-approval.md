# 081 - Check a plan against code and data before approval

## Decision

A claim a plan makes about existing code is checked against that code as it is written, and again by a plan review, when one runs, which is given the repository. An assumption that a script over real data, a few lines of code, a research read or a throwaway prototype can settle is settled before the plan is approved, and only one that needs built code waits for a stage. Walking a change through each state a plan adds to a skill is one question of the offered plan review.

The rules themselves are in [specs.md](../../conventions/specs.md).

## Reason

A plan review read the plan and checked nothing against the code. On one consumer's change, checking the design's claims against the code found four confident claims that were false, and one script over the full data settled a question that had been left for a person to decide later. Review of wording and a pre-mortem found little.

The state walk comes from planning a change to the kit's own skills: reviews that read the requirements against the existing skills kept finding places where a new rule met old routing, and walking one change through every state found the cause, though it still missed one interrupted run.

Rejected:

- **Settling an unknown in a stage's first step.** The plan would be approved without the answer, and a step is one commit, which a throwaway check does not make.
- **A separate review skill for these checks.** The questions fit in the plan review that is already offered.
- **Running the state walk unasked.** No review runs unasked ([075](075-the-reviewer-ends-the-review-loop.md)).

## Consequences

- Drafting a plan takes longer, and may need data or access the agent does not have. What it cannot settle is named under **Least sure of**.
- No automated test checks that an agent follows these rules.

> Amended by [090](090-split-the-gate-file-and-give-each-rule-one-home.md): what a plan review asks, the state walk included, is in `skills/change-plan/ANSWER.md`. `conventions/specs.md` keeps the rules on claims and assumptions.
>
> Amended by [092](092-split-the-specs-convention.md): the rules on claims and assumptions are in `conventions/specs-notes.md`.
