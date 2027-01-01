# Reviews

Reviews to offer on this repo's plans, stage steps and PRs.

| Skill or agent | When to offer |
| --- | --- |
| `mattpocock-skills:grilling` | Before a plan is written: the questions only the reviewer can answer |
| A fresh agent (no skill) | A plan published: reading what the plan review in `skills/change-plan/ANSWER.md` lists |
| A fresh agent (no skill) | A stage's steps written, before its branch is cut: reading what the step review in `skills/change-stage/STEPS.md` lists |
| `mattpocock-skills:code-review` | A diff that makes choices (new content, a convention applied, a stage's requirements to meet), not a mechanical rename. Standards: diff against convention docs and ADRs. Spec: against the issue; for a stage, against its steps and the brief's requirements, the unrelated fixes named under the PR body's **Changed from the plan** being expected |
| `mattpocock-skills:writing-for-agents` | `KIT.md`, `CLAUDE.md`, a skill, a convention doc, or a doc one of them points to: what an agent reads, checked for restatement, no-ops, rules worth disclosing |
| `pr-review-toolkit:code-reviewer` | Logic in `scripts/` or `hooks/`: a diff that can go wrong in ways a check run misses (`just test-new-worktree` covers only `scripts/new-worktree.sh`) |
| `pr-review-toolkit:silent-failure-hunter` | A hook or check with a fallback or swallowed exit: one that fails open passes everything |
| `pr-review-toolkit:comment-analyzer` | A script's or hook's comments, checked against the code beside them |
| `security-review` (built into Claude Code) | A workflow reading PR text, or a hook: hooks run on every tool call, on every machine with the kit |

- `conventions/specs-review.md`'s "Review" covers when, which review and how findings are rated and handled; the skills say what each review reads, and size and run it.
- The cheaper model (small reviews) is Sonnet; the stronger (medium and large) is Opus.
- `code-reviewer` reads `CLAUDE.md` and unstaged changes by default. Give it the PR's diff (`git diff origin/main...HEAD`) and the convention docs the diff touches.
- `silent-failure-hunter` carries another stack's rules (Sentry, `logError`). Tell it to judge each failure path by what the hook or check is for: a check exiting 0 on an error reports a pass.
- `mattpocock-skills:code-review` runs its two axes in subagents that can invoke the skill again and fan out. Tell each to review directly and start no agents of its own.
