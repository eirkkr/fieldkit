# 087 - Reviews end at the first round with nothing blocking

## Decision

At a change's stops (its plan, a stage's steps and a stage's pull request):

- Every review reads the whole, whatever an earlier one read.
- A round with a blocking finding that reproduces has its findings fixed together, and one more review is suggested.
- The first rated round with none ends the reviews. Nothing is fixed for it, and its findings are listed as left. On a pull request it ends them only where it covered both axes, the repository's conventions and the requirements, so that one specialist skill finding nothing cannot end them. An edit the reviewer asks for, a left finding they name included, has a review suggested again.
- Where two rounds running have a blocking finding, nothing is fixed for the second until the reviewer chooses: simplify, take that part out, or carry on patching.
- A blocking finding names a concrete failure in a situation likely to arise. The building agent may raise a rating and never lowers one.

Leaving the findings of a round with nothing blocking holds on any pull request, through `KIT.md`, which also has every review of a branch asked to rate its findings. Suggesting a review after a fix on a pull request that is not part of a change is left to [a later design](https://github.com/eirkkr/fieldkit/issues/296).

This supersedes [ADR 084](084-a-review-is-suggested-after-every-fix.md), and amends [ADR 075](075-the-reviewer-ends-the-review-loop.md) and [ADR 079](079-fix-findings-on-the-branch.md).

## Reason

Suggesting a review after every fix gave no point to stop at, since a reviewer asked to find faults in prose instructions nearly always finds some. [One pull request](https://github.com/eirkkr/fieldkit/pull/300) took four rounds, with these blocking and minor findings: 1 and 14, 0 and 11, 3 and 9, 0 and 7. Each fix added wording, and two of the third round's three blocking findings were in wording that earlier fixes had added. Fixing nothing for a round with nothing blocking stops that supply of new text, and leaves the text the last round read as the text that merges, unless something else changes it.

Two blocking rounds running suggest that the patching is itself making faults, so the reviewer is asked before there is any more of it. The rating decides when the reviews end, so the agent that wrote the fixes may raise one and not lower it.

Reading the whole each time also answers a second gap: a review of the fixes alone never rereads the whole, so fixes can clash and the whole can drift from its goal with every edit looking right.

Rejected:

- **A review of the fixes with a second one of the whole**: the same pull request built this first. It needed rules on which of the two a "no" or a bare `review` meant, and all four of its blocking findings were about those rules.
- **A third rating for wording**: every round of that pull request also had a minor finding about behaviour, sorted after the fact, so it would have cut no round.
- **Ending the reviews but still fixing minor findings**: those fixes would merge unreviewed, and fixes are where faults kept arriving.
- **A cheaper model once only minor findings are left**: it saves no round.
- **A fixed number of rounds**: it can end with a blocking fault unfixed.
- **Making the fixes after two blocking rounds remove or simplify text**: sometimes the right fix adds something, which needed an exception, and the case for forcing it rested on a few examples from this repository.

## Consequences

- Known minor faults merge, listed as left (in the findings comment, at a change's stops). On code, one can be a real bug, which the reviewer has to pick out.
- One round with nothing blocking can miss something. In the pull request above, one blocking finding of the third round was in text that the first round had read.
- Reading the whole costs more on a large pull request than reading the fixes.
- A change made after the reviews end that the reviewer did not ask for, such as a fix for a failing check, merges unreviewed. The stop says so.
- When the reviews end now rests on the rating.
