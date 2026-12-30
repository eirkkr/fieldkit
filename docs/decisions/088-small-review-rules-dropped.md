# 088 - Five small review rules are simpler

## Decision

- **A review's size follows the kind of change** it reads: small for a rename or rewording only, large for behaviour added, removed or deliberately changed, for an agent or a user, and medium otherwise. A fix, which makes behaviour do what it was already meant to, is medium. Changed lines, requirements and files are no longer counted.
- **There is one text for ending the reviews**, `Review ended by the reviewer at <stop>.` An ending is matched on its words up to the stop's name, so one posted in an older form still counts.
- **A step's tests go where the step names them**, with no `not confirmed` mark. A location the build finds it needs on top of those still sends the whole step to its `Done when`.
- **A word to build that comes with changes to the steps is not taken.** The steps are changed and the stage stops again. This holds for a waiting stage and for one already approved with no pull request, where `Steps ready` is posted before the steps are edited as well as after. A step with a commit stays as written, and its correction is a new step after the last.
- **A pull request's Review line reads `Review: Not run.` or `Review: Run.`**, followed by `Ended by the reviewer.` once they end the reviews. It is still derived from the comments.

This amends [ADR 075](075-the-reviewer-ends-the-review-loop.md) and [ADR 076](076-a-stage-stops-after-its-steps.md).

## Reason

A run that plans, builds or gates a stage loads a lot of instruction text, much of it for branches it never takes. [The change that cuts it](https://github.com/eirkkr/fieldkit/issues/285) drops rules that cost more than they gave:

- **Exact sizing** had an agent count lines, requirements and files, and read three thresholds, to pick one of three agents. What the change does is what decides how hard it is to review.
- **Two ending texts** kept a decline apart from word that enough had run, for a record that [ADR 086](086-drop-the-stage-record.md) dropped. They needed a rule for choosing between them when the reviewer's word did not say.
- **The `not confirmed` mark** existed for test locations the reviewer had not seen, which only a word to build sent with changes could produce.
- **Building in the same message as changes** built from steps the reviewer had never read, which is what the stop after the steps is for.
- **The round count** repeated what the findings comments and the counts at each stop already say.

Rejected:

- **Large for any change to what an agent or a user does**, fixes included: medium would have covered little beyond refactors, tests and docs, and a one-line fix rarely needs a high-effort review.
- **Keeping every rule** and only rewording them: the text they need is what the change set out to cut.
- **Listing the changes still to make in the early `Steps ready`**, so that a run dying before the edit would keep the request. A merge that changes the stage, and a run repeated after the edit, would each have needed rules for that list.

## Consequences

- A one-line deliberate change to behaviour suggests a large review, a big or risky fix only a medium one, and a long rename a small one.
- Asking for a change and a build in one message costs one more message.
- A run that dies before editing an approved stage's steps leaves the stage waiting without the request, which the reviewer has to make again. A waiting stage already had this gap.
- The Review line no longer says how many rounds ran.
