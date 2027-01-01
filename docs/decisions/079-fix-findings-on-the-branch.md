# 079 - Fix findings on the branch they turn up on

## Decision

A finding is fixed on the branch it turns up on unless there is a reason not to. An issue is the exception.

- A finding is **large** when the reviewer would want its fix as a pull request of its own. It is **related** when the branch's change caused it, or is wrong or incomplete without the fix.
- A finding that the agent has reproduced, that no later stage will handle, that needs no decision and is not large, is fixed without asking, related or not. A stage's branch is no different, including files the stage does not otherwise touch.
- A finding that is large or needs a decision waits for the reviewer's yes. Waiting findings are listed in the pull request body, or on the issue before there is one.
- An issue is proposed only for a finding that is unrelated and large, or whose decision the reviewer leaves unsettled. Filing still needs a yes.
- At an approved head no finding's fix is pushed without a yes, apart from the fixes the `merge` and `pr` skills make themselves. The merge waits only when a finding made after the approval shows the approved change is wrong.

The rules are in `KIT.md` ("Findings"), `conventions/specs.md` and the skills that triage findings. What applies only once a pull request is approved is in the `merge` and `push` skills, which load when they are used.

This amends [059](059-small-findings-are-fixed-in-place.md), [062](062-a-push-voids-merge-approval.md) and [067](067-reconcile-lands-on-one-branch.md).

## Reason

Agents proposed issues for findings the reviewer would rather have had fixed at once. Each proposal cost a message, and a filed issue cost a later branch, review and merge. [ADR 059](059-small-findings-are-fixed-in-place.md) fixed only what was cheaper to fix than to file, and on a stage's pull request only in files the stage already touched, so that its review stayed scoped by its steps. In practice the issues cost the reviewer more than an extra commit to read, so the file limit goes. Each unrelated fix is still its own commit, named in the pull request body.

Rejected:

- **Keeping the file limit on stage pull requests, or asking before each fix outside it.** Both keep the round trip this is meant to end.
- **Filing anything large, or filing only for decisions.** A large fix that the branch's change needs belongs on the branch, and a large unrelated one would swamp its review.
- **A line count for "large".** What matters is whether the reviewer wants it apart. It is a judgement, and is not the *Large* size of a review.
- **Fixing everything and then reporting, or asking before any fix.** The first takes away the reviewer's say on large work and on decisions, and the second keeps the old cost.
- **Always waiting, or never waiting, at an approved head.** Always waiting holds a good merge for a typo, and never waiting merges a change known to be wrong.

## Consequences

- Pull requests grow and carry changes nobody planned, which makes their review and CI slower. One commit per unrelated fix keeps each one separable, and the reviewer can have any undone.
- A stage's diff can hold files its steps never mention, so reviews of its requirements are told which fixes are expected.
- Filing was where extra scope was weighed ([ADR 042](042-regate-issue-filing.md)). For what is fixed without asking, the report at the next stop and the reviewer's undo are what remain.
- A gate can now have findings to answer as well as an approval to give, so a bare yes while one waits is asked about, unless it answers a question naming one action.
- "Large" may be read cautiously, leaving agents proposing issues as before. The cases below say what is intended.
- The rules are loaded in every session, so the context budget ([ADR 060](060-budget-the-always-loaded-context.md)) rises from 7900 to 8600 bytes.

## Cases

| Case | Outcome |
| --- | --- |
| Two-line README typo, unrelated | Fix, own commit |
| 80-line missed case in the branch's own new code | Fix |
| Unrelated 200-line refactor | Propose an issue |
| The branch's change needs every caller migrated, a pull request's worth | Ask, then fix |
| Related 5-line gap with two defensible behaviours | Ask, then fix |
| Small unrelated bug whose fix needs a choice | Ask, then fix; an issue if left unsettled |
| Small bug in a file a stage does not touch | Fix, own commit |
| Large old convention violation in a file the branch edits | Propose an issue |
| Finding a later stage will handle | Edit into that stage |
| Finding that does not reproduce | Reject with the reason |
| Fix that grows large half way | Take out the partial edits, then treat as large |
| README typo seen while an approved merge waits on CI | Merge, then raise it |
| Approved change found to delete the wrong file | Hold the merge and ask |

> Amended by [087](087-reviews-end-at-a-round-with-nothing-blocking.md): at a change's stops, the findings of a review round with nothing blocking are not fixed, unless the reviewer names one.
>
> Amended by [090](090-split-the-gate-file-and-give-each-rule-one-home.md): `conventions/specs.md` no longer restates which findings are fixed, wait or are filed. `KIT.md` ("Findings") holds that, and `specs.md` what the findings comment says.
>
> Amended by [092](092-split-the-specs-convention.md): what the findings comment says is in `conventions/specs-review.md`.
