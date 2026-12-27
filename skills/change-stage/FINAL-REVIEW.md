# A change's final review

Reached from [SKILL.md](SKILL.md) when every stage of a change built in stages is closed. Rules are in `conventions/specs.md`, "The final review". A *fresh* agent is a subagent given only what a step lists, nothing from this conversation.

Record rows here go in the change's issue record, carried forward with the planning rows, the offer included, whether made here or by `GATE.md` "Approved" step 7. Write it ("Writing the record" in `skills/change-stage/GATE.md`) at each stop: the offer, the findings reported, the close.

Brief's Not yet specified still holds work: tell the reviewer, write the record ("Writing the record" in `skills/change-stage/GATE.md`), and stop; the change has stages left to plan.

Reviewer has not asked for the final review: offer it, saying what it would read, its size, the agent and effort proposed ("Sizing a suggestion" in `skills/change-stage/GATE.md`) and why that is or is not worth it for this change; ask whether to close the change; write the record ("Writing the record" in `skills/change-stage/GATE.md`); stop. Close it on their yes, writing the record ("Writing the record" in `skills/change-stage/GATE.md`).

When they ask for it:

1. Gather the change: for each stage closed by a PR, `gh issue view <stage> --json closedByPullRequestsReferences`, then `gh pr diff <pr>` and `gh pr view <pr> --json body`. A stage closed as not planned was dropped and has none. Read the newest record of every stage and of the change's issue ("The record"), and reconcile each that exists as "Writing the record" step 3 in `GATE.md` does, writing back the ones that change (its step 5): a closed stage's record is written nowhere else. A stage with none gets none.
2. Dispatch fresh agents, at the agent and effort proposed or the reviewer's change, over those diffs, with the brief's requirements and each PR body's **Changed from the plan**, whose unrelated fixes are expected, one per direction: requirements unmet; things built that no requirement asked for; requirements no test holds. A fourth reads them against the repo's conventions. Each rates its findings `BLOCKING` or `MINOR`: pass each the definition's words ("Review", "Rating").
3. Re-read every issue the change cites in code, comments and docs: open, and about the thing cited.
4. Reproduce each finding, then triage: one more stage to fix it, an issue to file, or rejected with the reason.
5. Post the findings on the change's issue under `## Final review`, each with its rating, with anything the change showed the process got wrong. Where a mechanical check would have caught a mistake, propose the check. With them, from the records: reviews suggested, run as proposed, run changed, declined, said enough and not addressed; the models and efforts that did the work; `no record` for a stage with none. This final review's own suggestion counts as run. An answer still `awaiting` on a closed stage or in a planning row counts as not addressed: `merge` alone never updates the record of the stage it merges.
6. Tell the reviewer the counts of every final review round ("Review", "Counts"), and what is left: each stage proposed and each issue to file, or that nothing is. On their yes to a stage, add it to the brief with its comment and create its sub-issue. Nothing left: ask whether to close the change, close it on their yes. Write the record ("Writing the record" in `skills/change-stage/GATE.md`) once reported, and again at the close.

Done when every requirement in the brief has been reported as met with a named test, or as a finding, and the reviewer has the counts and has been asked.
