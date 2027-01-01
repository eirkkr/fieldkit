# Decisions

Lightweight architecture decision records (ADRs) for non-obvious design choices. See [conventions/decisions.md](../../conventions/decisions.md) for the format.

| # | Decision | Status |
| --- | --- | --- |
| 001 | [Distribute conventions by @-import](001-import-not-copy.md) | Accepted |
| 002 | [Tier always-on vs load-on-demand](002-always-on-vs-load-on-demand.md) | Accepted |
| 003 | [Absolute paths in CLAUDE.md](003-absolute-import-paths.md) | Superseded |
| 004 | [Lint with uvx, not a uv project](004-lint-via-uvx.md) | Accepted |
| 005 | [Flat, content-shaped structure](005-flat-repo-structure.md) | Accepted |
| 006 | [Symlink kit reference](006-symlink-kit-reference.md) | Accepted |
| 007 | [Agents don't run linters](007-agents-dont-run-linters.md) | Superseded |
| 008 | [Gate on outward or irreversible actions](008-outward-irreversible.md) | Accepted |
| 009 | [User-level commands, per-repo conventions](009-user-level-commands-not-conventions.md) | Superseded |
| 010 | [Python hub and on-demand spokes](010-python-hub-and-spokes.md) | Accepted |
| 011 | [WIP on branches; gate PR creation](011-wip-on-branches.md) | Accepted |
| 012 | [Per-consumer reconcile marker](012-reconcile-marker.md) | Accepted |
| 013 | [Style rules in tooling, not LLM context](013-style-rules-in-tooling-not-context.md) | Accepted |
| 014 | [Skills, not slash commands](014-skills-not-commands.md) | Accepted |
| 015 | [Delegate mechanical, ungated git steps only](015-mechanical-subagent-boundary.md) | Superseded |
| 016 | [Pair a thin skill with a worker agent](016-skill-agent-pair.md) | Superseded |
| 017 | [Disable AI attribution via settings, not instructions](017-attribution-via-settings-not-instructions.md) | Accepted |
| 018 | [Rely on venv activation, not an inline uv run rule](018-venv-activation-not-uv-run.md) | Accepted |
| 019 | [Route git actions through skills; git.md on demand](019-git-on-demand-via-skills.md) | Accepted |
| 020 | [Fold workflow.md into CLAUDE.md](020-fold-workflow-into-claude-md.md) | Accepted |
| 021 | [Adopt OpenSpec, centralised via the kit](021-adopt-openspec-centralised-via-kit.md) | Superseded |
| 022 | [Make OpenSpec skills model-discoverable](022-openspec-skills-model-discoverable.md) | Superseded |
| 023 | [Block default-branch commits with a git hook](023-block-default-branch-commits-via-hook.md) | Accepted |
| 024 | [Fix and catch formatter drift in one Stop hook](024-stop-hook-for-formatter-drift.md) | Superseded |
| 025 | [State skill routing and push cadence always-on](025-skill-routing-stated-always-on.md) | Accepted |
| 026 | [Keep PR descriptions in sync, gated on approval](026-pr-description-sync-on-push.md) | Accepted |
| 027 | [Move push's judgment calls to the caller](027-push-decisions-move-to-caller.md) | Accepted |
| 028 | [Make opening a PR act-then-show, not gated](028-ungate-pr-creation.md) | Accepted |
| 029 | [Make PR title/body edits act-then-show too](029-ungate-pr-body-edits.md) | Accepted |
| 030 | [Ungate merging; caller drafts the squash message](030-ungate-merge.md) | Accepted |
| 031 | [Re-gate PR/merge invocation, unless directly invoked](031-regate-pr-and-merge-invocation.md) | Accepted |
| 032 | [Merge waits out pending CI instead of stopping](032-merge-waits-out-pending-ci.md) | Accepted |
| 033 | [Let the pr agent open the PR itself](033-pr-agent-opens-the-pr.md) | Superseded |
| 034 | [Gate OpenSpec stages on human review](034-review-gated-openspec-schema.md) | Superseded |
| 035 | [Attribute formatter drift by measuring the fixer](035-measure-the-fixer-not-the-transcript.md) | Accepted |
| 036 | [Publish publicly under MIT](036-public-mit-with-upstream-notice.md) | Accepted |
| 037 | [Split the kit entry from its own rules](037-split-kit-entry-from-own-rules.md) | Accepted |
| 038 | [Make filing and editing issues act-then-show](038-ungate-issue-filing.md) | Accepted |
| 039 | [Compact the Always-on gate rules into a table](039-always-on-gate-table.md) | Accepted |
| 040 | [Verify a consumer's references into the kit on reconcile](040-reconcile-verifies-references.md) | Accepted |
| 041 | [Make the stage the unit of merge, not just of review](041-stage-is-the-merge-unit.md) | Accepted |
| 042 | [Re-gate filing an issue, unless the user asked for one](042-regate-issue-filing.md) | Accepted |
| 043 | [Ship Python-only skills per-repo, from python-skills/](043-python-skills-opt-in-per-repo.md) | Accepted |
| 044 | [Find repo-specific pins by sweep and by file](044-repo-pins-in-a-consumer-file.md) | Accepted |
| 045 | [Run push, pr and merge inline; retire their agents](045-inline-git-skills.md) | Accepted |
| 046 | [Enforce branch names in a PreToolUse hook and CI](046-enforce-branch-names-in-a-hook-and-ci.md) | Accepted |
| 047 | [Enforce commit messages at commit, merge and PR](047-enforce-commit-messages.md) | Accepted |
| 048 | [Pin CI actions by commit, runners and tools by version](048-pin-ci-by-commit.md) | Accepted |
| 049 | [Approving a gate does not start the next stage](049-approval-does-not-start-the-next-stage.md) | Accepted |
| 050 | [Approval rules live in KIT.md, not in the conventions docs](050-approval-rules-live-in-kit-md.md) | Accepted |
| 051 | [Move the record-writing rules on demand](051-record-writing-rules-on-demand.md) | Accepted |
| 052 | [Divide what a change writes by its reader](052-divide-a-change-by-reader.md) | Accepted |
| 053 | [One line per paragraph](053-one-line-per-paragraph.md) | Accepted |
| 054 | [A change is an issue, and a stage is a pull request](054-a-change-is-an-issue.md) | Accepted |
| 055 | [The Python interpreter has its own skill](055-python-interpreter-own-skill.md) | Accepted |
| 056 | [Routine dependency bumps don't wait for confirmation](056-routine-dependency-bumps-dont-wait.md) | Accepted |
| 057 | [A plan priced to decide keeps its stages in sub-issues](057-a-priced-plan-keeps-its-stages-in-sub-issues.md) | Accepted |
| 058 | [Compact tables](058-compact-tables.md) | Accepted |
| 059 | [Small findings are fixed in place](059-small-findings-are-fixed-in-place.md) | Accepted |
| 060 | [Budget the always-loaded context in CI](060-budget-the-always-loaded-context.md) | Superseded |
| 061 | [Lint shell scripts with shellcheck and shfmt](061-shellcheck-and-shfmt.md) | Accepted |
| 062 | [A push voids merge approval](062-a-push-voids-merge-approval.md) | Accepted |
| 063 | [Give Claude a write-role bot account](063-a-write-role-bot-account.md) | Accepted |
| 064 | [Agents run the local check once, before review](064-agents-run-the-local-check-before-review.md) | Accepted |
| 065 | [Manual CI skips on a push and runs on a re-run](065-manual-ci-skips-until-re-run.md) | Accepted |
| 066 | [Writing style follows the primary reader](066-style-follows-the-primary-reader.md) | Accepted |
| 067 | [Reconcile lands everything on one branch](067-reconcile-lands-on-one-branch.md) | Accepted |
| 068 | [Starting CI by hand is asked first](068-ask-before-starting-ci.md) | Accepted |
| 069 | [Configure new worktrees: the remote default base and the .fieldkit link](069-configure-new-worktrees.md) | Accepted |
| 070 | [One launcher starts Claude as the bot](070-kit-claude-launcher.md) | Accepted |
| 071 | [The bot's token carries read:org](071-bot-token-includes-read-org.md) | Accepted |
| 072 | [Constant tables are frozendict](072-constant-tables-are-frozendict.md) | Accepted |
| 073 | [Worktrees beside the repo, made by a kit script](073-worktrees-beside-the-repo.md) | Accepted |
| 074 | [The merge hook checks the squash credit lines](074-merge-hook-checks-squash-credit.md) | Accepted |
| 075 | [The reviewer ends the review loop](075-the-reviewer-ends-the-review-loop.md) | Accepted |
| 076 | [A stage stops after its steps](076-a-stage-stops-after-its-steps.md) | Accepted |
| 077 | [Each stage keeps a record](077-each-stage-keeps-a-record.md) | Superseded |
| 078 | [One record comment and one gate comment](078-one-record-comment-and-one-gate-comment.md) | Accepted |
| 079 | [Fix findings on the branch they turn up on](079-fix-findings-on-the-branch.md) | Accepted |
| 080 | [The mattpocock plugin is optional](080-the-mattpocock-plugin-is-optional.md) | Accepted |
| 081 | [Check a plan against code and data before approval](081-check-a-plan-before-approval.md) | Accepted |
| 082 | [Build notes follow every merge, and a changed stage stops the run](082-notes-follow-every-merge.md) | Accepted |
| 083 | [A stage's PR body says how hard the merge is to undo](083-a-stage-pr-says-how-hard-it-is-to-undo.md) | Accepted |
| 084 | [A review is suggested after every fix](084-a-review-is-suggested-after-every-fix.md) | Superseded |
| 085 | [Lint checks what instructions cite, not their size](085-lint-checks-citations-not-size.md) | Accepted |
| 086 | [The per-stage record is dropped](086-drop-the-stage-record.md) | Accepted |
| 087 | [Reviews end at the first round with nothing blocking](087-reviews-end-at-a-round-with-nothing-blocking.md) | Accepted |
| 088 | [Five small review rules are simpler](088-small-review-rules-dropped.md) | Accepted |
| 089 | [A script says where a change stands](089-a-script-says-where-a-change-stands.md) | Accepted |
| 090 | [Split the gate file, and give each change rule one home](090-split-the-gate-file-and-give-each-rule-one-home.md) | Accepted |
| 091 | [Exclude the kit's CLAUDE.md from consumer sessions](091-exclude-the-kits-claude-md-from-consumers.md) | Accepted |
| 092 | [Split the specs convention by the part of a change](092-split-the-specs-convention.md) | Accepted |
