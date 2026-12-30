# 089 - A script says where a change stands

## Decision

`scripts/change-state.py` prints where a change and each of its stages stand: who approved the plan, how far the build notes run, which merged stages they still owe, and one state per stage. The change skills and `merge` take those answers from it and no longer work them out from comments, branches and pull requests. Its states, and the order they are tried in, are written in its docstring.

It only reads. When it cannot read something it prints no state and exits non-zero, and the run stops.

A read of a change's or a stage's issue also leaves out `## Record` comments and hidden build notes.

## Reason

A run worked out each stage's state from prose: conditions on comment times, commit subjects, branches and pull requests, repeated in part by the steps stop, the posting of build notes and `merge`. Doing so took reading every open stage's issue. A script applies the conditions one way every time, and tests hold each of them. [The change this belongs to](https://github.com/eirkkr/fieldkit/issues/285) sets out to cut what a run loads, and most of the bytes in a change's issue were outdated build notes.

Rejected:

- **Keeping the prose**, with only the filtered reads. Each run would still work the state out, and nothing would test that it got the same answer twice.
- **A script that also posts and hides comments.** Writing to GitHub needs its own tests and failure handling, for less text saved.
- **Falling back to the prose when the script fails.** It would keep every condition in the skills, which is the text being cut, and a run that could not read one thing would likely misread the rest.

## Consequences

- A run now stops on a read the old text left to the agent's judgement, such as build notes whose second line names neither the plan nor a stage.
- A stage whose pull request has merged reads as merged before GitHub closes its issue, where the old rules would have offered to resume it.
- A change to how a state is decided is a change to the script and its tests, not to a skill.
- The skills did not get shorter: running the script and saying what to do when it fails costs about what the removed conditions did. The saving is in what is no longer read from GitHub.
- A repository using the kit needs `python3` 3.9 or later for the change skills.
