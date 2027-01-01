# Planning a change

What a change's brief holds, and what planning takes. One part of [specs.md](specs.md).

## The brief

The change's issue is labelled `change`, and its body is the brief: all the reviewer reads to approve the plan. Each section is a `##` heading with exactly this name, in this order, and an empty one says so:

- **Why** - two sentences at most.
- **What you get** - what is different once the change lands, as its user sees it.
- **Requirements** - `R1`, `R2`, and so on, each one sentence saying what the software must do, plain to read and exact enough for a test to hold.
- **Decisions** - a line for each choice the reviewer could have made differently: what was chosen, and over what. One not put to them says `Proposed, not asked.`, and the mark goes once they answer it, even by keeping it. Approval answers every decision as it then stands, and marks left stay as written; one added or changed later is answered only by the reviewer.
- **Yours to decide** - what asking could not settle before the brief was written.
- **Least sure of** - where the plan is likeliest wrong.
- **Out of scope** - what someone might expect of this change and will not get.
- **Stages** - `One pull request.` where one fits. Otherwise a numbered line per stage, in build order: what it delivers and which requirements. Every requirement is delivered by a stage, or named under the next heading.
- **Not yet specified** - work seen coming but not yet sayable in a line. When stages have landed and it can be, it is proposed to the reviewer as a new stage at a stage's gate, and added on their yes.

All but the requirements fits one screen.

- The brief names behaviour and interfaces (a type, a command, a rule), which survive a refactor; a file path or a snippet is out of date before its stage starts.
- Another issue is named by its title, with the link inside the name.
- The brief always says the plan as it now stands: every edit comes with a comment on the issue saying what changed, why, and where that was decided.

### Planning to decide, not only to build

A plan prices every part of a change, and can disagree badly with a proposal, which argues only from what it offers. Worth the days where a decision is large, hard to undo, and argued mostly from principle.

- **A plan priced to decide** is one the reviewer asks for to learn whether to do a change. Every stage's steps are written before approval, each into its sub-issue, created as the plan is published.
- **Plan growth is a decision signal.** One still growing at the end of its own audit is not understood; growth with no added scope means the work is bigger than anyone can yet see.
- **If the answer is no, the plan is the most valuable output.** Link the closed issue from the ADR and leave it, with its stages, in its original tense: rewriting it edits the evidence.

### What a plan tends to miss

- Replacing a component (library, datastore, framework) risks the **guarantees the old one supplied incidentally**. Ask what the design relies on that no line of code asks for. One consumer leaving a document store found three its ADR missed: API keys could not outlive their user, being embedded in it; a thread could share the request's connection, the driver's client being thread-safe; and records written before a mid-file fault stayed written, each write standing alone.
- An example artifact is authoritative for *shape*; audit its *values* before it becomes a golden fixture, which enshrines its bugs too.
- A claim about existing code, reasoned out and never checked, reads as fact to whoever builds on it. One consumer's plan said an upload helper would work unchanged; it flattened only one level deep.
- Between stages, users and stored data meet what has merged before the rest has adapted. Ask what they can meet then, and whether a write can lose what another path wrote. One consumer's plan would have let a form saved between two stages wipe another path's data.
