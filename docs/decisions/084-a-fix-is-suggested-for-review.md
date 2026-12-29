# 084 - A fix is suggested for review unless it only renames or rewords

## Decision

After a fix, whether a review found it or the reviewer asked for it, a review of the fix is suggested unless the fix only renames or rewords, and the agent does not advise against running it. A fix that changes what a rule, a requirement or code does is neither, however small.

This covers only the stop after a fix. At a first stop (a plan published, steps written, a PR opened) the agent still names the reviews worth running or says none is. It amends [ADR 075](075-the-reviewer-ends-the-review-loop.md), which left the judgement to the agent after a fix too.

## Reason

Over [one stage's PR](https://github.com/eirkkr/fieldkit/pull/283) and [the next plan](https://github.com/eirkkr/fieldkit/issues/285), the reviewer asked six times for a review the agent had advised against, and five of them found something ([the figures](https://github.com/eirkkr/fieldkit/issues/286)). The agent judged by the size or kind of the fix while the faults kept arriving in the fixes, and it was judging its own work.

Rejected:

- **A better test for the agent to judge by**, over removing the judgement: the second cause would remain.
- **The same rule at a first stop**: the evidence is all from fixes.

## Consequences

- More rounds are offered, some finding only small things, and fixing those by adding text grows the instructions an agent loads.
- The reviewer still ends the loop by declining or saying no more is needed.
