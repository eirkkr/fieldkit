# Suggestions and comments at a stop

Taken wherever a run suggests a review, edits a comment in place or hides one.

## Closing a stop

A stop is where a run ends its turn for the reviewer: a plan published or awaiting its answer, a stage's steps or a stage waiting, a PR at its gate or just opened, and a fix made after any of them. To close one:

1. Say what has not been reviewed.
2. Look for this stop's newest ending comment ("How an ending is written" in `conventions/specs-review.md`). Where one governs, suggest nothing.
3. Else name each review that applies, as "Sizing a suggestion" gives, its reason drawn from what changed, or say in one line that none is. The step that cites this says which apply. Where it does not: each worth running ("Review" in `conventions/specs-review.md`) where none has run at this stop, else what "After a fix" in `conventions/specs-review.md` gives.
4. Stop.

## An ending with another ask

The ending is recorded first, and the rest of the message is then acted on as it would be alone: a change asked for is a send-back, an approval is approval, a review asked for still runs. None of them suggests another review. Nor do the edits an approval itself brings, such as data confirming an assumption or a record of what the gate decided.

## Sizing a suggestion

For every stop that suggests a review, the final review's offer included. A suggestion names the review, its size, its reason, and the agent and effort proposed, so the reviewer can change either before it runs. A review asked for that no suggestion proposed is sized the same way.

**The size.** Judge it on what the review reads: of a plan the brief, the notes and a priced plan's steps, of steps the steps, of a PR its diff, and of the final review the diffs. A later review is sized over all it reads, as the first. Then:

- *Small*: a rename or rewording only.
- *Large*: behaviour added, removed or deliberately changed, for an agent or a user. A fix, which makes behaviour do what it was already meant to, is not one.
- *Medium*: anything else, such a fix included.

Where it holds more than one kind, the larger size wins.

**The agent and effort.**

| Size | Agent | Effort |
| --- | --- | --- |
| Small | the cheaper model | medium |
| Medium | the stronger model | medium |
| Large | the stronger model | high |

The repo's reviews doc (the `## Reviews` heading in its `CLAUDE.md`, or the doc that heading points to) may say which model each tier is. Where it does not, the suggestion names the tier and the model you would pick for it.

A review run through a skill names the skill and the effort, and no model where the skill has none to choose. A skill with no effort setting is run by a subagent of the size's tier, the effort set when dispatching it. A review's parallel axes count as one review, each run at the size's agent and effort.

Exception: `mattpocock-skills:code-review` on a change's PR runs as "A review asked for" in `GATE.md` gives, with no subagent around it. Its suggestion names the model too, so the reviewer can change it.

The sizes top out at high. The reviewer names `xhigh`, `max` or `/code-review ultra`; none is proposed unasked.

## One comment, edited in place

For the gate comment (on a PR, first line `## Gate`).

1. Find it: in `gh pr view <pr> --json comments`, the newest with that first line, `isMinimized` false, `authorAssociation` `OWNER`, `MEMBER` or `COLLABORATOR`.
2. None: post it (`gh pr comment <pr> --body-file -`).
3. Else edit that one. Write its whole new body, carried forward from the body just read and never from memory, to a temporary file outside the tree:

   ```sh
   gh api graphql -f id=<comment id> -F body=@<file> -f query='mutation($id:ID!,$body:String!){updateIssueComment(input:{id:$id,body:$body}){issueComment{url}}}'
   ```

   Refused: post that body as a new comment and tell the reviewer; the newest governs.

A gate comment, posted or edited, also takes any send-back fix among the PR's commits that it lacks: a run can die between the fix and the comment.

## Hiding a comment

```sh
gh api graphql -f id=<comment id> -f query='mutation($id:ID!){minimizeComment(input:{subjectId:$id,classifier:OUTDATED}){minimizedComment{isMinimized}}}'
```

Hide refused: give the reviewer the comment's link to hide it by hand, carry on.
