# Planning a change

What a change's brief holds, and what planning one takes. One part of [specs.md](specs.md).

## The brief

The change's issue is labelled `change`, and its body is the brief: all the reviewer reads to approve the plan. It has these sections, each a `##` heading with exactly this name, in this order, and one with nothing in it says so:

- **Why** - two sentences at most.
- **What you get** - what is different once the change has landed, as its user sees it.
- **Requirements** - numbered `R1`, `R2`, and so on. Each is one sentence saying what the software must do, plain enough to read and exact enough for a test to hold. The cases that test it are written with the stage that builds it.
- **Decisions** - each choice the plan makes that the reviewer could have made differently, in a line: what was chosen, and over what. One that outlasts the change also gets an ADR (see `decisions.md`), written as a step of the first stage that relies on it. A choice not put to the reviewer says `Proposed, not asked.` The mark goes once they answer it, even where the choice stands. Approving the plan answers every decision as it then stands, and any mark left stays as written. One added or changed after that is answered only when the reviewer answers it.
- **Yours to decide** - what could not be settled by asking before the brief was written.
- **Least sure of** - where the plan is most likely wrong.
- **Out of scope** - what someone might expect this change to do that it will not.
- **Stages** - `One pull request.` for a change that fits one. Otherwise one numbered line each, in the order they are built: what the stage delivers and which requirements. Every requirement is delivered by a stage, or named under the next heading.
- **Not yet specified** - work that can be seen coming but not yet said in a line. As stages land and it can be, a new stage is proposed to the reviewer at that stage's gate, and added on their yes.

Everything but the requirements fits one screen.

- The brief names behaviour and interfaces - a type, a command, a rule - which survive a refactor. A file path or a snippet is out of date before the stage that needs it starts.
- Another issue is named by its title, with the link inside the name.
- The brief always says the plan as it now stands. Every edit to it comes with a comment on the issue saying what changed, why, and where that was decided: the body is the plan, and the comments under it are how the plan got there.

### Planning to decide, not only to build

A plan prices every part of a change, where a proposal argues only from what it offers; the two can disagree badly. Worth the days where a decision is large, hard to undo, and argued mostly from principle.

- **A plan priced to decide** is one the reviewer asks for to learn whether to do a change. Every stage's steps are written before approval, each into its sub-issue, created as the plan is published.
- **Plan growth is a decision signal.** One still growing at the end of its own audit has not been understood; growth with no added scope means the work is bigger than anyone can yet see.
- **If the answer is no, the plan is the most valuable output.** Link the closed issue from the ADR and leave it, with its stages, in its original tense: rewriting it edits the evidence.

### What a plan tends to miss

- When a change replaces a component (library, datastore, framework), the risk is the **guarantees the old one supplied incidentally**, which nothing wrote down. Ask: what does the current design rely on that no line of code asks for?

  One consumer's evaluation of leaving a document store found three, none in the ADR comparing options: API keys could not outlive their user because they were embedded in it; a thread could share the request's connection because the driver's client was thread-safe; records written before a mid-file fault stayed written, because each write stood alone.
- An example artifact is authoritative for *shape*; audit its *values* before it becomes a golden fixture, which enshrines whatever is in it, bugs included.
- A claim about existing code, reasoned out and never checked, reads as fact to whoever builds on it. One consumer's plan said an upload helper would work unchanged, when it flattened only one level deep.
- Between one stage and the next, users and stored data meet what has merged before the rest has been adapted to it. Ask: what can a user or a stored document meet then, and can a write lose what another path wrote? One consumer's plan would have let a form save between two stages wipe data written by another path.
