# A change's build notes

What the next agent reads about a change. One part of [specs.md](specs.md).

## The build notes

The build notes are a comment on the change's issue whose first line is `## Build notes` and whose second says how far they run: `Through the plan.`, then `Through stage <k>.` They are written for the next agent, in whatever form serves it; no person is asked to read them.

- The first is posted with the plan. It holds what only the build needs: the contracts between the change's parts - fields, types, what may be absent, with file-in, file-out boundaries preferred so each part is tested alone - and the assumptions the plan rests on but has not proved, as below. It also states the plan's central promise, the claim the rest of the plan exists to keep (such as "never reports an error that is untrue"), or says that it has none.
- One posted after a merge adds the state: the interfaces as built, which test holds each requirement, stopgaps still to remove.
- A posting that follows a merge says for each stage it adds whether the plan still holds, and which later stages have to change, or `none`.
- The notes are also posted again, their second line unchanged, when a change to the plan, or a settled assumption, alters them.
- A claim the plan makes about existing code, such as that something works unchanged, refuses an input or needs no change, is checked against that code as it is written, and the notes give its `file:line`. A claim that something is absent has no line, so the notes give the search that found nothing. The brief still names behaviour, not paths.
- An assumption that a script over real data, a few lines run against the framework, a research read or a throwaway prototype can settle is settled before approval, and the notes record what was run and what it showed.
  - An assumption that needs built code waits, with the stage that will test it.
  - One the agent cannot settle itself, such as for want of access to the data, goes under the brief's **Least sure of** with what would settle it, and the notes list it with the same in place of a stage.
  - Whatever settles an assumption leaves nothing in the repository's files or branches, including any file or branch a plugin skill would make.
  - Anyone who can see the repository can read what is posted about a plan, so nothing posted about one, issue or comment, holds a record from the data: totals and conclusions only.
- The notes name a requirement by its number. The brief holds the only copy of its words.
- Each is posted whole. The agent posting reads the newest, carries it forward, then hides as outdated every earlier one still showing. The newest comment that opens with the marker is the only one read; the earlier ones are the history.
- About 150 lines is the cap. Notes that outgrow it mean the change should have been two.
