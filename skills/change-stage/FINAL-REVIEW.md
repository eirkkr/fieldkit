# A change's final review

Reached when every stage of a change built in stages is closed: from [SKILL.md](SKILL.md), or from the last stage's approval. The change's and stages' comments are read as "Who an agent listens to" in `conventions/specs.md` says.

Brief's Not yet specified still holds work: tell the reviewer the change has stages left to plan, and stop.

Reviewer has not asked for the final review: offer it, saying what it would read, its size, the agent and effort proposed ("Sizing a suggestion" in `skills/change-stage/STOP.md`) and why it is or is not worth it for this change; ask whether to close the change; stop. Close it on their yes.

When they ask for it:

1. Gather the change: for each stage closed by a PR, `gh issue view <stage> --json closedByPullRequestsReferences`, then `gh pr diff <pr>` and `gh pr view <pr> --json body`. A stage closed as not planned was dropped and has none.
2. Dispatch fresh agents, at the agent and effort proposed or the reviewer's change, over those diffs, with the brief's requirements and each PR body's **Changed from the plan**, whose unrelated fixes are expected, one per direction: requirements unmet; things built that no requirement asked for; requirements no test holds. A fourth reads them against the repo's conventions. Each rates its findings `BLOCKING` or `MINOR`: pass each the definition's words ("Review", "Rating" in `conventions/specs-review.md`).
3. Re-read every issue the change cites in code, comments and docs: open, and about the thing cited.
4. Reproduce each finding, then triage: one more stage to fix it, an issue to file, or rejected with the reason.
5. Post the findings comment on the change's issue ("The final review" in `conventions/specs-review.md`).
6. Tell the reviewer the counts of every final review round ("Review", "Counts" in `conventions/specs-review.md`), and each stage proposed and issue to file, or that there is nothing left. On their yes to a stage, add it to the brief with its comment ("The brief" in `conventions/specs-plan.md`) and create its sub-issue ("A stage's issue" in `conventions/specs-stage.md`). Nothing left: ask whether to close the change, and close it on their yes.

Done when every requirement in the brief has been reported as met with a named test, or as a finding, and the reviewer has the counts and has been asked.
