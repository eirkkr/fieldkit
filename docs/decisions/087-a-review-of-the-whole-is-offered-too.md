# 087 - A review of the whole is offered beside a review of the fixes

## Decision

On a change's plan and on a stage's pull request, once a review has read all of it, every stop at its gate where it has changed since also suggests a review of the whole, beside the review of a fix or alone where no fix is left to review. On a pull request, only a review that covered both axes, the repository's conventions and the requirements, counts, both as having read all of it and as having reviewed a fix. Each suggestion is sized on its own. Once a review has read all of it, a bare `review`, one that names no skill, axis or scope, reads the fixes not yet reviewed, or the whole where there are none. Taking or turning down only some of the suggested reviews is not an ending, and neither is turning down the review of the whole where it is suggested alone. The reply to such a no does not suggest that review again, though a later stop does.

Each `## Review findings` comment says, for each review run, whether it read the whole or only the fixes, and on a pull request which axes it covered, so a later session can tell when the whole was last read. The review of the whole is told nothing about earlier rounds.

A stage's steps are unchanged, since every review of them reads them all. A pull request that is not part of a change is left to [a later design](https://github.com/eirkkr/fieldkit/issues/296). This amends [ADR 084](084-a-review-is-suggested-after-every-fix.md).

## Reason

A review of a fix reads only what changed, so fixes from different rounds can clash and the whole can drift from its goal with every edit looking right. In [one pull request](https://github.com/eirkkr/fieldkit/pull/294) the first round read the whole branch and each later round only the new commits, so behaviour added after the first round was only ever reviewed in pieces.

A review of a fix still starts at the last review that covered both axes. What came before has been read on both, and reading it again at every fix costs as much as the whole and brings back points already rejected.

Rejected:

- **The fixes only**: cheap and focused, but it leaves the gap.
- **The whole every time**: one rule with no gap, but expensive on a large pull request, and likely to raise points already rejected.
- **The whole in place of the fixes**: the two find different things. In the pull request above, reviews of the fixes alone kept finding faults in the new text.
- **Offering the whole only after a fix**: nothing would need recording, since right after a fix the whole has always changed since it was last read. But once a review of the fixes came back clean, nothing would offer the whole, at the stop where it is most wanted.
- **A decline of one suggestion ending both, or of a lone review of the whole ending the reviews**: "just the fixes, not the whole", or "no, not the whole" after a clean review of the fixes, would silence every later review of a fix.
- **Ending each suggestion on its own**: it needs a second form of the ending comment and more rules, for a reviewer who can leave a suggestion unanswered.
- **Telling the review of the whole what earlier rounds rejected**: it would repeat less, but be steered away from challenging those calls.

## Consequences

- Most stops after a first review now carry two suggestions.
- A review of the whole can raise a point an earlier round rejected, which the agent then rejects again, pointing at the earlier comment.
- Ending the reviews still ends both suggestions. A reviewer who never wants the review of the whole keeps seeing it suggested until then.
