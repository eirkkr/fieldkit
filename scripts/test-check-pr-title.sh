#!/usr/bin/env bash
set -euo pipefail
kit="$(cd "$1" && pwd -P)"

# Test scripts/check-pr-title.sh's local lookup against a fake gh, in throwaway
# repos: a gh failure fails the check, unless the branch just has no pull
# request. Prints a line per case, prefixed with the recipe name, and exits 1
# if any failed.

base="$(mktemp -d)"
trap 'rm -rf "$base"' EXIT

# In CI these hold the PR, and the script then never asks gh.
unset PR_TITLE PR_NUMBER PR_BODY
# Nothing from the machine's git config may reach the throwaway repos, and a
# GIT_DIR exported by a hook would send every git call to another repo.
unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR GIT_INDEX_FILE
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
failed=0
script="$kit/scripts/check-pr-title.sh"
bash_path="$(command -v bash)"

# The fake answers `gh pr view --json <field> -q .<field>`. It fails with
# $FAKE_ERROR when asked for the field $FAKE_FAILS names, and otherwise warns
# on stderr, which must not end up in the value.
mkdir "$base/bin"
cat >"$base/bin/gh" <<'EOF'
#!/usr/bin/env bash
field="$4"
if [ "$field" = "${FAKE_FAILS:-}" ]; then
    echo "$FAKE_ERROR" >&2
    exit 1
fi
echo "a warning from gh" >&2
case "$field" in
    number) echo 7 ;;
    title) echo "feat!: add a thing" ;;
    body) echo "BREAKING CHANGE: do a thing." ;;
esac
EOF
chmod +x "$base/bin/gh"

# The script reads the branch from where it runs, and CI's own checkout is detached.
git init -q -b feature/x "$base/repo"
git -C "$base/repo" commit -q --allow-empty -m init
git clone -q "$base/repo" "$base/detached"
git -C "$base/detached" checkout -q --detach
cd "$base/repo"

# check <name> <command...>: run the command in a subshell; ok when it succeeds.
check() {
    local name="$1" status
    shift
    # Outside an `if`, so set -e holds inside the case: a failed setup
    # command fails it instead of being ignored.
    set +e
    (
        set -e
        "$@"
    )
    status=$?
    set -e
    if [ "$status" -eq 0 ]; then
        echo "test-check-pr-title: ok - $name"
    else
        echo "test-check-pr-title: FAILED - $name" >&2
        failed=1
    fi
}

# expect <status> <text> <NAME=value...>: run the script with those variables,
# and fail unless it exits <status> and its output holds <text>.
# shellcheck disable=SC2329 # only called through check, by name
expect() {
    local want="$1" text="$2" out rc=0
    shift 2
    out="$(env PATH="$base/bin:$PATH" "$@" "$bash_path" "$script" "$kit" 2>&1)" || rc=$?
    [ "$rc" -eq "$want" ] || {
        echo "exit $rc, expected $want: $out" >&2
        return 1
    }
    case "$out" in
        *"$text"*) ;;
        *)
            echo "output does not hold '$text': $out" >&2
            return 1
            ;;
    esac
}

check "passes a branch with no pull request" expect 0 \
    "check-pr-title: no open PR for this branch to check" \
    FAKE_FAILS=number 'FAKE_ERROR=no pull requests found for branch "feature/x"'
check "fails with the reason when gh refuses the token" expect 1 \
    "check-pr-title: cannot look up the PR: HTTP 401: Bad credentials" \
    FAKE_FAILS=number "FAKE_ERROR=HTTP 401: Bad credentials"
check "fails when gh is not installed" expect 1 \
    "check-pr-title: cannot look up the PR: gh is not installed" \
    PATH=/nonexistent
check "fails when the title lookup fails" expect 1 \
    "check-pr-title: cannot look up the PR: HTTP 502" \
    FAKE_FAILS=title "FAKE_ERROR=HTTP 502"
check "fails when the body lookup fails" expect 1 \
    "check-pr-title: cannot look up the PR: HTTP 502" \
    FAKE_FAILS=body "FAKE_ERROR=HTTP 502"
# A `!` title passes only with its body's line, so this needs both lookups.
check "checks the title and body of the branch's pull request" expect 0 \
    "check-pr-title: 'feat!: add a thing' (#7) follows the rules"
# shellcheck disable=SC2329 # only called through check, by name
passes_detached_head() {
    cd "$base/detached"
    expect 0 "check-pr-title: detached HEAD, no branch to check" FAKE_FAILS=number "FAKE_ERROR=not on any branch"
}
check "passes a detached HEAD, which has no branch" passes_detached_head
# shellcheck disable=SC2329 # only called through check, by name
fails_outside_a_repo() {
    mkdir "$base/bare-directory"
    cd "$base/bare-directory"
    expect 128 "not a git repository" GIT_CEILING_DIRECTORIES="$base"
}
check "fails when git cannot name the branch" fails_outside_a_repo
exit "$failed"
