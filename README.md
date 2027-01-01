# Field Kit

One place to keep the dev conventions and Claude Code tooling that every repo I work in would otherwise re-state for itself.

Like a survival field kit: the **manual** (conventions) and the **instruments** (skills, hooks, a status line) live together, and every repo reaches into the same kit instead of carrying its own copy. A repo opts in with a one-line `@`-import; a rule edited here reaches all of them the next session.

## What's actually in it

- **Conventions** an agent reads as instructions - how to branch, commit, open a PR, record a decision, write a spec, work in Python. Split into a small always-on core and a larger set loaded only when the matching action comes up, so a session pays for what it uses.
- **Claude Code assets** - skills (`push`, `pr`, `merge`, `change-plan`, `change-stage`, `kit-reconcile`, `update-deps` and `update-python` for Python repos), git hooks that block commits to the default branch and commit messages breaking the rules, a `Stop` hook that catches formatter drift, `PreToolUse` hooks that refuse non-conforming branch names and squash messages and an edit in a repo's main checkout on its default branch, CI checks for PRs, a status line.
- **The reasoning** - [`docs/decisions/`](docs/decisions/) holds an ADR per non-obvious choice. If you only read one thing, read those: they are the part that transfers, whatever your own setup looks like.

## Is this for you?

This is my personal kit, opinionated and shaped around how I work, published so it can be read rather than as a product. There is no stability promise and the conventions encode my preferences, not general best practice.

You are welcome to fork it, lift individual conventions, or just mine the ADRs for ideas. Setup below assumes you have forked it and are running your own copy; the `eirkkr/fieldkit` remote is mine and you will not be able to push to it.

## Layout

- `KIT.md` - the entry point a consumer repo `@`-imports; holds the always-on rules directly and points to the opt-in, load-on-demand ones.
- `CLAUDE.md` - the kit's *own* repo-specific rules, not imported by consumers, and excluded from loading in their sessions by a setting `just install` adds. It imports `KIT.md`, so a session in this repo gets both.
- `conventions/` - the load-on-demand docs: `git`, `github`, `records`, `decisions`, `specs` (with its `specs-plan`, `specs-notes`, `specs-stage` and `specs-review`), `ai`, `ci`, `bot-account` (with its `bot-account-reference`), and `python/` for Python repos - a slim `README.md` hub indexing `code`, `setup`, and `testing`, each read on demand.
- `docs/decisions/` - ADRs recording this repo's own non-obvious design choices.
- `docs/reviews.md` - the reviews to offer on this repo's plans, stage steps and PRs, reached from `CLAUDE.md`'s Reviews heading.
- `LICENSE` - MIT.
- `skills/` - shared Claude Code skills, symlinked into `~/.claude/skills` by `just install` (see Setup).
- `python-skills/` - skills that only apply in a Python repo (`update-deps`, `update-python`), symlinked into an *opt-in* consumer repo's `.claude/skills` by `.fieldkit/scripts/enable-python.sh` (not by `just install` - see "Enabling the Python skills in a consumer repo").
- `agents/` - shared Claude Code subagents, symlinked into `~/.claude/agents` by `just install` (see Setup). None ship today: `push`, `pr` and `merge` run inline ([ADR 045](docs/decisions/045-inline-git-skills.md)), and `just install` prunes the links it made for them.
- `statusline/` - the shared Claude Code status line script, symlinked to `~/.claude/statusline-command.sh` and wired up via `settings.json`'s `statusLine` key by `just install` (see Setup).
- `hooks/` - shared hooks of both kinds, told apart by filename: the git `pre-commit` and `commit-msg` hooks, symlinked into an *opt-in* consumer repo's `.git/hooks` by `.fieldkit/scripts/enable-hooks.sh` (not by `just install` - `.git/hooks` is per-clone; see "Blocking commits to the default branch"), and the Claude Code session hooks `stop-autofix.py`, `pretooluse-branch-name.py`, `pretooluse-merge-message.py` and `pretooluse-worktree-edit.py`, registered machine-wide by `just install`. `conventions.py` holds the branch and commit rules they all check against.
- `.github/workflows/` - the kit's own CI: `lint.yml`, running `just lint`; `test.yml`, running `just test` (the script, the two hook tests, the install guard, registration, settings, citation check and change state tests), which is skipped on each push and runs when `just ci` re-runs it, so a merge needs it started first and `/merge` stops on its `skipping` check ([Manual CI](conventions/ci.md#manual-ci)); and `pr-conventions.yml`, which checks each PR's title and branch name on the kit's own PRs and is also called by consumer repos (see "Checking PRs in CI").
- `.editorconfig`, `.shellcheckrc` - the shell scripts' style, read by editors and shfmt, and an empty shellcheck config that keeps a personal one out. `just lint` runs shellcheck on every tracked shell script (found by shebang, so `hooks/pre-commit` is included) and checks it against this style with shfmt; `just fix` reformats the scripts to match.
- further areas as needs emerge - e.g. more Claude Code assets, shared scripts, editor/CI config.

