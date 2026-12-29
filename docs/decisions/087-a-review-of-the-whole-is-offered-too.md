# 087 - A review of the whole is offered beside a review of the fixes

## Decision

On a change's plan and on a stage's pull request, once a review has read all of it and it has changed since, a review of the whole is suggested: beside the review of a fix, and after a review of a fix that leads to no further one. Each suggestion is sized on its own. A review asked for without saying which reads the fixes not yet reviewed, or the whole where there are none.

Each `## Review findings` comment says whether it read the whole or only the fixes, so a later session can tell when the whole was last read. The review of the whole is told nothing about earlier rounds.

A stage's steps are unchanged, since every review of them reads them all. A pull request that is not part of a change is left to [a later design](https://github.com/eirkkr/fieldkit/issues/296). This amends [ADR 084](084-a-review-is-suggested-after-every-fix.md).

## Reason

A review of a fix reads only what changed, so fixes from different rounds can clash and the whole can drift from its goal with every edit looking right. In [one pull request](https://github.com/eirkkr/fieldkit/pull/294) the first round read the whole branch and each later round only the new commits, so behaviour added after the first round was only ever reviewed in pieces.

Rejected:

- **The fixes only**: cheap and focused, but it leaves the gap.
- **The whole every time**: one rule with no gap, but expensive on a large pull request, and likely to raise points already rejected.
- **The whole in place of the fixes**: the two find different things. In the pull request above, reviews of the fixes alone kept finding faults in the new text.
- **Offering the whole only after a fix**: nothing would need recording, since right after a fix the whole has always changed since it was last read. But once a review of the fixes came back clean, nothing would offer the whole, at the stop where it is most wanted.
- **Telling the review of the whole what earlier rounds rejected**: it would repeat less, but be steered away from challenging those calls.

## Consequences

- Most stops after a first review now carry two suggestions.
- A review of the whole can raise a point an earlier round rejected, which the agent then rejects again, pointing at the earlier comment.
- Ending the reviews still ends both suggestions.
