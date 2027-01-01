# 083 - A stage's PR body says how hard the merge is to undo

## Decision

The body of a change's stage PR has a Merge Danger item, in two parts: how hard the merge is to undo (easy, where a revert fixes it, or hard, where it would not) and who is affected if the change is wrong. It is written in the kit's own form, as part of "The PR body" in [specs.md](../../conventions/specs.md). The `pr` skill of the mattpocock-skills plugin is not used for that body. A change of one pull request takes the same body; an ordinary PR outside a change does not.

## Reason

Approving a stage also approves its merge, and the body the reviewer approves from did not say what a wrong merge would cost. A published release or deleted data calls for a closer read than a change a revert fixes.

The idea comes from the plugin's `pr` skill, which has a section of the same name. Rejected:

- **Using the plugin's body as a whole.** It is a summary, before and after evidence and Merge Danger. It has no place for what a stage's gate rests on: what changed from the plan, what is waiting on the reviewer and which reviews have run.
- **Leaving Merge Danger to the plugin's skill.** A repo may not have the plugin ([080](080-the-mattpocock-plugin-is-optional.md)).

## Consequences

- Amends [054](054-a-change-is-an-issue.md): the PR body holds one more thing.
- The answer is the agent's own judgement, written before the gate. A change sent back can make it stale, so whoever revises the body has to check it.
- No automated test checks that an agent writes it.

> Amended by [092](092-split-the-specs-convention.md): "The PR body" is in `conventions/specs-stage.md`.
