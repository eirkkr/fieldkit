# A change's build notes

What the next agent reads about a change. It is one part of [specs.md](specs.md).

## The build notes

The build notes are a comment on the change's issue, its first line `## Build notes` and its second how far they run: `Through the plan.`, then `Through stage <k>.` They are for the next agent, in whatever form serves it; no person is asked to read them.

- The first is posted with the plan, holding what only the build needs: the contracts between the change's parts (fields, types, what may be absent; prefer file-in, file-out boundaries, so each part is tested alone) and the unproved assumptions, as below. It states the plan's central promise, the claim the rest exists to keep (such as "never reports an error that is untrue"), or that it has none.
- A posting that follows a merge adds the state (interfaces as built, which test holds each requirement, stopgaps to remove) and says for each stage it adds whether the plan still holds, and which later stages have to change, or `none`.
- The notes are posted again, second line unchanged, when a changed plan or a settled assumption alters them.
- A claim the plan makes about existing code (that something works unchanged, refuses an input or needs no change) is checked against that code as it is written, and the notes give its `file:line`, or for a claim of absence the search that found nothing. The brief still names behaviour, not paths.
- An assumption that a script over real data, a few lines run against the framework, a research read or a throwaway prototype can settle is settled before approval, and the notes record what was run and what it showed.
  - One that needs built code waits, with the stage that will test it.
  - One the agent cannot settle itself, such as for want of access to the data, goes under the brief's **Least sure of** with what would settle it, and the notes list it with the same in place of a stage.
  - Settling one leaves nothing in the repository's files or branches, including any file or branch a plugin skill would make.
  - Anyone who can see the repository can read what is posted about a plan, so no issue or comment about one holds a record from the data: totals and conclusions only.
- A requirement is named by its number: only the brief holds its words.
- Each is posted whole: the agent reads the newest, carries it forward, then hides as outdated every earlier one still showing. Only the newest comment opening with the marker is read; earlier ones are history.
- About 150 lines is the cap; outgrowing it means the change should have been two.
