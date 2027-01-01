# A change's stages

What a stage, its issue and its pull request contain. It is one part of [specs.md](specs.md).

## Stages

A change that fits one pull request has no stages: it is claimed, built and closed on its own issue, and what is said here of a stage's issue, steps and gate applies to the change itself.

A stage is the smallest part of a larger change that leaves the default branch green and says one thing. It is also what merges: one stage is one branch, cut from the default branch, and one pull request ([ADR 041](../docs/decisions/041-stage-is-the-merge-unit.md)).

- **One idea.** The reviewer can say what the stage did in a sentence.
- **Three to six steps, eight at the most.** When the choice is open, split: a smaller stage is a cheaper review.
- **Walking skeleton first.** Get the whole thing running end to end, on stubs where it must, before deepening any part. A stage that tests a risky assumption comes early, while changing course is cheap.
- **Independently mergeable.** Anything half-built when the stage ends is complete to the user or unreachable. There are three ways, cheapest first:
  - **Not wired up.** Built and tested, but nothing reaches it (a route not registered, a command in no group, a function with no caller): nothing to clean up.
  - **Behind a flag.** Off until a later stage switches it on, and removed by a step in the stage that finishes the work.
  - **Beside the old path.** Build the replacement alongside and swap in one stage.

  A stage that needs a flag is often a boundary drawn in the wrong place.

### A stage's issue

- It is a sub-issue of the change, titled `Stage <k> - <name>`, created with the stage's one line and requirement numbers.
- Stages run in the brief's order. One is marked blocked by another, in its change or another, only where it cannot be built without it, so the unmarked are free to be reordered or dropped. A change that waits on another is marked the same way.
- Whoever starts a stage claims it first, by assigning its issue to themselves. A claimed stage is left to its owner, except for the change below that a merged stage forces on it.
- Its steps are written when it starts: each numbered, one action, with a `Done when ...` that running or looking at something can check.
- The cases that test a requirement are written with the stage that builds it. A decision in the brief that outlasts the change also gets an ADR (see [decisions.md](decisions.md)), written as a step of the first stage that relies on it.
- Where `mattpocock-skills:tdd` is installed ("Plugin skills" in [specs.md](specs.md)) and the repository's tests can hold what a step changes, the step names its *test locations*: each interface its tests exercise, which `tdd` calls a *seam*, and the test file where that helps.
- The steps go in the stage's issue under `## Steps`, with its branch under `## Branch`, named by the branch rules in [git.md](git.md), whose prefixes are not the commit types. A change of one pull request has them in a comment on its own issue, under the same headings.
- What an earlier stage finds that changes a later one is edited into the later stage's issue, with a comment saying so. Found as the stage merges, that comment's first line is `Changed by stage <k>.`, and "Posting the build notes" in `skills/change-stage/NOTES.md` says what else happens to that stage.
- A step with a commit on the stage's branch, here or on `origin`, stays as written: what has to change in its work is a new step after the last.
- Two comments on the stage's issue mark the stop after its steps: `Steps ready`, the first line once the steps are written and re-read, and `Steps approved to build by @<login>.`, the reviewer's word to build, written by the agent on that word and matched on its first line. The newest of each from an `OWNER`, `MEMBER` or `COLLABORATOR` author governs, and a new `Steps ready` voids older approvals, not an ending of the reviews.

## Building a stage

- **One step, one commit.** Its subject ends with the stage and step, as `(2.3)`, so a stage picked up again can be matched against its steps. Its body says why, and what the step needed that the steps did not foresee.
- **An unrelated fix is its own commit**, with no step number, named under the PR body's **Changed from the plan** ([ADR 079](../docs/decisions/079-fix-findings-on-the-branch.md)). `KIT.md`'s "Findings" says what is fixed on a stage's branch, as on any work branch.
- **Then a full stop: the gate.** The PR waits for the reviewer to approve it, send it back, ask for a review or end the review. The next stage begins when it is asked for, on a branch cut from the default branch ([ADR 049](../docs/decisions/049-approval-does-not-start-the-next-stage.md)), and stops after its steps until the word to build ([ADR 076](../docs/decisions/076-a-stage-stops-after-its-steps.md)).

### The PR body

The PR body is the reviewer's page, and holds only what needs them. Write and revise it from this list, not with `mattpocock-skills:pr`.

- The stage in a few sentences: what now works, and what does not yet.
- **Changed from the plan** - what was built differently from the brief or the steps, with why, and each unrelated fix; or one line saying nothing was.
- **Merge Danger** - what a mistaken merge costs, in two labelled parts:
  - **How hard to undo:** easy, where a revert fixes it, or hard, where it would not, as with a published release or deleted data.
  - **Who is affected:** the people or systems a mistake would reach.
- **Waiting on you** - each finding waiting for the reviewer, a proposed issue included, with what is proposed and why, until answered. Left out when none waits.
- **Yours to overturn** - choices the agent made between real alternatives, or one line saying there were none.
- **Try it** - one thing to do by hand and what a good result looks like, saying whether the agent could do it. Copy the steps and result from the repo's manual-testing guide, where it has one.
- **Review** - `Review: Not run.`, or `Review: Run.` once the PR has a `## Review findings` comment from an `OWNER`, `MEMBER` or `COLLABORATOR` author. Once it has an ending comment from such an author ("How an ending is written" in [specs-review.md](specs-review.md)), the line continues with `Ended by the reviewer.` Whoever rewrites the line derives it again from the comments, never from the old line.

Every other command in the body was run as written. The body closes the stage's issue, or the change's for a change of one pull request.

### What is said at a gate

A decision made while a stage is reviewed is written where it will be found: the exchange in the PR's gate comment; an edit to the brief, with its comment, if the plan changed ("The brief" in [specs-plan.md](specs-plan.md)); an ADR if it outlasts the change. A gate settled only in a terminal leaves nothing behind.

A PR has one gate comment, its first line `## Gate`, posted at the first send-back, or at approval where something was decided with nothing sent back, and edited in place after ([ADR 078](../docs/decisions/078-one-record-comment-and-one-gate-comment.md)). It sums up what was sent back and what changed, not each message: a request that revises an earlier one rewrites its line. At approval it also takes what the gate decided. With nothing sent back and nothing decided, there is none. The newest unhidden one from an `OWNER`, `MEMBER` or `COLLABORATOR` author is the gate comment.
