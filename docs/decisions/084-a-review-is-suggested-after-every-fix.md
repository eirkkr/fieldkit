# 084 - A review is suggested after every fix

## Decision

After a fix, whether a review found it or the reviewer's answer led to it, a review of the fix is suggested, whatever its size or kind, and the agent does not advise against running it. There is no suggestion where nothing was fixed or changed, or where a word to build that came with the changes sends the run straight on to build.

It holds on a change's pull request and on an ordinary one, where the `push` skill makes the suggestion, since every fix there is committed through it.

This covers only the stop after a fix. At a first stop (a plan published, steps written, a PR opened) the agent still names the reviews worth running or says none is. It amends [ADR 075](075-the-reviewer-ends-the-review-loop.md), which left the judgement to the agent after a fix too.

## Reason

Over [one stage's PR](https://github.com/eirkkr/fieldkit/pull/283) and [the next plan](https://github.com/eirkkr/fieldkit/issues/285), the reviewer asked six times for a review the agent had advised against, and five of them found something ([the figures](https://github.com/eirkkr/fieldkit/issues/286)). The agent judged by the size or kind of the fix while the faults kept arriving in the fixes, and it was judging its own work.

Rejected:

- **Exempting a fix that only renames or rewords**: the agent would still decide whether its own fix is only that, which is the judgement that failed. Two of the fixes it advised against reviewing were described as partly wording ("the rest was wording") or "mostly removed text", and their reviews found faults. The exemption would save little, since a suggestion costs one line to read, and one left unanswered ends nothing.
- **A better test for the agent to judge by**: it would still be judging its own work.
- **The same rule at a first stop**: the evidence is all from fixes.
- **Leaving ordinary pull requests out**: the reason does not depend on the pull request being part of a change.
- **Stating it in `KIT.md`**, for ordinary pull requests: every session would load it, and `push` is loaded where a fix is committed.

## Consequences

- A trivial fix, such as a typo, gets a suggestion too. It is sized as any other change is, so a typo across three files that steer agents is proposed as large.
- More rounds are offered, some finding only small things, and fixing those by adding text grows the instructions an agent loads.
- The reviewer still ends the loop by declining or saying no more is needed. A decline ends suggestions for the whole gate, so turning down the review of a typo also silences a later, larger fix. Leaving the suggestion unanswered does not.
- An ending on an ordinary pull request is recorded as at a change's gate, by a comment on the pull request, so it holds in a later session. The `pr` and `push` skills, where reviews are suggested there, post it.