## Setup

Requires [just](https://just.systems) and [uv](https://docs.astral.sh/uv/).

1. **Clone the kit.** Fork it first if you intend to change anything - the steps below push to whatever remote you cloned. Anywhere on disk - the kit doesn't care where it lives:

   ```bash
   git clone https://github.com/<your-fork>/fieldkit.git ~/src/fieldkit
   ```

   Then wire the kit's skills into your user-level Claude config (once per machine - the skill sources are version-controlled here, but the symlink into `~/.claude` is not):

   ```bash
   cd ~/src/fieldkit && just install
   ```

   This makes `/kit-reconcile` available in every repo. See "Rolling out a rule change to consumers".

2. **Wire a consumer repo.** From the consumer repo root, link the kit, ignore the link and Claude Code's own worktrees, and `@`-import through the symlink:

   ```bash
   ln -s ~/src/fieldkit .fieldkit
   echo '.fieldkit' >> .gitignore
   echo '.claude/worktrees/' >> .gitignore
   ```

   Claude Code puts the worktrees it makes itself (for sub-agents and `claude --worktree`) under `.claude/worktrees/`, which would otherwise show as untracked in the main checkout. Ignore that folder only, not all of `.claude/`, since a repo may track other files there.

   ```markdown
   @.fieldkit/KIT.md
   ```

   Put the import at the **foot** of the consumer's `CLAUDE.md`, after its own content. Imports expand in place and `KIT.md` carries its own H1, so an import near the top drops a second top-level heading above the repo's own rules, leaving them reading as subsections of the generic guidance. At the foot it reads as an appendix instead. The kit's own `CLAUDE.md` does the same.

   For a Python repo, also add `@.fieldkit/conventions/python/README.md`; it stays slim and indexes `code`, `setup`, and `testing`, which Claude reads on demand; see also "Enabling the Python skills in a consumer repo". `.fieldkit` is gitignored - every collaborator or CI checkout runs the `ln` command once to recreate the symlink. The `.gitignore` lines are committed, so they are not added again.

3. **Grant Claude access to the kit.** `just install` patches `~/.claude/settings.json`: adds the kit path to `permissions.additionalDirectories` so all consumer sessions can read it without a prompt, and sets `autoMemoryEnabled: false` so learnings go into docs or CLAUDE.md rather than machine-local memory files. It also sets `attribution: {commit: "", pr: "", sessionUrl: false}` so commits and PRs carry no AI attribution, `worktree.baseRef: "fresh"` so a worktree Claude Code makes itself (a sub-agent's, `claude --worktree`) branches from the remote default branch, and `.fieldkit` in `worktree.symlinkDirectories` so it carries the repo's kit link ([ADR 069](docs/decisions/069-configure-new-worktrees.md); written without asking unless it would replace a `worktree` value you hold), `statusLine` to run the kit's linked `statusline-command.sh`, `**/.fieldkit/CLAUDE.md` in `claudeMdExcludes` so a consumer session that reads a file under `.fieldkit/` is not handed the kit's own rules ([ADR 091](docs/decisions/091-exclude-the-kits-claude-md-from-consumers.md); added to a list you hold without asking; a value that is not a list is replaced only on your yes), a `hooks.Stop` entry for the autofix hook (see "Auto-fixing and catching formatter drift"), and `hooks.PreToolUse` entries for the branch-name, merge-message and main-checkout-edit hooks (see "Refusing non-conforming branch names", "Enforcing commit messages" and "Refusing edits in the main checkout") - if the existing file already differs from any of the others, it shows the diff and asks before changing it. Each of these only touches its own key, leaving the rest of the file alone.

4. **Start sessions from the repo root.** The load-on-demand files are referenced relative to the consumer repo root, so launch `claude` there, not a subdirectory. Worth repeating in each consumer repo's README.

5. **First run.** Accept Claude Code's external-import dialog if it appears - declining permanently disables the import. Then verify with `/memory`: your own `CLAUDE.md`, the kit's `KIT.md`, and any convention file you import should show as loaded.

   Check this even if no dialog appeared. Some Claude Code versions (seen on 2.1.333, and [reported to Claude Code](https://github.com/anthropics/claude-code/issues/113267)) never ask about an import that reaches the kit through the symlink: they load your `CLAUDE.md` without `KIT.md` and say nothing. To get the dialog:

   1. Add the line `@<absolute path to the kit>/conventions/git.md` to `CLAUDE.local.md` at the consumer repo root, creating the file if needed. Any file you name here must be one the repo does not already import: naming `KIT.md` brings up no dialog.
   2. Start `claude` there and choose "Yes, allow external imports". The approval is stored for the project.
   3. Remove that line, or the file if it held nothing else, then start `claude` again and check that `/memory` lists `KIT.md`.

## Planning a change

Work too big for one pull request is planned and built as a *change* ([ADR 054](docs/decisions/054-a-change-is-an-issue.md)): an issue holding the plan, a sub-issue and a pull request per stage where it needs more than one, and nothing about it in the repo's files. `/change-plan` asks its questions and writes the issue; `/change-stage` writes a stage's steps and stops for your word to build, then builds the stage, opens its PR and stops for approval. Each names the reviews worth running where it stops and runs none unasked. Each review reads the whole plan, steps or pull request. While one finds something blocking, another is suggested after the fixes; the first that finds nothing blocking ends them, and leaves its findings for you to pick from. If you then ask for an edit, a review is suggested again. The reviewer can end the suggestions sooner. Both are linked by `just install` and need no per-repo setup beyond `gh` and a `python3` of 3.9 or later, which runs the script that says where a change stands. Merging a stage, `/merge` included, updates the notes that later stages are built from, and can change those stages. `conventions/specs.md` and the `specs-*.md` files beside it say what each issue must contain, and a repo can name the reviews to offer under a `## Reviews` heading in its own `CLAUDE.md`.

The [mattpocock-skills](https://github.com/mattpocock/skills) plugin is optional ([ADR 080](docs/decisions/080-the-mattpocock-plugin-is-optional.md)), and the change skills work without it. Where it is installed, its `grilling` asks the planning questions, its `tdd` builds the steps that the repo's tests can hold, and its `code-review` is the default review of a change's pull request.

## Enabling the Python skills in a consumer repo

Python-only skills live in `python-skills/` and are opt-in per repo ([ADR 043](docs/decisions/043-python-skills-opt-in-per-repo.md)), keeping them out of other sessions. From the consumer repo root:

```bash
.fieldkit/scripts/enable-python.sh
```

This symlinks each skill into `.claude/skills/` and prunes links to removed ones, but won't replace a real directory - delete a local copy first. Rerun it when the kit adds a skill, and commit the links.

`update-deps` reviews changelogs and bumps dependencies with uv. It needs a `just check` recipe (the script warns if missing), and reads an optional `docs/version-pins.md` listing pins `uv tree --outdated` can't see and which must agree ([ADR 044](docs/decisions/044-repo-pins-in-a-consumer-file.md)).

`update-python` updates the Python interpreter, patch or minor ([ADR 055](docs/decisions/055-python-interpreter-own-skill.md)): it stops if a dependency isn't ready for the target, then raises every pin naming the old version. It needs the same `just check` recipe.

## Blocking commits to the default branch

`conventions/git.md` says never to commit directly to the default branch, but that's instruction-only - it holds only if whatever is committing has read it. The kit ships a `pre-commit` hook ([ADR 023](docs/decisions/023-block-default-branch-commits-via-hook.md)) that enforces it structurally, firing on the actual `git commit` regardless of what triggered it - you, a raw agent `git` call, or a subagent that skipped the `push` skill.

It's opt-in per repo, and per *clone* - `.git/hooks` isn't version controlled, so a fresh checkout needs it again. From the repo root:

```bash
.fieldkit/scripts/enable-hooks.sh
```

This symlinks `.git/hooks/pre-commit` and `.git/hooks/commit-msg` to the kit's copies, so kit updates land without reinstalling (see "Enforcing commit messages" for the second). It's idempotent, leaves any other hooks in `.git/hooks` alone, and refuses rather than clobbers if a real file of either name is already there. The kit repo installs the hooks on itself the same way, running `./scripts/enable-hooks.sh` from its own root.

The `pre-commit` hook takes the default branch from the `fieldkit.defaultBranch` git config when set, otherwise `origin/HEAD`, otherwise `main` - so an explicit override always wins. `git commit --no-verify` bypasses it - deliberately left as your escape hatch, and deliberately absent from the hook's own output so an agent that hits the block branches instead of routing around it.

## A worktree for each session's new work

`conventions/git.md` has a session make its own worktree before its first edit to a file git does not ignore, so parallel sessions never share a working tree ([ADR 073](docs/decisions/073-worktrees-beside-the-repo.md)). The kit's script makes it, run from the main checkout:

```bash
.fieldkit/scripts/new-worktree.sh <type> <description>
```

It creates `../<repo>-<description>` beside the main checkout, on the branch `<type>/<description>` cut from the remote default branch, links the repo's `.fieldkit`, and prints the path. A branch name that breaks the rules, a path that exists and a parent that is not writable are refused before anything is made. In the kit the script is `scripts/new-worktree.sh`. The session then enters the path with `EnterWorktree`, which asks you to confirm once per entry, because the worktree is outside `.claude/worktrees/`.

To have each new worktree's environment built (a virtualenv, installed dependencies), a repo adds a `worktree-setup` recipe to its `justfile`, which the script runs in the new worktree. A repo without one is told so and gets a bare worktree. If the recipe fails, the worktree stays, the path is still printed and the script exits 3; `new-worktree.sh --setup <path>` runs the recipe again. `--existing <branch>` makes the worktree for a branch that already exists. Worktrees Claude Code makes itself (sub-agents, `claude --worktree`) still go under `.claude/worktrees/`.

When the work ends, `/merge` removes the worktree it ran in, and its branch, if the tree is clean, it is not locked and its HEAD is the merged head. It then lists every other worktree whose pull request has merged or closed at that worktree's own head, with a clean tree, and removes them only on your yes; the report says what went and what stayed, and that git-ignored files in a removed worktree went with it. A worktree with no pull request is reported, never offered.

`just install` registers the kit's own path in `~/.claude/settings.json` and the links it makes, and `/merge` removes a kit worktree, so `just install` refuses to run from a linked worktree: it stops before changing anything and names the main checkout to run it from.

## Refusing edits in the main checkout

The worktree rule is prose, and prose has not held: sessions kept editing in the main checkout. The kit ships a Claude Code `PreToolUse` hook ([ADR 073](docs/decisions/073-worktrees-beside-the-repo.md)) that refuses an `Edit`, `Write` or `NotebookEdit` when the file's own worktree is the main one, has the default branch checked out, and belongs to a repo that reaches the kit (a `.fieldkit` entry, or the kit itself), and git does not ignore the file. For a session in the main checkout, the refusal tells it to make a worktree first, with the same rule as `KIT.md`: run the script, enter the path, exit 3 enters it, any other failure stops, `--existing <branch>` for a branch no worktree has. The two other texts are below.

- **Where the file is decides, not where the session is.** A session in a consumer repo editing a file in the kit, through its `.fieldkit` link or by path, is judged by the kit's checkout. The refusal then says to ask you to open a session in a kit worktree, since the script run from the consumer would make the consumer's worktree; a kit session editing a consumer's file is told the same of that repo. A session already in a linked worktree of the repo, editing a file by its main-checkout path, is told to edit the worktree's copy and make no second one.
- **What it lets through:** a file in any linked worktree, Claude Code's own under `.claude/worktrees/` included; a git-ignored file; a main checkout on any other branch or a detached HEAD; a repo with no commit yet, which the creation script cannot branch from; a file outside any repo or in a repo that does not use the kit.
- **To switch it off for a clone**, run `git config fieldkit.allowMainEdits true` in it. The refusal names this, and tells the session to use it only on your word. A value git cannot read as a boolean counts as off. The default branch is read as `hooks/pre-commit` reads it: `fieldkit.defaultBranch`, else `origin/HEAD`, else `main`, so a repo with a default branch named otherwise and neither of the first two set (a `git init` repo, or a clone whose `origin/HEAD` was deleted) is not guarded.
- **A repo where `..` is not writable** (a container with only the repo mounted) cannot use the layout: the creation script refuses, and the hook still refuses every edit to a file git does not ignore in the main checkout while it is on the default branch, so nothing but ignored files there can be edited until you run `git config fieldkit.allowMainEdits true` in that clone.
- **It does not see edits made through a shell command** (`sed -i`, a redirect), and it lets through anything it cannot read, a crash included.
- `just install` registers it machine-wide, so after pulling this change re-run `just install` from the kit's main checkout. `just test-worktree-edit-hook` tests it against throwaway repos, and `just check` runs that.

## Auto-fixing and catching formatter drift

An auto-fixer can rewrite a file *after* Claude edited it, sometimes after Claude has already committed and pushed for the turn, leaving the reformat stranded until someone notices. The kit ships a Claude Code `Stop` hook ([ADR 035](docs/decisions/035-measure-the-fixer-not-the-transcript.md)) that fires as a turn ends and does two things in one process:

1. Runs your repo's fix command, if it has one (see below), digesting the working tree either side of the run to see which files it rewrote.
2. Stops Claude from finishing if it rewrote anything, splitting the files into those whose committed content it changed - the commit they came from no longer carries the reformat - and those that were uncommitted anyway. An empty group is left out, so a turn that only touched uncommitted work reads as one short list. What to do about either is left to Claude.

Both live in one hook on purpose: Claude Code runs all of an event's hooks *in parallel*, so a separate fixer and detector would race rather than run in order.

`just install` registers it in `~/.claude/settings.json`, so it applies to every session on the machine - no per-repo step. Unlike the `pre-commit` hook it needs no per-clone install, since it lives in `~/.claude`, not `.git/`.

To turn on step 1, name the command in the repo's git config - there's no default, and repos that set nothing get a hook that does nothing:

```bash
git config fieldkit.fixCommand "just fix"
```

Its output is discarded rather than fed back to Claude, and a failing or hanging fixer can never block the turn. This is the per-repo opt-in auto-fixer [ADR 007](docs/decisions/007-agents-dont-run-linters.md) anticipated; agents don't iterate on lint ([ADR 064](docs/decisions/064-agents-run-the-local-check-before-review.md)), and the kit still owns no format command of its own - only the mechanism.

Like `fieldkit.defaultBranch`, it's per *clone*, so a fresh checkout needs it set again. Git config can't be committed, so put the command in a `setup`-style recipe rather than leaving it as folklore - that keeps it version-controlled and reviewable while still needing a deliberate human run, so no command is ever auto-executed out of repo content. The kit does this to itself with `just setup`.

The hook stays quiet unless your fix command actually changed something: it exits silently outside a git repo, with no command configured, and whenever the command leaves the tree as it found it. It only ever names files it watched that command rewrite, so it can't mistake your editing for drift - and it says nothing about formatting it didn't run, an editor's format-on-save included.

It runs on every turn, including turns that ended with everything committed - that being the case where a reformat would otherwise be stranded behind a commit with nothing left dirty to reveal it. The flip side is that a repo carrying old formatting debt will have it listed on the first turn, and every turn after, until it's committed.

## Refusing non-conforming branch names

`conventions/git.md` limits branch names to a closed set of prefixes and 50 characters, but an agent only follows that if it reads `git.md` first. The kit ships a Claude Code `PreToolUse` hook ([ADR 046](docs/decisions/046-enforce-branch-names-in-a-hook-and-ci.md)) that refuses a Bash command creating or renaming a branch to a name breaking either rule - `git checkout -b`, `git switch -c`, `git branch` (create, rename, copy) or `git worktree add -b`, even inside a compound command. The refusal names the rule, so Claude retries with a conforming name before anything is committed.

- It only sees Claude's Bash commands, not branches you make yourself or ones `EnterWorktree` makes. The worktree script's `git worktree add` is inside the script, out of its sight, so the script checks the name itself.
- `just install` registers it machine-wide, but it acts only in a repo with a `.fieldkit` entry (a linked worktree's main worktree counts) or in the kit.
- It lets through anything it can't parse with confidence, and a crash does the same.
- The rules are constants in `hooks/conventions.py`, mirroring `git.md`'s Branches bullets - change both together.

## Enforcing commit messages

`conventions/git.md`'s Commits section sets strict rules for messages ([ADR 047](docs/decisions/047-enforce-commit-messages.md)). The kit squash-merges, so the message that lasts is the squash commit's. Three checks cover it:

- **The `commit-msg` git hook**, installed with `pre-commit` by `enable-hooks.sh`, refuses any commit breaking the rules - yours or Claude's. Messages git writes itself (merges, reverts, `fixup!`) pass.
- **A `PreToolUse` hook** checks the squash message Claude passes to `gh pr merge --subject ... --body-file -`, including that the subject ends with the PR's `(#N)`, that it credits each commit author other than the PR's with a `Co-authored-by` line, and that each such line's id is its login's ([ADR 074](docs/decisions/074-merge-hook-checks-squash-credit.md)). `just install` registers it next to the branch hook, and like that one it acts only in repos that reach the kit.
- **CI** checks the PR title, as the subject it becomes once GitHub appends `(#N)`, and that a `!` title and a `BREAKING CHANGE:` line in the PR body come together - see below.

## Checking PRs in CI

To catch every branch name and PR title, yours included, check each PR in CI. From a consumer repo's root:

```bash
.fieldkit/scripts/enable-pr-checks.sh
```

This writes `.github/workflows/pr-conventions.yml`, a short caller of the kit's reusable workflow; commit it. The workflow checks out the kit's `main` and runs `just check-branch-name` and `just check-pr-title` as two jobs, so rule changes reach every repo with no edit there. It re-runs when a PR is retitled. The caller points at the repo the kit's `origin` names, so a fork's consumers call the fork, and the kit must stay public to be callable.

- PRs opened by bots such as Dependabot are skipped.
- To block merging on them, make both jobs required status checks. The kit's `merge` skill already refuses on a red check.
- For merges through GitHub's UI, set the repo's squash defaults to the PR title and a blank body: the subject is then the checked title plus `(#N)`, and no unwrapped text lands in the body.
- The same workflow runs on the kit's own PRs, against the PR's commit. Locally, `just check` includes both checks for the branch you're on.

## Updating a shared rule

Every consumer reads the same files, so editing one here affects **all** of them. Make changes in your own kit clone, commit on a branch, and push - it's a normal git repo, and consumers pick up the change next session.

That blast radius is the reason the kit is worth having and the reason to be careful with it: there is no per-consumer pinning to soften a bad edit (see [ADR 006](docs/decisions/006-symlink-kit-reference.md) on why a submodule was rejected).

## Rolling out a rule change to consumers

After merging a rule change here, a consumer repo may need matching changes - docs that now contradict the rules, or a command or recipe the rules imply. In a session in the consumer repo, run:

```text
/kit-reconcile
```

It reviews the kit's recent history, then reconciles this repo's agent-facing docs and tooling to the current conventions, working on one branch and PR and showing what changed. It asks only about a large fix or one that needs a decision.

It also checks, whatever the range, that this repo's references into the kit still resolve - the `.fieldkit` symlink, every `@.fieldkit/...` import, the `.fieldkit/...` paths in tracked files, and any link into the kit that now dangles. A stale instruction loads and says the wrong thing; a broken reference doesn't load at all, leaving the session with rules missing rather than wrong. Unresolved references are fixed in the same run - see [ADR 040](docs/decisions/040-reconcile-verifies-references.md). A workflow that checks out the kit unpinned, or at a pin behind the kit's `main`, has its `ref:` pinned or raised to the reconciled commit on the same branch. It also adds `.claude/worktrees/` to the root `.gitignore` where that line is missing.

Each consumer tracks how far it has caught up in a committed `.fieldkit-rev` file - the kit commit it was last reconciled to. With no argument the command reconciles every kit commit since that marker, then advances it; a no-op reconcile still opens a marker-only PR, recording the repo was checked. On a repo with no marker yet it reviews just the latest commit, warns, and creates the file. Override the range with `/kit-reconcile N` (the last N commits) or `/kit-reconcile latest` (the latest only). See
[ADR 012](docs/decisions/012-reconcile-marker.md).

`/kit-reconcile` reconciles *instructions*, not the codebase. When a convention change also implies source edits, it fixes violations on the same branch, each in its own commit, and asks once about all those that are large or need a decision (fold in, file an issue, or skip); the actual code sweep is a separate, still-to-be-built `/kit-audit` command.

The skill is defined in `skills/kit-reconcile/SKILL.md` and wired up by `just install` (see Setup); editing that file updates it everywhere.

## Feeding failures back to an agent

Agents don't run linters or formatters while iterating, but run the repo's full local check once when the work is ready for review, and fix what it reports ([ADR 064](docs/decisions/064-agents-run-the-local-check-before-review.md), which replaced [ADR 007](docs/decisions/007-agents-dont-run-linters.md)). Tests are different: the agent runs those itself as part of its loop. When you do need to feed command output back, do it cheaply:

- Type `!<command>` in the Claude Code prompt. It runs in the session and the output lands in context directly - no copy-paste.
- Filter at the source so only failures land, not noise, using the tool's own quiet/errors-only flags (the exact command is per-repo) - e.g. `pytest -q --tb=line` or `ruff check --output-format=concise`. Pipe through `tail`/`grep` for anything still noisy.
- Reach for a cheaper subagent (e.g. Haiku) only when raw output is genuinely huge *and* reducing it needs judgement, not a flag: it reads the flood in its own window and hands back a digest. For normal runs, flags are cheaper and won't silently drop a real failure.

This is human-facing on purpose - it's how you operate the loop, not a rule for the agent, so it stays out of every session's context.

## Licence

MIT - see [LICENSE](LICENSE). Take what's useful.

Issues and pull requests are welcome but may sit - this tracks one person's working setup, so a change that suits your workflow and not mine is better off in your fork.

## Development

Requires [just](https://just.systems) and [uv](https://docs.astral.sh/uv/). Run `just` to list available commands.

The kit uses its own tooling on itself. Two steps are per *clone* rather than per machine, so run them again after a fresh checkout:

```bash
just setup                 # fix command for the format-drift Stop hook
./scripts/enable-hooks.sh  # pre-commit and commit-msg hooks
```
