# List available commands.
default:
    @just --list

# Set up skills, agents, statusline, and Claude settings.
install:
    @"{{ justfile_directory() }}/scripts/require-main-checkout.sh" "{{ justfile_directory() }}"
    @"{{ justfile_directory() }}/scripts/link-skills.sh" "{{ justfile_directory() }}"
    @"{{ justfile_directory() }}/scripts/link-agents.sh" "{{ justfile_directory() }}"
    @"{{ justfile_directory() }}/scripts/link-statusline.sh" "{{ justfile_directory() }}"
    @"{{ justfile_directory() }}/scripts/register-dir.sh" "{{ justfile_directory() }}"
    @"{{ justfile_directory() }}/scripts/disable-attribution.sh" "{{ justfile_directory() }}"
    @"{{ justfile_directory() }}/scripts/configure-worktree.sh" "{{ justfile_directory() }}"
    @"{{ justfile_directory() }}/scripts/configure-excludes.sh" "{{ justfile_directory() }}"
    @"{{ justfile_directory() }}/scripts/register-statusline.sh" "{{ justfile_directory() }}"
    @"{{ justfile_directory() }}/scripts/register-hooks.sh" "{{ justfile_directory() }}"

# Set this clone's fix command for the format-drift Stop hook (per clone).
setup:
    git config fieldkit.fixCommand "just fix"
    @echo "Set fieldkit.fixCommand - the Stop hook will run 'just fix' at turn end"

# Run all checks: the linters, the tests, plus this branch's name and its PR's title.
check: lint test check-branch-name check-pr-title

# Start the Test workflow on this branch's pushed head, by re-running its skipped run.
ci:
    @"{{ justfile_directory() }}/scripts/ci.sh"

# Run the tests of the kit's scripts and hooks; the Test workflow runs it when started.
test: test-new-worktree test-worktree-edit-hook test-merge-message-hook test-install-guard test-register-hooks test-configure-excludes test-check-pr-title test-citations test-change-state

# Lint markdown and shell scripts, check that every file and heading the instructions cite exists, and that every registered PreToolUse hook is named in the docs.
lint: rumdl check-shell check-citations check-hooks-documented

# Check that every file and heading the instruction text cites exists.
check-citations:
    @uv run python "{{ justfile_directory() }}/scripts/check_citations.py" "{{ justfile_directory() }}"

# Check that every registered PreToolUse hook is named in the git conventions and the README.
check-hooks-documented:
    @uv run python "{{ justfile_directory() }}/scripts/check_hooks_documented.py" "{{ justfile_directory() }}"

# Test the worktree creation script against throwaway repos.
test-new-worktree:
    @"{{ justfile_directory() }}/scripts/test-new-worktree.sh" "{{ justfile_directory() }}"

# Test the hook that refuses edits in the main checkout against throwaway repos.
test-worktree-edit-hook:
    @"{{ justfile_directory() }}/scripts/test-worktree-edit-hook.sh" "{{ justfile_directory() }}"

# Test the merge-message hook against a fake gh.
test-merge-message-hook:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run python "{{ justfile_directory() }}/scripts/test_merge_message_hook.py" 2>&1 | sed 's/^/test-merge-message-hook: /'

# Test that install refuses to run from a linked worktree, against throwaway repos.
test-install-guard:
    @"{{ justfile_directory() }}/scripts/test-install-guard.sh" "{{ justfile_directory() }}"

# Test the PR title check's lookup of the PR against a fake gh.
test-check-pr-title:
    @"{{ justfile_directory() }}/scripts/test-check-pr-title.sh" "{{ justfile_directory() }}"

# Test the settings the hook registration writes, against a scratch settings file.
test-register-hooks:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run python "{{ justfile_directory() }}/scripts/test_register_hooks.py" 2>&1 | sed 's/^/test-register-hooks: /'

# Test the settings that keep the kit's CLAUDE.md out of consumers, against a scratch settings file.
test-configure-excludes:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run python "{{ justfile_directory() }}/scripts/test_configure_excludes.py" 2>&1 | sed 's/^/test-configure-excludes: /'

# Test the citation check against throwaway repos.
test-citations:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run python "{{ justfile_directory() }}/scripts/test_check_citations.py" 2>&1 | sed 's/^/test-citations: /'

# Test the script that says where a change stands, against a fake gh and throwaway repos.
test-change-state:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run python "{{ justfile_directory() }}/scripts/test_change_state.py" 2>&1 | sed 's/^/test-change-state: /'

# Lint all markdown.
rumdl:
    #!/usr/bin/env bash
    set -euo pipefail
    uvx rumdl@0.2.26 check . 2>&1 | sed '/^$/d; s/^/rumdl: /'

# Lint the shell scripts with shellcheck and check their shfmt formatting.
check-shell:
    @"{{ justfile_directory() }}/scripts/check-shell.sh" "{{ justfile_directory() }}"

# Check this branch's name against git.md - the PR's branch in CI, else the checked-out one.
check-branch-name:
    @"{{ justfile_directory() }}/scripts/check-branch-name.sh" "{{ justfile_directory() }}"

# Check this branch's PR title against git.md's commit rules - the PR's in CI, else the open one.
check-pr-title:
    @"{{ justfile_directory() }}/scripts/check-pr-title.sh" "{{ justfile_directory() }}"

# Auto-fix markdown issues and format the shell scripts - both, even when one fails.
fix:
    #!/usr/bin/env bash
    set -uo pipefail
    status=0
    uvx rumdl@0.2.26 check --fix . || status=1
    "{{ justfile_directory() }}/scripts/check-shell.sh" "{{ justfile_directory() }}" --fix || status=1
    exit "$status"
