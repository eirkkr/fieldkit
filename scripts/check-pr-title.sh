#!/usr/bin/env bash
set -euo pipefail
kit="$1"

# Check a PR title against conventions/git.md's commit rules, as the squash
# subject it becomes once GitHub appends ` (#N)`, and its body for the
# `BREAKING CHANGE:` line a `!` title needs. In CI the pr-conventions workflow
# passes PR_TITLE, PR_NUMBER and PR_BODY; locally the current branch's open
# PR is looked up with gh. A branch with no PR, and a detached HEAD, pass
# unchecked: any other gh failure fails the check with gh's reason.
title="${PR_TITLE:-}"
number="${PR_NUMBER:-}"
body="${PR_BODY:-}"

# Set $value to one field of the branch's PR, or exit: 0 when the branch has
# none, 1 on any other failure. Call it directly, not inside $(...), so that
# the exit ends the script.
lookup() {
    if value="$(gh pr view --json "$1" -q ".$1" 2>"$errors")"; then
        return
    fi
    reason="$(<"$errors")"
    if [[ "$reason" == *"no pull requests found for branch"* ]]; then
        echo "check-pr-title: no open PR for this branch to check"
        exit 0
    fi
    echo "check-pr-title: cannot look up the PR: ${reason:-gh gave no reason}" >&2
    exit 1
}

if [ -z "$number" ]; then
    # Checked with a builtin first: with no PATH, mktemp is missing too.
    if ! command -v gh >/dev/null; then
        echo "check-pr-title: cannot look up the PR: gh is not installed" >&2
        exit 1
    fi
    # On its own line, so a failing git ends the script instead of reading as
    # a detached HEAD.
    branch="$(git branch --show-current)"
    if [ -z "$branch" ]; then
        echo "check-pr-title: detached HEAD, no branch to check"
        exit 0
    fi
    errors="$(mktemp)"
    trap 'rm -f "$errors"' EXIT
    lookup number
    number="$value"
    lookup title
    title="$value"
    lookup body
    body="$value"
fi

if ! reason="$(printf '%s' "$body" | python3 "$kit/hooks/conventions.py" pr-title "$title" "$number" - 2>&1)"; then
    echo "check-pr-title: $reason" >&2
    exit 1
fi
echo "check-pr-title: '$title' (#$number) follows the rules"
