# 084 - A review is suggested after every fix

## Decision

After a fix, whether a review found it or the reviewer's answer led to it, a review of the fix is suggested, whatever its size or kind, and the agent does not advise against running it. There is no suggestion where nothing was fixed or changed, or where the run moves straight on: a word to build that came with the changes, or the edits an approval itself brings.

It holds at a change's stops: its plan, a stage's steps and a stage's pull request. A pull request that is not part of a change is left to [a later design](https://github.com/eirkkr/fieldkit/issues/296).

This covers only the stop after a fix. At a first stop (a plan published, steps written, a PR opened) the agent still names the reviews worth running or says none is. It amends [ADR 075](075-the-reviewer-ends-the-review-loop.md), which left the judgement to the agent after a fix too.

## Reason

Over [one stage's PR](https://github.com/eirkkr/fieldkit/pull/283) and [the next plan](https://github.com/eirkkr/fieldkit/issues/285), the reviewer asked six times for a review the agent had advised against, and five of them found something ([the figures](https://github.com/eirkkr/fieldkit/issues/286)). The agent judged by the size or kind of the fix while the faults kept arriving in the fixes, and it was judging its own work.

Rejected:

- **Exempting a fix that only renames or rewords**: the agent would still decide whether its own fix is only that, which is the judgement that failed. Two of the fixes it advised against reviewing were described as partly wording ("the rest was wording") or "mostly removed text", and their reviews found faults. The exemption would save little, since a suggestion costs one line to read, and one left unanswered ends nothing.
- **A better test for the agent to judge by**: it would still be judging its own work.
- **The same rule at a first stop**: the evidence is all from fixes.

## Consequences

- A trivial fix, such as a typo, gets a suggestion too. It is sized as any other change is, so a typo across three files that steer agents is proposed as large.
- More rounds are offered, some finding only small things, and fixing those by adding text grows the instructions an agent loads.
- The reviewer still ends the loop by declining or saying no more is needed. A decline ends suggestions for the whole gate, so turning down the review of a typo also silences a later, larger fix. Leaving the suggestion unanswered does not.
- No step brings the rule to the fixes on an ordinary pull request, though the reason for it holds there too.

> Amended by [087](087-a-review-of-the-whole-is-offered-too.md): a review of the whole plan or pull request is now suggested too where it has changed since one last read all of it, even after a review of a fix that leaves nothing more to fix. Turning down only some of the suggested reviews, or that review of the whole, does not end the suggestions.
