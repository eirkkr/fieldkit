# Reviewing a change

When a change is reviewed, how, and what is written about it. One part of [specs.md](specs.md).

## Review

Review is offered, and runs when the reviewer asks for it. A *fresh* agent is one given only what the step that asks for it lists, and nothing from the conversation, the planning or the build.

- **When it is offered.** Every stop for the reviewer closes as "Closing a stop" in `skills/change-stage/STOP.md` says. "After a fix" below says when one is suggested and when none is. Before any review has run, a mechanical rename or a word swap usually earns none, however the repo's list reads.
  - **After a fix.** At a change's stops every review reads the whole plan, steps or PR, whatever an earlier one read ([ADR 087](../docs/decisions/087-reviews-end-at-a-round-with-nothing-blocking.md)). The final review is outside all this.
    - A round with a `BLOCKING` finding that reproduces, or one that no review rated, has its findings fixed together. Then one more review is suggested, whatever the size of the fix, and the agent does not advise against running it.
    - Where this round and the one before, by its findings comment, each have a `BLOCKING` finding that reproduced, the suggestion says this is the second blocking round running.
    - The first rated round with no `BLOCKING` finding that reproduces ends the reviews: nothing is fixed for it, its findings are left, and no review is suggested.
    - On a PR such a round ends them only where it covered both axes, the repo's conventions and the requirements. After a narrower one, a review of both is still suggested.
    - A change the reviewer asks for, a left finding they name included, has a review suggested again. Steps a merged stage has rewritten are new to review. Any other change made after the reviews end is named as not reviewed.
  - **The reviewer ends it.** A decline, or word that no more is needed, ends suggestions at that gate (a PR at its gate, or a published plan awaiting its answer): a later fix there is not re-suggested. A review the reviewer asks for afterwards still runs, and the fixes it leads to are not re-suggested.
  - **The steps stop.** A stage's steps are a stop of their own, before its branch is cut. Its ending covers that stop only, so a plan's ending does not cover it, and it lasts through a new `Steps ready` ("A stage's issue" in [specs-stage.md](specs-stage.md)).
- **A PR review**, when run, is the one "Which skills" picks. The fresh-agent review and `mattpocock-skills:code-review` read it on two axes, kept apart: the repo's conventions, including whether everything a person will read is in plain words; and the requirements it says it delivers.
- **Rating.** Each finding is rated `BLOCKING` or `MINOR`. A `BLOCKING` one names a concrete failure in a situation likely to arise: what would be built wrong or could not be built, or, for a PR or a finished change, what goes wrong with it merged: work lost, an action taken without approval, a check skipped, less done than asked with nothing said, or a wrong result. Every other finding is `MINOR`. A fresh agent or a skill sees only what it is handed, so the agent asking for a review passes these words with each request. The building agent may raise a rating and never lowers one, though it rejects a finding it cannot reproduce.
- **Counts.** The stop that follows a review gives the `BLOCKING` and `MINOR` counts of every round at that stop, oldest first, read from the findings comments. Findings are counted as rated, a rating the building agent raised counting as raised, whatever became of each. Two reviews in one round are summed, and one that did not rate is named as `not rated`. A round is everything run for one request of the reviewer, whether one skill, two or the two axes, and counts once: it is one `## Review findings` comment from an `OWNER`, `MEMBER` or `COLLABORATOR` author, on the PR for a PR and on the issue for a plan. At the steps stop it is such a comment on the stage's issue posted after the first `Steps ready` (a change of one pull request keeps its plan's rounds on the same issue). A final review's rounds are the `## Final review` comments on the change's issue from `OWNER`, `MEMBER` or `COLLABORATOR` authors: more than one where a stage it led to is followed by another final review.
- **Findings.** The building agent reproduces each one before acting on it, and gives it an outcome. In a rated round where no `BLOCKING` finding reproduces, the others are left instead ("After a fix"): listed, and neither fixed nor waiting.
  - The findings go on the PR, or on the issue for a plan or a stage's steps, as a comment headed `## Review findings`. It says what ran (the skill or agent, its model and effort), on a PR the head it read and whether it covered both axes, and each finding with its rating and outcome, and on a plan what each `BLOCKING` one breaks and any shared cause. Every round posts one, reading `No findings.` when it found none.
- **Which skills.** A repo names the skills to offer, each with when to offer it, as a table of skill and "When to offer" (for example `mattpocock-skills:code-review` | a diff that makes choices, not a rename; "None - a fresh agent" | a plan published) under a `## Reviews` heading in its own `CLAUDE.md`, or in a doc that heading points to. The same place may say which model the cheaper and the stronger model a suggestion proposes are. The reviewer names one for a single run. The conversation wins over the repo, and the repo over the defaults this section gives. For a change's PR review the order is:
  1. The review the reviewer names.
  2. Otherwise, the review the repo's table gives. Where no row matches, none is proposed, except after a fix, where the review in choice 3 is proposed.
  3. With no table, or where the reviewer asks for a review without naming one and no row matches, `mattpocock-skills:code-review` where installed ("Plugin skills" in [specs.md](specs.md)), else two fresh agents on the two axes.

  A skill that is not installed is skipped, whoever named it: the agent says so and takes the next choice. Where nothing is left, choice 3 applies, even where the repo has a table. A bare `code-review`, from the reviewer or in a table, means `mattpocock-skills:code-review` where that is installed, and Claude Code's own review where it is not. `/code-review` and `ultra` always mean Claude Code's own. Reviews of a plan, of a stage's steps and of a whole change, and of an ordinary PR, do not default to `mattpocock-skills:code-review`.

## The final review

A change built in stages can be read once more as a whole when its last stage has merged, for what no single stage shows. A change of one pull request has none: its one PR is the whole change, and closes it. `skills/change-stage/FINAL-REVIEW.md` says how it is run.

Its findings are a comment on the change's issue whose first line is `## Final review`, each with its rating. The comment also holds anything the change showed the process got wrong, and where a mechanical check could have caught the mistake, the check is proposed in place of another written rule.

## How an ending is written

The reviewer's ending of the review loop is written down too, as a comment of its own naming the stop:

| Stop | Comment, where it goes |
| --- | --- |
| A PR at its gate | `Review ended by the reviewer at PR.`, on the PR |
| A published plan | `Review ended by the reviewer at plan.`, on the plan's issue |
| A stage's steps | `Review ended by the reviewer at steps.`, on the stage's issue |

- **Which governs.** The newest such comment for that stop from an `OWNER`, `MEMBER` or `COLLABORATOR` author, so a second ending replaces the first.
- **Older forms.** An ending is matched on its words up to the stop's name, so one posted in an older form, with `(declined).` or `(no more needed).` after it, counts.
